"""Exportació local de carrusels editorials 1080 x 1350. No publica ni modifica Notion."""
import argparse
import os
import re
from pathlib import Path
from html import escape as e
import unicodedata
import json
from playwright.sync_api import sync_playwright
import notion_dades as nd
import carrusel_dades as cd
from plantilles import dates_txt, MESOS, DIES, FONTS

GROUPS = [
    ("PLANS EN FAMÍLIA", {"familiar"}),
    ("MÚSICA EN DIRECTE", {"musica"}),
    ("CINEMA I PANTALLES", {"cinema"}),
    ("TEATRE I ESCENA", {"teatre", "dansa", "monolegs", "humor", "comedia"}),
    ("ART I EXPOSICIONS", {"exposicio", "art", "patrimoni"}),
    ("LLIBRES I IDEES", {"literatura", "poesia", "conferencia"}),
    ("FEM BARRI", {"mercat", "gastronomia", "festa popular"}),
    ("MÉS PLANS", set()),
]
CSS = """
*{box-sizing:border-box}body{margin:0;background:#faf4e9;color:#1039ae;font-family:Archivo,Arial,sans-serif}
.slide{width:1080px;height:1350px;position:relative;overflow:hidden;padding:54px 60px 48px;display:flex;flex-direction:column;gap:22px;background:#faf4e9}
.brand{flex-shrink:0;font-size:30px;font-weight:800;letter-spacing:-1px;border-bottom:5px solid #1039ae;padding-bottom:15px;display:flex;justify-content:space-between;align-items:center}
.brand small{font-size:20px;letter-spacing:2px}.brand b{border-bottom:7px solid #f50088}
h1,h2,p{margin:0;min-width:0;overflow-wrap:anywhere}h1,h2{font-family:Anton,'Arial Narrow',sans-serif;font-weight:400;text-transform:uppercase;line-height:1.22}
h1{flex-shrink:0;font-size:112px;letter-spacing:-1px}h2{flex-shrink:0;font-size:76px}.pink{color:#d60072}
.kicker{flex-shrink:0;font-size:25px;font-weight:800;letter-spacing:3px}.subtitle{flex-shrink:0;font-size:38px;line-height:1.1;font-weight:800;border-left:15px solid #f50088;padding-left:22px}
.hero{flex:1 1 0;min-height:0;position:relative;overflow:hidden;background:#1039ae;clip-path:polygon(0 2%,13% 0,27% 2%,40% 0,60% 2%,75% 0,100% 1%,100% 98%,87% 100%,70% 98%,54% 100%,35% 98%,17% 100%,0 98%)}
 .hero img{position:absolute;inset:0}.hero img,.photo img{width:100%;height:100%;object-fit:cover;display:block}.placeholder{height:100%;display:grid;place-items:center;background:#1039ae;color:#fff;font-size:32px;font-weight:800;text-align:center;padding:20px}
.date{flex-shrink:0;background:#ffd600;font-size:34px;font-weight:800;text-align:center;padding:15px}.footer{flex-shrink:0;margin-top:auto;border-top:4px solid currentColor;padding-top:12px;display:flex;justify-content:space-between;font-size:19px;font-weight:800;letter-spacing:1px}
.cta{background:#1039ae;color:white;justify-content:space-between}.cta .brand{border-color:white}.cta h1{font-size:120px;color:#ffd600}.cta p{font-size:46px;font-weight:800;line-height:1.15}.cta .keyword{background:#f50088;padding:24px;text-align:center;font-family:Anton,sans-serif;font-size:108px;line-height:1.05}.cta .date{color:#1039ae}
.events{gap:20px}.events h2{border-left:16px solid #f50088;padding-left:18px}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;flex:1;min-height:0;align-content:start}
.event{height:400px;display:flex;flex-direction:column;border:3px solid #1039ae;min-width:0;background:#faf4e9}
.photo{height:190px;flex-shrink:0;overflow:hidden}.event-info{padding:10px 14px;display:flex;flex-direction:column;gap:7px;flex:1;min-height:0;overflow-wrap:anywhere}
.when{background:#ffd600;font-size:22px;font-weight:800;align-self:flex-start;padding:4px 8px}.event-title{font-size:31px;font-weight:800;line-height:1.08}.meta{font-size:23px;line-height:1.15}.cat{font-size:18px;color:#d60072;font-weight:800;text-transform:uppercase;margin-top:auto}
.end{background:#f50088;color:white;justify-content:space-between}.end .brand{border-color:white}.end h1{font-size:110px}.end .keyword{background:#1039ae;color:white}.end .date{color:#1039ae}
"""
def norm(s):
    return unicodedata.normalize("NFKD",s or "").encode("ascii","ignore").decode().lower()

def select_groups(ed):
    buckets=[[] for _ in GROUPS]
    seen=set()
    for a in sorted(ed["activitats"],key=lambda a:(a.get("dia") is None,a.get("dia"),nd.minuts(a.get("hora")),a["nom"])):
        if not a.get("destacada") or not a.get("dia") or a["id"] in seen:
            continue
        if ed.get("ini") and a["dia"] < ed["ini"] or ed.get("fi") and a["dia"] > ed["fi"]:
            continue
        seen.add(a["id"])
        cat=norm(a.get("categoria"))
        idx=next((i for i,(_,cats) in enumerate(GROUPS) if cat in cats),len(GROUPS)-1)
        buckets[idx].append(a)
    for (name,_),items in zip(GROUPS,buckets):
        for i in range(0,len(items),4):
            yield name,items[i:i+4]

def brand():
    return '<div class="brand"><b>AgendaTGN</b><small>PRIMERA FILA · GUIA CULTURAL</small></div>'

def footer(i,n):
    return f'<div class="footer"><span>ESTIMA LA CULTURA · ESTIMA TARRAGONA</span><span>{i:02}/{n:02}</span></div>'

def photo(uri, label):
    return f'<img src="{uri}" alt="">' if uri else f'<div class="placeholder">{e(label)}</div>'

def card(a):
    dia=a["dia"]
    when=f"{DIES[dia.weekday()]} {dia.day} · {a.get('hora') or 'Hora per confirmar'}"
    img=nd.imatge_data_uri(a["imatges"][0]) if a.get("imatges") else None
    return f"""<article class="event" data-id="{e(a['id'])}"><div class="photo">{photo(img,a.get('cat') or 'Cultura')}</div>
<div class="event-info"><div class="when">{e(when)}</div><div class="event-title">{e(a.get('titol_curt') or a['nom'])}</div>
<div class="meta">{e(a.get('lloc') or 'Lloc per confirmar')}</div><div class="cat">{e(a.get('cat') or 'Cultura')}</div></div></article>"""

def render(ed,out):
    info=cd.dades_portada(ed)
    groups=list(select_groups(ed))
    n=len(groups)+3
    date=e(dates_txt(ed["ini"],ed["fi"]))
    words=info["hook"].split()
    split=max(1,len(words)//2)
    headline=e(" ".join(words[:split]))+" <span class=\"pink\">"+e(" ".join(words[split:]))+"</span>"
    img=nd.imatge_data_uri(info["imatge"]) if info["imatge"] else None
    slides=[f"""<section class="slide">{brand()}<div class="kicker">MÚSICA · TEATRE · CINEMA · I MÉS</div>
<h1>{headline}</h1><p class="subtitle">{e(info['subtitol'])}</p>
<div class="hero">{photo(img,'Agenda cultural de Tarragona')}</div><div class="date">{date}</div>{footer(1,n)}</section>""",
    f"""<section class="slide cta">{brand()}<h1>NO ET QUEDIS<br>A CASA!</h1><p>{e(info['subtitol'])}</p>
<div class="keyword">ESCRIU AGENDA</div><p>I t’enviem l’agenda completa en PDF. Gratis!</p><div class="date">{date}</div>{footer(2,n)}</section>"""]
    for i,(name,items) in enumerate(groups,3):
        slides.append(f"""<section class="slide events">{brand()}<h2>{e(name)}</h2><div class="grid">{''.join(card(a) for a in items)}</div>{footer(i,n)}</section>""")
    slides.append(f"""<section class="slide cta end">{brand()}<h1>TOTA LA CULTURA<br>DE TARRAGONA.</h1><p>Gratis. Cada setmana.</p><div class="keyword">AGENDA</div><p>Comenta AGENDA i rep Primera Fila. Subscriu-te al canal de WhatsApp.</p>{footer(n,n)}</section>""")
    out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(args=["--disable-dev-shm-usage"])
        page=browser.new_page(viewport={"width":1080,"height":1350},device_scale_factor=1)
        for i,slide in enumerate(slides,1):
            page.set_content('<!doctype html><html lang="ca"><head><meta charset="utf-8">'+FONTS+'<style>'+CSS+'</style></head><body>'+slide+'</body></html>',wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            page.evaluate("""() => {
              for(const el of document.querySelectorAll('h1,h2')){
                const min=el.tagName==='H1'?58:40;
                while((el.scrollWidth>el.clientWidth+1 || el.scrollHeight>el.clientHeight+3 || el.getBoundingClientRect().height>340) && parseFloat(getComputedStyle(el).fontSize)>min)
                  el.style.fontSize=(parseFloat(getComputedStyle(el).fontSize)-2)+'px';
                if(el.scrollHeight>el.clientHeight+3) el.style.paddingBottom=(el.scrollHeight-el.clientHeight+4)+'px';
              }
              for(const info of document.querySelectorAll('.event-info')){
                const t=info.querySelector('.event-title');
                while(info.scrollHeight>info.clientHeight+1 && parseFloat(getComputedStyle(t).fontSize)>20)
                  t.style.fontSize=(parseFloat(getComputedStyle(t).fontSize)-1)+'px';
              }
            }""")
            issues=page.evaluate("""() => {
              const s=document.querySelector('.slide'),r=s.getBoundingClientRect();
              const end=r.bottom-parseFloat(getComputedStyle(s).paddingBottom);
              return [...s.children,...s.querySelectorAll('.event,.event-info')].filter(x=>{
                const b=x.getBoundingClientRect();
                return b.bottom>end+3 || b.right>r.right+1 || b.left<r.left-1 ||
                  (!x.matches('.hero,.photo') && (x.scrollHeight>x.clientHeight+4 || x.scrollWidth>x.clientWidth+4));
              }).map(x=>({classe:x.className||x.tagName, text:x.textContent.slice(0,100), height:x.clientHeight, scroll:x.scrollHeight}));
            }""")
            if issues:
                page.locator(".slide").screenshot(path=str(out/f"error-{i:02}.png"),animations="disabled")
                raise RuntimeError(f"Slide {i}: contingut desbordat: {issues}")
            page.locator(".slide").screenshot(path=str(out/f"{i:02}.png"),animations="disabled")
        browser.close()
    (out/"informe.json").write_text(json.dumps({"total_plans":info["total"],"hook":info["hook"],"subtitol":info["subtitol"],"slides":len(slides),"grups":[{"nom":name,"ids":[a["id"] for a in items]} for name,items in groups]},ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Carrusel: {len(slides)} PNG · {info['total']} plans")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--edicio",required=True)
    ap.add_argument("--sortida",default="sortida-carrusel")
    args=ap.parse_args()
    token=os.environ.get("NOTION_TOKEN")
    if not token:
        raise SystemExit("Falta NOTION_TOKEN")
    ids=re.findall(r"[0-9a-f]{32}",args.edicio.replace("-",""))
    ed=nd.carregar_edicio(nd.Notion(token),ids[-1] if ids else args.edicio)
    render(ed,Path(args.sortida))
if __name__=="__main__":
    main()
