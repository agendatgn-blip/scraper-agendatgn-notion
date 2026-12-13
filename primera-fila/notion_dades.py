"""
Llegeix de Notion tot el que necessita el PDF de Primera Fila.
"""
import base64
import os
import re
import time
from datetime import date

import requests

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import entrades_llocs  # noqa: E402  (enllaços d'entrades per lloc, a l'arrel del repo)

API = "https://api.notion.com/v1"
DS_EDICIONS = "8f487a83-0a99-4385-80c6-a1da86a17d8a"
DS_ACTIVITATS = "3705d017-2af5-8001-a94f-000b2226712d"
DS_LLOCS = "bc7d9e22-f18d-4f06-bb83-4bee33e0cd32"


class Notion:
    def __init__(self, token):
        self.s = requests.Session()
        self.s.headers.update({"Authorization": f"Bearer {token}", "Notion-Version": "2025-09-03",
                               "Content-Type": "application/json"})

    def _req(self, method, path, **kw):
        for _ in range(5):
            r = self.s.request(method, API + path, timeout=40, **kw)
            if r.status_code == 429:
                time.sleep(float(r.headers.get("Retry-After", 2)))
                continue
            if r.status_code >= 400:
                raise RuntimeError(f"Notion {r.status_code}: {r.text[:300]}")
            return r.json()
        raise RuntimeError("Notion: massa intents")

    def query(self, ds, filtre=None, sorts=None):
        cos, out = {"page_size": 100}, []
        if filtre:
            cos["filter"] = filtre
        if sorts:
            cos["sorts"] = sorts
        while True:
            d = self._req("POST", f"/data_sources/{ds}/query", json=cos)
            out += d["results"]
            if not d.get("has_more"):
                return out
            cos["start_cursor"] = d["next_cursor"]

    def page(self, pid):
        return self._req("GET", f"/pages/{pid}")

    def update(self, pid, props):
        return self._req("PATCH", f"/pages/{pid}", json={"properties": props})


# ---------------------------------------------------------------- propietats
def P(p, *noms):
    """Valor de la primera propietat que existeixi i tingui valor."""
    for nom in noms:
        v = p["properties"].get(nom)
        if not v:
            continue
        t = v["type"]
        if t in ("title", "rich_text"):
            val = "".join(x["plain_text"] for x in v[t]).strip()
        elif t == "number":
            val = v["number"]
        elif t == "checkbox":
            val = v["checkbox"]
        elif t == "select":
            val = v["select"]["name"] if v["select"] else None
        elif t == "multi_select":
            val = [x["name"] for x in v["multi_select"]]
        elif t == "date":
            val = v["date"]
        elif t == "url":
            val = v["url"]
        elif t == "relation":
            val = [x["id"] for x in v["relation"]]
        elif t == "files":
            val = [f.get("file", {}).get("url") or f.get("external", {}).get("url") for f in v["files"]]
            val = [u for u in val if u]
        else:
            val = None
        if val not in (None, "", []):
            return val
    return None


def titol(p):
    for v in p["properties"].values():
        if v["type"] == "title":
            return "".join(x["plain_text"] for x in v["title"]).strip()
    return ""


def data_de(d, clau="start"):
    if not d or not d.get(clau):
        return None
    return date.fromisoformat(d[clau][:10])


_CACHE_IMG = {}
# Mida màxima de les imatges dins del PDF. Les originals (cartells de 3-8 MB) feien
# un HTML de centenars de MB i el navegador del generador es tancava.
IMG_MAX_PX = 1100
IMG_MAX_BYTES_SENSE_REDUIR = 600_000


def url_descarrega(url):
    """Els enllaços de Google Drive (/file/d/ID/view, open?id=ID) porten a la pàgina del
    visor (HTML), no a la imatge. Els convertim a la descàrrega directa del fitxer."""
    m = re.search(r"drive\.google\.com/(?:file/d/|open\?id=|uc\?(?:[^#]*&)?id=)([\w-]{20,})", url or "")
    if m:
        return f"https://drive.usercontent.google.com/download?id={m.group(1)}&export=view"
    # Ajuntament de Tarragona: ".../imatge" és l'original (10-20 MB, el servidor talla la
    # descàrrega). Plone en serveix una versió de 768 px a ".../@@images/imatge/large".
    m = re.match(r"(https?://(?:www\.)?tarragona\.cat/.+?)/imatge/?$", url or "")
    if m:
        return f"{m.group(1)}/@@images/imatge/large"
    return url


def _redueix(contingut, tipus):
    """Torna (bytes, tipus) reduïts: màxim IMG_MAX_PX de costat, JPEG qualitat 82
    (PNG si té transparència). Si no es pot obrir, torna l'original (si no és enorme)."""
    try:
        from io import BytesIO
        from PIL import Image, ImageOps
        im = Image.open(BytesIO(contingut))
        im = ImageOps.exif_transpose(im)
        im.thumbnail((IMG_MAX_PX, IMG_MAX_PX))
        transparent = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        out = BytesIO()
        if transparent:
            im.save(out, "PNG", optimize=True)
            return out.getvalue(), "image/png"
        im.convert("RGB").save(out, "JPEG", quality=82, optimize=True, progressive=True)
        return out.getvalue(), "image/jpeg"
    except Exception as e:  # noqa: BLE001
        # Només deixem passar l'original si de debò és una imatge (p. ex. SVG); mai una pàgina HTML
        if tipus.startswith("image/") and len(contingut) <= IMG_MAX_BYTES_SENSE_REDUIR:
            return contingut, tipus
        print(f"  -> Avís: no és una imatge o no s'ha pogut reduir ({e}); no es posa")
        return None, None


def imatge_data_uri(url):
    """Descarrega una imatge, la redueix i la torna com a data: URI (les URL de Notion caduquen)."""
    if not url:
        return None
    if url in _CACHE_IMG:
        return _CACHE_IMG[url]
    uri, error = None, None
    for intent in range(3):   # els servidors a vegades tallen la connexió: tornem-ho a provar
        try:
            r = requests.get(url_descarrega(url), timeout=60, headers={"User-Agent": "AgendaTGN-PrimeraFila/1.0"})
            r.raise_for_status()
            tipus = r.headers.get("Content-Type", "").split(";")[0] or "application/octet-stream"
            dades, tipus = _redueix(r.content, tipus)
            uri = f"data:{tipus};base64," + base64.b64encode(dades).decode() if dades else None
            break
        except Exception as e:  # noqa: BLE001
            error = e
            time.sleep(2 * (intent + 1))
    if uri is None and error is not None:
        print(f"  -> Avís: no he pogut baixar una imatge ({url[:90]}): {error}")
    _CACHE_IMG[url] = uri
    return uri


def precarrega_imatges(urls, fils=4):
    """Descarrega i redueix en paral·lel (abans era una per una i trigava minuts)."""
    from concurrent.futures import ThreadPoolExecutor
    pendents = [u for u in dict.fromkeys(u for u in urls if u) if u not in _CACHE_IMG]
    with ThreadPoolExecutor(max_workers=fils) as ex:
        list(ex.map(imatge_data_uri, pendents))


def preu_text(p):
    t = P(p, "Preu (text)")
    if t:
        return t
    n = P(p, "Preu")
    if n is None:
        return "Preu per confirmar"
    try:
        return "Gratuït" if float(n) == 0 else f"{float(n):g} €"
    except (TypeError, ValueError):
        return str(n)


def hora_curta(h):
    m = re.search(r"(?<!\d)(\d{1,2})(?:\s*[:.]\s*(\d{2})|\s*h\b|\s*$)", h or "")
    if not m:
        return ""
    hh, mm = int(m.group(1)), int(m.group(2) or 0)
    if hh in (0, 24) and mm == 0:
        return "00 h"
    return f"{hh} h" if mm == 0 else f"{hh}.{mm:02d} h"


def minuts(h):
    m = re.search(r"(?<!\d)(\d{1,2})(?:\s*[:.]\s*(\d{2})|\s*h\b|\s*$)", h or "")
    if not m:
        return 99 * 60
    hh = int(m.group(1))
    return ((hh + 24) if hh < 6 else hh) * 60 + int(m.group(2) or 0)


# ---------------------------------------------------------------- activitats
def _activitat(p, llocs, llocs_entrades):
    rel = P(p, "Lloc (fitxa)") or []
    lloc_nom = titol(llocs[rel[0]]) if rel and rel[0] in llocs else (P(p, "Lloc") or "")
    if lloc_nom.lower().startswith("pendent"):
        lloc_nom = "Lloc per confirmar"
    return {
        "id": p["id"], "nom": titol(p),
        "dia": data_de(P(p, "Data inici")), "fi": data_de(P(p, "Data final")) or data_de(P(p, "Data inici")),
        "te_final": bool(data_de(P(p, "Data final"))), "durada": P(p, "Tipus durada") or "",
        "hora": P(p, "Hora") or "", "lloc": lloc_nom, "municipi": P(p, "Municipi") or "",
        "cat": P(p, "Etiqueta PDF", "Categoria") or "", "categoria": P(p, "Categoria") or "",
        "preu": preu_text(p), "descripcio": P(p, "Descripció") or "",
        "ordre_destacat": P(p, "Ordre destacat dia"),
        "titol_curt": P(p, "Títol curt PDF") or "", "subtitol": P(p, "Subtítol PDF") or "",
        "destacada": bool(P(p, "Destacada")), "festa": P(p, "Festa / barri") or "",
        "imatges": P(p, "Imatge") or [],
        "reserva": entrades_llocs.resol(
            url_propi=P(p, "URL reserva") or "", preu_text=P(p, "Preu (text)") or "",
            preu_num=P(p, "Preu"), lloc_text=lloc_nom, lloc_ids=rel, llocs=llocs_entrades),
    }


def es_expo_llarga(a):
    """Exposició que es pot visitar uns quants dies (no una inauguració o visita d'un sol dia)."""
    if "exposici" not in (a["categoria"] or "").lower():
        return False
    return a["durada"] in ("Diversos dies", "Permanent") or (a["te_final"] and a["fi"] and a["dia"] and a["fi"] > a["dia"])


_BUIDES = {"exposicio", "exposicion", "temporal", "de", "del", "la", "el", "les", "els", "i", "a", "d", "l"}


def _paraules(nom):
    import unicodedata
    t = unicodedata.normalize("NFKD", nom or "").encode("ascii", "ignore").decode().lower()
    return {w for w in re.findall(r"[a-z0-9]+", t) if w not in _BUIDES and len(w) > 1}


def sense_duplicats(acts):
    """La mateixa exposició entrada dos cops (noms gairebé iguals i mateixa data final): en queda una,
    la que té imatge o el nom més llarg."""
    out = []
    for a in sorted(acts, key=lambda a: (not a["imatges"], -len(a["nom"] or ""))):
        pa = _paraules(a["nom"])
        dup = False
        for b in out:
            pb = _paraules(b["nom"])
            if pa and pb and len(pa & pb) / min(len(pa), len(pb)) >= 0.7 and (a["fi"] == b["fi"] or not a["te_final"] or not b["te_final"]):
                dup = True
                break
        if not dup:
            out.append(a)
    return out


def expos_obertes(n, ini, fi, llocs, llocs_entrades):
    """Exposicions de l'agenda obertes algun dia entre ini i fi."""
    pages = n.query(DS_ACTIVITATS, {"and": [
        {"property": "Categoria", "select": {"equals": "Exposició"}},
        {"property": "Data inici", "date": {"on_or_before": fi.isoformat()}},
    ]})
    acts = []
    for p in pages:
        a = _activitat(p, llocs, llocs_entrades)
        if not es_expo_llarga(a):
            continue
        if a["durada"] == "Permanent" or (a["fi"] and a["fi"] >= ini):
            acts.append(a)
    return acts


# ---------------------------------------------------------------- edició completa
def carregar_edicio(n, edicio_id=None, estat="Maquetant"):
    if edicio_id:
        ed = n.page(edicio_id)
    else:
        eds = n.query(DS_EDICIONS, {"property": "Estat", "select": {"equals": estat}})
        if not eds:
            return None
        ed = eds[0]

    setmana = P(ed, "Setmana") or {}
    ini, fi = data_de(setmana), data_de(setmana, "end")
    dades = {
        "id": ed["id"], "nom": titol(ed) or "Primera Fila",
        "numero": P(ed, "Número edició") or "",
        "ini": ini, "fi": fi or ini,
        "portada": P(ed, "Portada") or [],
        "editorial": P(ed, "Editorial / intro") or "",
        "subscriptors": P(ed, "Subscriptors"), "seguidors": P(ed, "Seguidors IG"),
        "amagar": set(P(ed, "Amagar seccions") or []),
    }
    # Si aquesta edició no té les xifres, agafem les de l'última edició que en tingui
    if dades["subscriptors"] is None or dades["seguidors"] is None:
        for altra in n.query(DS_EDICIONS, sorts=[{"timestamp": "last_edited_time", "direction": "descending"}]):
            if dades["subscriptors"] is None and P(altra, "Subscriptors") is not None:
                dades["subscriptors"] = P(altra, "Subscriptors")
            if dades["seguidors"] is None and P(altra, "Seguidors IG") is not None:
                dades["seguidors"] = P(altra, "Seguidors IG")

    # Llocs (per al nom i el número de mapa)
    llocs = {p["id"]: p for p in n.query(DS_LLOCS)}
    dades["llocs_tots"] = llocs

    llocs_entrades = entrades_llocs.des_de_pagines(llocs.values(), lambda p, nom: P(p, nom))

    # Activitats vinculades a l'edició
    acts = [_activitat(p, llocs, llocs_entrades)
            for p in n.query(DS_ACTIVITATS, {"property": "Edició Primera Fila", "relation": {"contains": ed["id"]}})]
    dades["activitats"] = acts
    # Selecció editorial futura, independent de la relació amb l’edició.
    dades["proximament"] = []
    if dades["fi"]:
        futurs = n.query(DS_ACTIVITATS, {"and": [
            {"property": "Pròximament", "checkbox": {"equals": True}},
            {"property": "Data inici", "date": {"after": dades["fi"].isoformat()}}
        ]})
        ids_actuals = {a["id"] for a in acts}
        dades["proximament"] = sorted(
            [a for p in futurs if p["id"] not in ids_actuals
             for a in [_activitat(p, llocs, llocs_entrades)]
             if a["dia"] and a["dia"] > dades["fi"]],
            key=lambda a: (a["dia"], minuts(a["hora"]), a["nom"], a["id"]))
    per_id = {a["id"]: a for a in acts}
    dades["destacats_portada"] = []
    vistos = set()
    for pos in range(1, 4):
        rel = P(ed, f"Destacat portada {pos}") or []
        if len(rel) > 1:
            raise ValueError(f"Tria només una activitat a Destacat portada {pos}")
        if not rel:
            continue
        aid = rel[0]
        if aid not in per_id or aid in vistos:
            raise ValueError(f"Destacat portada {pos}: activitat duplicada o no vinculada a l’edició")
        vistos.add(aid)
        dades["destacats_portada"].append(per_id[aid])
    dades["estil_portada"] = P(ed, "Estil portada") or "Automàtic"
    dades["color_portada"] = P(ed, "Color protagonista") or "Automàtic"
    dades["tractament_portada"] = P(ed, "Tractament imatge") or "Original"
    dades["composicio_portada"] = P(ed, "Composició") or "Automàtica"

    # Totes les exposicions obertes aquella setmana (encara que no estiguin vinculades a l'edició)
    dades["expos_setmana"] = expos_obertes(n, dades["ini"], dades["fi"], llocs, llocs_entrades) if dades["ini"] else []

    # Article
    art = P(ed, "Article") or []
    if art:
        a = n.page(art[0])
        dades["article"] = {"titol": titol(a), "entradeta": P(a, "Entradeta") or "", "text": P(a, "Text") or "",
                            "cita": P(a, "Cita destacada") or "", "imatge": (P(a, "Imatge") or [None])[0],
                            "peu": P(a, "Peu d'imatge") or "", "signatura": P(a, "Signatura") or "L'equip d'AgendaTGN"}

    # Negoci recomanat
    neg = P(ed, "Negoci recomanat") or []
    if neg:
        b = n.page(neg[0])
        dades["negoci"] = {
            "nom": titol(b), "sector": P(b, "Sector recomanat", "Categoria") or "",
            "tipus": P(b, "Tipus recomanació") or "", "foto": (P(b, "Foto") or [None])[0],
            "historia": P(b, "Història") or "", "cita": P(b, "Cita propietari") or "", "qui": P(b, "Qui parla") or "",
            "perque": P(b, "Per què hi anem") or "", "demanar": P(b, "Què demanar") or "",
            "adreca": P(b, "Adreça") or "", "horari": P(b, "Horari") or "", "instagram": P(b, "Instagram") or "",
            "preu": P(b, "Preu mitjà") or "",
        }

    # Ofertes i contraportada
    ofertes, contra = [], None
    for oid in P(ed, "Ofertes vinculades") or []:
        o = n.page(oid)
        item = {"nom": titol(o), "linia": P(o, "Text curt PDF") or "", "condicions": P(o, "Condicions") or "",
                "enllac": P(o, "Enllaç", "Enllac", "URL", "Link") or "", "tipus": P(o, "Tipus") or "",
                "imatge": (P(o, "Imatge principal", "Imatge") or [None])[0],
                "arxiu": (P(o, "Arxiu contraportada") or [None])[0]}
        if (P(o, "Format PDF") or "").startswith("Contraportada") and contra is None:
            contra = item
        else:
            ofertes.append(item)
    dades["ofertes"] = ofertes
    dades["contraportada"] = contra

    # Índex de museus i espais
    dades["museus"] = [{"nom": titol(p), "tipus": P(p, "Tipus d'espai") or "Altres",
                        "adreca": P(p, "Adreça") or "", "horari": P(p, "Horari") or ""}
                       for p in llocs.values() if P(p, "Surt a l'índex de museus")]
    return dades
