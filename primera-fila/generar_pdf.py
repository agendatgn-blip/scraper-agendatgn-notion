#!/usr/bin/env python3
"""
GENERADOR DEL PDF DE PRIMERA FILA
=================================
1. Busca a Notion l'edició en estat "Maquetant" (o la que li diguis amb --edicio).
2. Dibuixa el mapa de la setmana (mapa_setmana.py) i numera els llocs.
3. Munta totes les pàgines amb el disseny de Primera Fila i en fa un PDF A4.
4. El puja a Google Drive, t'envia el PDF per Telegram i posa l'edició en "Revisió"
   amb el "Link descàrrega" omplert.

Ús:
  python generar_pdf.py                    # edició en "Maquetant"
  python generar_pdf.py --edicio URL       # una edició concreta
  python generar_pdf.py --local            # només genera el PDF (no puja ni toca Notion)
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

import requests

import notion_dades as nd
import plantilles as T

AQUI = Path(__file__).resolve().parent
WHATSAPP = "https://whatsapp.com/channel/0029VaDHGB6Elagyhppwfz2x"
MAX_PER_PAGINA = 7

GRUPS_MUSEUS = [
    ("MUSEUS I CENTRES D'ART", {"Museu", "Galeria / art"}),
    ("PATRIMONI", {"Patrimoni"}),
    ("ESPAIS CULTURALS I SALES", {"Teatre / auditori", "Sala de concerts", "Espai jove / cívic", "Llibreria", "Altres", "Bar / restaurant"}),
]


def num_txt(x):
    return f"{int(x):,}".replace(",", ".") if x else ""


def repartir(llista, maxim):
    """Parteix en pàgines equilibrades (10 -> 5+5, 9 -> 5+4...)."""
    if len(llista) <= maxim:
        return [llista]
    n = math.ceil(len(llista) / maxim)
    mida = math.ceil(len(llista) / n)
    return [llista[i:i + mida] for i in range(0, len(llista), mida)]


def mapa(edicio_id, sortida):
    """Executa mapa_setmana.py i torna (dades_json, carpeta) o (None, None)."""
    try:
        subprocess.run([sys.executable, str(AQUI / "mapa_setmana.py"), "--edicio", edicio_id, "--sortida", str(sortida)],
                       check=True, cwd=AQUI, timeout=900)
    except Exception as e:  # noqa: BLE001
        print(f"Avís: el mapa no s'ha pogut generar ({e}). El PDF sortirà sense mapa.")
        return None, None
    fitxers = sorted(Path(sortida).glob("*/llocs_setmana.json"), key=lambda p: p.stat().st_mtime)
    if not fitxers:
        return None, None
    return json.loads(fitxers[-1].read_text(encoding="utf-8")), fitxers[-1].parent


def png_uri(path):
    import base64
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


def muntar(ed, mapa_dades, mapa_dir):
    ctx = {"dates": T.dates_txt(ed["ini"], ed["fi"]), "whatsapp": WHATSAPP,
           "subs_txt": num_txt(ed["subscriptors"]), "seg_txt": num_txt(ed["seguidors"]), "n_dia": {}}
    nums = (mapa_dades or {}).get("activitat_num", {})
    pagines = []

    # Exposicions: totes les obertes aquella setmana (de l'agenda) + les llargues vinculades a l'edició.
    # Les d'un sol dia (inauguracions, visites) es queden a la pàgina del seu dia.
    amagar = ed.get("amagar", set())
    expos = [] if "Exposicions" in amagar else nd.sense_duplicats(
        [a for a in ed["activitats"] if nd.es_expo_llarga(a)] + ed.get("expos_setmana", []))
    ids_expos = {a["id"] for a in expos} | (set() if "Exposicions" in amagar else
                                             {a["id"] for a in ed["activitats"] if nd.es_expo_llarga(a)})
    print(f"Exposicions obertes aquesta setmana: {len(expos)}")

    # Totes les activitats marcades com a destacades tenen fitxa visual, sense límit diari.
    # No es modifica el checkbox de Notion.
    for a in ed["activitats"]:
        a["foto_destacada"] = False
    dies = [a for a in ed["activitats"] if a["id"] not in ids_expos]
    for dia in {a["dia"] for a in dies}:
        marcades = sorted([a for a in dies if a["dia"] == dia and a["destacada"]],
                           key=lambda a: (not bool(a["imatges"]), nd.minuts(a["hora"]), a["nom"], a["id"]))
        for a in marcades:
            a["foto_destacada"] = True
    futurs = [] if "Pròximament" in amagar else [a for a in ed.get("proximament", []) if a["id"] not in ids_expos]
    # Només descarreguem imatges que apareixen al document.
    visuals = [a for a in dies if a["foto_destacada"]] + expos + ed.get("destacats_portada", []) + futurs
    nd.precarrega_imatges(([ed["portada"][0]] if ed["portada"] else []) +
                          [a["imatges"][0] for a in visuals if a["imatges"]])
    ed["portada_uri"] = nd.imatge_data_uri(ed["portada"][0]) if ed["portada"] else None
    ids_visuals = {a["id"] for a in visuals}
    for a in ed["activitats"] + expos + futurs:
        a["img"] = nd.imatge_data_uri(a["imatges"][0]) if a["id"] in ids_visuals and a["imatges"] else None
        a["hora_curta"] = a["hora"] or ""
    # Els enllaços de mapa existents es mantenen a la fitxa.
    llocs_per_num = {x["num"]: x for x in (mapa_dades or {}).get("llocs", [])}
    for a in dies:
        a["google_maps"] = llocs_per_num.get(nums.get(a["id"]), {}).get("google_maps", "")

    # 1-2 · Portada i canal
    pagines.append(T.portada(ctx, ed))
    if amagar:
        print("Seccions amagades:", ", ".join(sorted(amagar)))
    if "Canal WhatsApp" not in amagar:
        pagines.append(T.canal(ctx))

    # 3 · Article
    if ed.get("article") and "Article" not in amagar:
        art = ed["article"]
        art["imatge_uri"] = nd.imatge_data_uri(art["imatge"]) if art["imatge"] else None
        pagines.append(T.article(ctx, art))

    # Tots els actes diaris, inclosos els de festes de barri, en una sola agenda.
    # Les exposicions de llarga durada tenen el seu índex separat.
    import unicodedata
    def clau_cat(a):
        return unicodedata.normalize("NFKD", T.categoria(a)).casefold()
    for dia in sorted({a["dia"] for a in dies if a["dia"]}):
        del_dia = [a for a in dies if a["dia"] == dia]
        destacades = sorted([a for a in del_dia if a["foto_destacada"]],
                             key=lambda a: (a.get("ordre_destacat") is None, a.get("ordre_destacat") if a.get("ordre_destacat") is not None else 0, nd.minuts(a["hora"]), a["nom"]))
        resta = sorted([a for a in del_dia if not a["foto_destacada"]],
                       key=lambda a: (clau_cat(a), nd.minuts(a["hora"]), a["nom"]))
        ctx["n_dia"][dia] = len(del_dia)
        pagines.append(T.pagina_dia(ctx, dia, destacades + resta, False, nums))
    pendents = [a for a in dies if not a["dia"]]
    if pendents:
        raise ValueError(f"{len(pendents)} activitats sense data: cal revisar-les a Notion abans de generar el PDF")

    # 6 · Exposicions
    if expos:
        def de_mes(d):
            mes = T.MESOS[d.month - 1]
            return f"d'{mes}" if mes[0] in "aeiou" else f"de {mes}"

        def fila(a):
            if ed["ini"] and a["dia"] and a["dia"] >= ed["ini"]:
                quan = f"Des del {a['dia'].day} {de_mes(a['dia'])}"
            elif a["durada"] == "Permanent":
                quan = "Permanent"
            elif a["fi"]:
                quan = f"Fins al {a['fi'].day} {de_mes(a['fi'])}"
            else:
                quan = ""
            return {"nom": a["nom"], "lloc": a["lloc"], "quan": quan, "preu": a["preu"], "img": a["img"],
                    "reserva": a.get("reserva", "")}
        expos.sort(key=lambda a: (a["fi"] or ed["fi"], a["nom"] or ""))
        nov = [a for a in expos if ed["ini"] and a["dia"] and a["dia"] >= ed["ini"]]
        ult = [a for a in expos if a not in nov and a["durada"] != "Permanent" and a["fi"] and ed["fi"] and a["fi"] <= ed["fi"] + timedelta(days=7)]
        cur = [a for a in expos if a not in nov and a not in ult]
        files = [("NOVETATS", nov), ("EN CURS", cur), ("ÚLTIMS DIES", ult)]
        plans = [(g, [fila(a) for a in l]) for g, l in files]
        # com a molt 7 files per pàgina
        pag, compte = [], 0
        for g, l in plans:
            for x in l:
                if compte == 6:
                    pagines.append(T.pagina_expos(ctx, pag))
                    pag, compte = [], 0
                if not pag or pag[-1][0] != g:
                    pag.append((g, []))
                pag[-1][1].append(x)
                compte += 1
        if pag:
            pagines.append(T.pagina_expos(ctx, pag))

    # 7 · Museus i espais
    if ed["museus"] and "Museus" not in amagar:
        grups = []
        for nom, tipus in GRUPS_MUSEUS:
            items = sorted([m for m in ed["museus"] if m["tipus"] in tipus], key=lambda m: m["nom"])
            if items:
                grups.append((nom, items[:12]))
        if grups:
            for nom, items in grups:
                for tros in repartir(items, 12):
                    pagines.append(T.pagina_museus(ctx, [(nom, tros)]))

    # 10 · Comunitat
    if "Comunitat" not in amagar:
        pagines.append(T.pagina_comunitat(ctx))

    # 11 · Mapa, zoom i llocs
    if mapa_dades and mapa_dir and (mapa_dir / "mapa_general.png").exists():
        llocs = mapa_dades["llocs"]
        fora = [x for x in llocs if x["num"] in mapa_dades.get("fora_del_mapa", [])]
        te_zoom = mapa_dades.get("zoom", {}).get("existeix") and (mapa_dir / "mapa_zoom.png").exists()
        if "Mapa" not in amagar:
            pagines.append(T.pagina_mapa(ctx, png_uri(mapa_dir / "mapa_general.png"), fora, te_zoom, len(llocs)))
            if te_zoom:
                pagines.append(T.pagina_zoom(ctx, png_uri(mapa_dir / "mapa_zoom.png")))
        for tros in [llocs[i:i + 16] for i in range(0, len(llocs), 16)]:
            if "Llocs" not in amagar:
                pagines.append(T.pagina_llocs(ctx, tros))

    # Pròximament: quatre fitxes com a màxim per pàgina; no hi ha límit total.
    trossos_futurs = repartir(futurs, 4) if futurs else []
    for i, tros in enumerate(trossos_futurs, 1):
        pagines.append(T.pagina_proximament(ctx, tros, i, len(trossos_futurs)))
    print(f"Pròximament: {len(futurs)} activitats")
    # Secció comercial única, després de tots els continguts editorials.
    if ed.get("negoci") and "Negoci" not in amagar:
        b = ed["negoci"]
        b["foto_uri"] = nd.imatge_data_uri(b["foto"]) if b["foto"] else None
        pagines.append(T.pagina_negoci(ctx, b))

    if ed["ofertes"] and "Ofertes" not in amagar:
        for o in ed["ofertes"]:
            o["img"] = nd.imatge_data_uri(o["imatge"]) if o["imatge"] else None
        trossos = [ed["ofertes"][i:i + 3] for i in range(0, len(ed["ofertes"]), 3)]
        for i, tros in enumerate(trossos, 1):
            pagines.append(T.pagina_ofertes(ctx, tros, i, len(trossos)))

    # 12 · Contraportada (dins la mateixa secció comercial)
    if ed.get("contraportada") and "Contraportada" not in amagar:
        c = ed["contraportada"]
        c["arxiu_uri"] = nd.imatge_data_uri(c["arxiu"] or c["imatge"]) if (c["arxiu"] or c["imatge"]) else None
        pagines.append(T.contraportada(ctx, c))

    return T.document(pagines), len(pagines)


def a_pdf(html, sortida_pdf):
    from playwright.sync_api import sync_playwright
    # L'HTML va a un fitxer i el navegador l'obre (amb set_content, un HTML gran el feia petar)
    html_path = Path(sortida_pdf).with_suffix(".html")
    html_path.write_text(html, encoding="utf-8")
    print(f"HTML: {len(html) / 1_000_000:.1f} MB")
    with sync_playwright() as p:
        nav = p.chromium.launch(args=["--disable-dev-shm-usage"])
        pg = nav.new_page()
        pg.goto(html_path.resolve().as_uri(), wait_until="networkidle", timeout=180_000)
        pg.evaluate("document.fonts.ready")
        try:  # espera que el script AJUST hagi col·locat les imatges
            pg.wait_for_selector("body[data-ajustat]", state="attached", timeout=30_000)
        except Exception as e:  # noqa: BLE001
            print(f"Avís: no s'ha confirmat l'ajust d'imatges ({e!r})")
        pg.wait_for_timeout(1500)
        ids_abans = pg.locator(".v2-day [data-act]").evaluate_all("(els) => els.map(e=>e.dataset.act)")
        # Paginació real de les llistes: cap activitat es retalla.
        pg.evaluate("""() => {
          for (const section of Array.from(document.querySelectorAll('.v2-day'))) {
            const original = section.querySelector('.v2-body');
            const items = Array.from(original.children);
            original.replaceChildren();
            let page = section, body = original, category = null;
            const fits = () => body.getBoundingClientRect().bottom + 10 <= page.getBoundingClientRect().bottom -
              parseFloat(getComputedStyle(page).paddingBottom) - page.querySelector('.foot').getBoundingClientRect().height;
            const nextPage = () => {
              const next = section.cloneNode(true);
              next.removeAttribute('id'); next.classList.add('continuacio');
              next.querySelector('.v2-body').replaceChildren();
              next.querySelector('.chip').textContent = 'Continuació · més plans del dia';
              page.after(next); page = next; body = next.querySelector('.v2-body');
            };
            for (let i=0; i<items.length; i++) {
              const item = items[i];
              const isHeader = item.matches('.v2-category,.v2-label');
              if (isHeader) {
                category = item;
                body.append(item);
                if (items[i+1]) {
                  const probe = items[i+1].cloneNode(true); body.append(probe);
                  const ok = fits(); probe.remove();
                  if (!ok) { item.remove(); nextPage(); body.append(item); }
                }
              } else {
                body.append(item);
                if (!fits()) {
                  item.remove(); nextPage();
                  if (category) body.append(category.cloneNode(true));
                  body.append(item);
                  if (!fits()) throw Error('Activitat massa llarga: '+item.textContent);
                }
              }
            }
          }
          document.querySelectorAll('.pg').forEach((page,i) => {
            const foot = page.querySelector('.foot span:last-child');
            if (foot) foot.textContent = foot.textContent.replace(/ · \\d+$/, ' · '+(i+1));
          });
        }""")
        # Verificar que la paginació no ha perdut ni duplicat activitats diàries.
        ids = pg.locator(".v2-day [data-act]").evaluate_all("(els) => els.map(e=>e.dataset.act)")
        if sorted(ids) != sorted(ids_abans) or len(ids) != len(set(ids)):
            raise RuntimeError("Activitats perdudes o duplicades després de paginar")
        # Ajustar només tipografia en títols llargs, mai estirar la retícula.
        pg.evaluate("""() => {
          for (const card of document.querySelectorAll('.v2-feature')) {
            const info=card.querySelector('.v2-feature-info'), title=card.querySelector('.v2-title');
            const desc=card.querySelector('.v21-blurb');
            for (let i=0;i<12 && info.scrollHeight>info.clientHeight+1;i++) {
              const size=parseFloat(getComputedStyle(title).fontSize);
              if(size>12) title.style.fontSize=(size-1)+'px';
              else if(desc && parseFloat(getComputedStyle(desc).fontSize)>10)
                desc.style.fontSize=(parseFloat(getComputedStyle(desc).fontSize)-1)+'px';
              else break;
            }
          }
        }""")
        avisos = pg.evaluate("""() => Array.from(document.querySelectorAll('.v2-feature-info,.cover-teaser-text')).filter(e => e.scrollHeight > e.clientHeight+3 || e.scrollWidth > e.clientWidth+3).map(e => e.textContent.trim().slice(0,120))""")
        if avisos:
            print("Avís: textos llargs a revisar:", avisos)
        pg.evaluate("""() => {
          for (const info of document.querySelectorAll('.proxim-info')) {
            const title=info.querySelector('.proxim-title');
            for(let i=0;i<8 && info.scrollHeight>info.clientHeight+1;i++)
              title.style.fontSize=(parseFloat(getComputedStyle(title).fontSize)-1)+'px';
          }
        }""")
        if pg.evaluate("() => Array.from(document.querySelectorAll('.proxim-info')).some(e=>e.scrollHeight>e.clientHeight+3)"):
            raise RuntimeError("Text massa llarg a Pròximament: revisar el Títol curt PDF")
        n_pag = pg.locator(".pg").count()
        # Aturem la publicació si alguna secció supera la seva pàgina.
        problemes = pg.evaluate("""() => Array.from(document.querySelectorAll('.pg')).map((p,i) => {
          const r=p.getBoundingClientRect(); const end=r.bottom-parseFloat(getComputedStyle(p).paddingBottom);
          return Array.from(p.children).some(c=>c.getBoundingClientRect().bottom>end+3) ? i+1 : null;
        }).filter(Boolean)""")
        if problemes:
            raise RuntimeError(f"Pàgines desbordades: {problemes}")
        pg.pdf(path=str(sortida_pdf), print_background=True, prefer_css_page_size=True)
        nav.close()
        return n_pag


def pujar_drive(path, nom):
    cid, sec, ref = (os.environ.get(k) for k in ["GOOGLE_OAUTH_CLIENT_ID", "GOOGLE_OAUTH_CLIENT_SECRET", "GOOGLE_OAUTH_REFRESH_TOKEN"])
    carpeta = os.environ.get("DRIVE_PDF_FOLDER_ID") or os.environ.get("DRIVE_FOLDER_ID")
    if not (cid and sec and ref):
        print("Drive no configurat: el PDF no es puja.")
        return None
    tok = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": cid, "client_secret": sec, "refresh_token": ref, "grant_type": "refresh_token"}).json()["access_token"]
    h = {"Authorization": f"Bearer {tok}"}
    meta = {"name": nom, "mimeType": "application/pdf"}
    if carpeta:
        meta["parents"] = [carpeta]
    r = requests.post("https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,webViewLink",
                      headers=h, timeout=300, files={
                          "metadata": ("metadata", json.dumps(meta), "application/json"),
                          "file": (nom, Path(path).read_bytes(), "application/pdf")})
    r.raise_for_status()
    f = r.json()
    requests.post(f"https://www.googleapis.com/drive/v3/files/{f['id']}/permissions", headers=h, timeout=30,
                  json={"role": "reader", "type": "anyone"})
    return f["webViewLink"]


def avisar_telegram(path, text):
    """Envia el PDF per Telegram. Si falla, ho diu al registre i envia almenys el missatge amb l'enllaç."""
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not (tok and chat):
        print("Avís Telegram: falta TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID. No s'envia res.")
        return
    api = f"https://api.telegram.org/bot{tok}"
    try:
        with open(path, "rb") as f:
            r = requests.post(f"{api}/sendDocument", timeout=180,
                              data={"chat_id": chat, "caption": text[:1000]},
                              files={"document": (Path(path).name, f, "application/pdf")})
        if r.ok and r.json().get("ok"):
            print("Telegram: PDF enviat ✓")
            return
        print(f"Avís Telegram (PDF): {r.status_code} {r.text[:300]}")
    except Exception as e:  # noqa: BLE001
        print(f"Avís Telegram (PDF): {e}")
    try:
        r = requests.post(f"{api}/sendMessage", timeout=60, json={"chat_id": chat, "text": text})
        print("Telegram: missatge amb l'enllaç enviat ✓" if r.ok else f"Avís Telegram (missatge): {r.status_code} {r.text[:300]}")
    except Exception as e:  # noqa: BLE001
        print(f"Avís Telegram (missatge): {e}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--edicio", help="URL o id de l'edició")
    ap.add_argument("--local", action="store_true", help="Només genera el PDF, sense pujar-lo ni tocar Notion")
    ap.add_argument("--sense-mapa", action="store_true")
    ap.add_argument("--sortida", default="sortida")
    a = ap.parse_args()
    if os.environ.get('GITHUB_REF_NAME', 'main') != 'main':
        a.local = True
        if not a.edicio:
            ap.error('En branca de prova cal indicar --edicio explícitament')

    token = os.environ.get("NOTION_TOKEN")
    if not token:
        sys.exit("Falta NOTION_TOKEN")
    n = nd.Notion(token)
    edicio_id = None
    if a.edicio:
        m = re.findall(r"[0-9a-f]{32}", a.edicio.replace("-", ""))
        edicio_id = m[-1] if m else a.edicio
    ed = nd.carregar_edicio(n, edicio_id)
    if not ed:
        print('Cap edició en estat "Maquetant". No hi ha res a fer.')
        return
    print(f"Edició: {ed['nom']} · {len(ed['activitats'])} activitats")

    sortida = AQUI / a.sortida
    sortida.mkdir(exist_ok=True)
    sense = a.sense_mapa or {"Mapa", "Llocs"} <= ed.get("amagar", set())
    dades_mapa, dir_mapa = (None, None) if sense else mapa(ed["id"], sortida)

    html, n_pag = muntar(ed, dades_mapa, dir_mapa)
    slug = re.sub(r"[^a-z0-9]+", "-", ed["nom"].lower()).strip("-") or "primera-fila"
    (sortida / f"{slug}.html").write_text(html, encoding="utf-8")
    pdf = sortida / f"Primera-Fila-{slug}.pdf"
    n_pag = a_pdf(html, pdf)
    print(f"PDF: {pdf} ({n_pag} pàgines)")

    if a.local:
        return
    link = None
    try:
        link = pujar_drive(pdf, pdf.name)
        print(f"Drive: {link}")
    except Exception as e:  # noqa: BLE001
        print(f"Avís Drive: {e}")
    props = {"PDF maquetat": {"checkbox": True}, "Estat": {"select": {"name": "Revisió"}}}
    if link:
        props["Link descàrrega"] = {"url": link}
    n.update(ed["id"], props)
    avisar_telegram(pdf, f"📰 {ed['nom']}: PDF llest per revisar ({n_pag} pàgines)." + (f"\n{link}" if link else ""))
    print("Fet! L'edició ja és a 'Revisió'.")


if __name__ == "__main__":
    main()
