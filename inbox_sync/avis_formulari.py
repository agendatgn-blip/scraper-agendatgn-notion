#!/usr/bin/env python3
"""
AgendaTGN - Avís d'activitats noves del formulari web
=====================================================
El formulari públic "Envia la teva activitat" (vista formulari de Notion,
enllaçat des d'agendatgn.cat/o/envia) crea pàgines a 📥 INBOX AGENDA però
sense "Tipus entrada" ni "Estat revisió" (els formularis de Notion no deixen
posar valors per defecte, i les automatitzacions de Notion són de pagament).

Cada 15 minuts (GitHub Actions), aquest script:

1. Busca a INBOX AGENDA les entrades creades pel formulari: sense
   "Tipus entrada", sense "Font" i sense "Model IA" (el scraper i el bot
   sempre n'omplen algun), creades a partir del 28/11/2026.
2. Les marca amb "Tipus entrada" = "Formulari" i "Estat revisió" =
   "Pendent revisar", perquè surtin a la vista "Per revisar" i no es tornin
   a avisar.
3. Envia un missatge per Telegram amb el nom, la data, el lloc, el contacte
   i l'enllaç a Notion.

No aprova res: la revisió continua sent manual.

Variables d'entorn (GitHub Actions Secrets, ja existents):
  NOTION_TOKEN, NOTION_INBOX_DATASOURCE_ID, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
"""

import os
import sys

import requests

NOTION_API = "https://api.notion.com/v1"
NOTION_VERSION = "2025-09-03"
DES_DE = "2026-11-28T00:00:00+01:00"  # el formulari es va crear aquest dia

REQUIRED_ENV = ["NOTION_TOKEN", "NOTION_INBOX_DATASOURCE_ID", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]


def headers():
    return {
        "Authorization": f"Bearer {os.environ['NOTION_TOKEN']}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json",
    }


def text_de(prop):
    if not prop:
        return ""
    t = prop.get("type")
    if t in ("title", "rich_text"):
        return "".join(x.get("plain_text", "") for x in prop.get(t) or []).strip()
    if t == "select":
        return (prop.get("select") or {}).get("name", "")
    if t == "url":
        return prop.get("url") or ""
    if t == "date":
        d = prop.get("date") or {}
        ini, fi = d.get("start") or "", d.get("end") or ""
        return f"{ini[:16].replace('T', ' ')}" + (f" → {fi[:16].replace('T', ' ')}" if fi else "")
    return ""


def entrades_noves():
    ds = os.environ["NOTION_INBOX_DATASOURCE_ID"].replace("collection://", "")
    body = {
        "filter": {
            "and": [
                {"property": "Tipus entrada", "select": {"is_empty": True}},
                {"property": "Font", "select": {"is_empty": True}},
                {"property": "Model IA", "select": {"is_empty": True}},
                {"timestamp": "created_time", "created_time": {"on_or_after": DES_DE}},
            ]
        },
        "page_size": 50,
    }
    r = requests.post(f"{NOTION_API}/data_sources/{ds}/query", headers=headers(), json=body, timeout=30)
    r.raise_for_status()
    return r.json().get("results", [])


def marca(page_id, ja_te_estat):
    props = {"Tipus entrada": {"select": {"name": "Formulari"}}}
    if not ja_te_estat:
        props["Estat revisió"] = {"select": {"name": "Pendent revisar"}}
    r = requests.patch(f"{NOTION_API}/pages/{page_id}", headers=headers(), json={"properties": props}, timeout=30)
    r.raise_for_status()


def avisa(text):
    tok, chat = os.environ["TELEGRAM_BOT_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]
    r = requests.post(
        f"https://api.telegram.org/bot{tok}/sendMessage",
        json={"chat_id": chat, "text": text, "disable_web_page_preview": True},
        timeout=30,
    )
    r.raise_for_status()


def main():
    falten = [v for v in REQUIRED_ENV if not os.environ.get(v)]
    if falten:
        print(f"ERROR: falten variables d'entorn: {', '.join(falten)}")
        sys.exit(1)

    pagines = entrades_noves()
    print(f"Entrades noves del formulari: {len(pagines)}")
    errors = 0
    for p in pagines:
        pr = p.get("properties", {})
        nom = text_de(pr.get("Nom provisional")) or "(sense nom)"
        data = text_de(pr.get("Data detectada"))
        hora = text_de(pr.get("Hora detectada"))
        lloc = text_de(pr.get("Lloc detectat"))
        org = text_de(pr.get("Organitzador detectat"))
        contacte = text_de(pr.get("Notes revisió"))
        linies = [f"📅 Nova activitat al formulari: {nom}"]
        if data or hora:
            linies.append(f"🗓 {data} {hora}".strip())
        if lloc:
            linies.append(f"📍 {lloc}")
        if org:
            linies.append(f"👥 {org}")
        if contacte:
            linies.append(f"☎️ {contacte}")
        linies.append(f"👉 Revisa-la: {p.get('url', '')}")
        try:
            # Primer es marca: si l'avís fallés, no es tornaria a avisar en bucle,
            # però l'entrada ja surt a "Per revisar".
            marca(p["id"], bool(text_de(pr.get("Estat revisió"))))
            avisa("\n".join(linies))
            print(f"  OK: {nom}")
        except requests.RequestException as e:
            errors += 1
            print(f"  ERROR amb '{nom}': {e}")
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
