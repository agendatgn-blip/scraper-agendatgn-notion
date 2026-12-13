"""Dades editorials del carrusel, compartint els criteris del PDF."""
import notion_dades as nd

HOOKS = (
    "Què fem aquest cap de setmana?",
    "Tot el que no et pots perdre a TGN",
    "Tarragona no s'atura!",
    "Qui diu que a Tarragona no es fa res?",
    "Els millors plans en un sol lloc",
    "Menys sofà, més Tarragona!",
)

def dades_portada(ed):
    """Compta actes de l'agenda i exposicions del PDF; no publicitat ni avançaments."""
    amagar = ed.get("amagar", set())
    acts = ed["activitats"]
    expos = [] if "Exposicions" in amagar else nd.sense_duplicats(
        [a for a in acts if nd.es_expo_llarga(a)] + ed.get("expos_setmana", []))
    ids_expos = {a["id"] for a in expos}
    if "Exposicions" not in amagar:
        ids_expos |= {a["id"] for a in acts if nd.es_expo_llarga(a)}
    ids = {a["id"] for a in acts if a["id"] not in ids_expos and a.get("dia")}
    ids.update(a["id"] for a in expos)
    total = len(ids)
    # "Més de" exigeix que el llindar sigui estrictament inferior.
    llindar = ((total - 1) // 10) * 10 if total > 10 else 0
    if llindar:
        subtitol = f"Recomanacions i més de {llindar} plans a Tarragona"
    elif total:
        subtitol = f"Recomanacions i {total} {'pla' if total == 1 else 'plans'} a Tarragona"
    else:
        subtitol = "Recomanacions culturals a Tarragona"
    return {
        "hook": ed.get("hook_carrusel") or HOOKS[0],
        "subtitol": subtitol,
        "text_complementari": ed.get("subtitol_carrusel") or "",
        "imatge": (ed.get("imatge_carrusel") or ed.get("portada") or [None])[0],
        "total": total,
    }
