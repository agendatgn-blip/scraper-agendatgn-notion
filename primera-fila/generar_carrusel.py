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
*{box-sizing:border-box}body{margin:0;background:#faf4e9;color:#092b78;font-family:Archivo,Arial,sans-serif}
.slide{width:1080px;height:1350px;position:relative;overflow:hidden;background:#faf4e9}
.brand{position:absolute;top:36px;left:55px;right:55px;display:flex;align-items:center;justify-content:space-between;font-size:34px;font-weight:900;z-index:5}
.brand b{border-bottom:10px solid #ed007b;padding-bottom:12px}.brand small{font-size:20px;letter-spacing:1px;background:#ffd600;padding:10px 15px;transform:rotate(-5deg)}
h1,h2,p{margin:0}h1,h2{font-family:Anton,'Arial Narrow',sans-serif;font-weight:400;text-transform:uppercase;font-style:italic;line-height:1.16;overflow-wrap:normal}
.pink{color:#df0074}.headline{position:absolute;top:145px;left:52px;right:60px;font-size:124px;z-index:3}
.headline span{display:block}.subtitle{position:absolute;left:57px;top:565px;width:720px;border-left:8px solid #ed007b;padding:0 20px;font:bold italic 43px/1.12 Georgia,serif;z-index:3}
.hero{position:absolute;left:0;right:0;top:535px;bottom:0;background:#1039ae;overflow:hidden;clip-path:polygon(0 26%,5% 25%,9% 27%,15% 23%,20% 25%,29% 21%,34% 23%,42% 16%,50% 18%,56% 13%,63% 14%,72% 8%,78% 9%,88% 4%,94% 5%,100% 0,100% 100%,0 100%)}
.hero img,.photo img{width:100%;height:100%;object-fit:cover;display:block}
.placeholder{height:100%;display:grid;place-items:center;background:repeating-linear-gradient(135deg,#1039ae 0 25px,#183b9b 25px 50px);color:white;font-size:30px;text-align:center;padding:20px}
.date{position:absolute;z-index:4;bottom:77px;left:65px;right:65px;transform:rotate(-4deg);background:#ffd600;box-shadow:0 15px #ed007b;padding:15px 20px;text-align:center;font:italic 51px/1.2 Anton,sans-serif;text-transform:uppercase}
.footer{position:absolute;z-index:4;bottom:0;left:0;right:0;background:#1039ae;color:white;padding:20px 50px;display:flex;justify-content:space-between;font-size:22px;font-weight:800}
.cta .headline{font-size:133px}.cta .subtitle{top:565px;width:780px}.cta .hero{top:535px}.keyword{position:absolute;z-index:4;left:55px;right:55px;bottom:168px;background:#ffd600;box-shadow:0 13px #ed007b;transform:rotate(-4deg);text-align:center;padding:12px;font:italic 105px/1.2 Anton,sans-serif}
.cta-note{position:absolute;bottom:70px;left:0;right:0;background:#faf4e9;padding:18px 35px;font-size:27px;font-weight:800;text-align:center;z-index:4}
.events h2{position:absolute;top:136px;left:55px;right:55px;font-size:100px}
.events .subtitle{top:350px;font-size:34px;width:970px}
.grid{position:absolute;left:0;right:0;top:427px;bottom:73px;display:flex;flex-direction:column;gap:8px}
.event{position:relative;flex:1;min-height:0;display:flex;align-items:stretch;overflow:hidden;background:#faf4e9}
.photo{width:57%;flex-shrink:0;position:relative;overflow:hidden;clip-path:polygon(0 1%,17% 0,34% 2%,52% 0,70% 1%,100% 0,92% 100%,76% 98%,55% 100%,35% 98%,0 100%)}
.event-info{position:relative;align-self:center;flex:1;min-width:0;margin:8px 26px 15px -22px;padding:12px 18px 14px 22px;background:#faf4e9;border-right:9px solid #ed007b;border-bottom:9px solid #ed007b;display:flex;flex-direction:column;gap:6px;overflow-wrap:anywhere;z-index:2}
.when{background:#ffd600;font-size:25px;font-weight:900;align-self:flex-start;padding:4px 8px}.event-title{font-size:37px;font-weight:900;font-style:italic;line-height:1.07}.meta{font-size:26px;font-weight:700;line-height:1.12}.cat{font-size:20px;color:#df0074;font-weight:900;text-transform:uppercase}
.grid[data-count="4"] .event-title{font-size:30px}.grid[data-count="4"] .meta{font-size:22px}.grid[data-count="4"] .when{font-size:21px}
.grid[data-count="4"] .event-info{gap:3px;padding:7px 12px}.grid[data-count="4"] .cat{font-size:16px}
.end .headline{font-size:116px}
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
        if items:
            items.sort(key=lambda a:(not bool(a.get("imatges")), a.get("ordre_destacat") is None, a.get("ordre_destacat") or 0, a["dia"],nd.minuts(a.get("hora"))))
            chosen=items[:4]
            yield name,sorted(chosen,key=lambda a:(a["dia"],nd.minuts(a.get("hora"))))

def brand():
    return '<div class="brand"><b>AgendaTGN</b><small>LA GUIA CULTURAL DE TARRAGONA</small></div>'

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
    slides=[f"""<section class="slide">{brand()}<h1 class="headline">{headline}</h1>
<p class="subtitle">{e(info['subtitol'])}</p><div class="hero">{photo(img,'Agenda cultural de Tarragona')}</div>
<div class="date">{date}</div>{footer(1,n)}</section>""",
    f"""<section class="slide cta">{brand()}<h1 class="headline">NO ET QUEDIS<span class="pink">A CASA!</span></h1>
<p class="subtitle">Els millors plans culturals de Tarragona, cada setmana.</p><div class="hero">{photo(img,'Agenda cultural de Tarragona')}</div>
<div class="keyword">ESCRIU AGENDA</div><div class="cta-note">Comenta AGENDA i t’enviem el PDF complet. Gratis!</div>{footer(2,n)}</section>"""]
    for i,(name,items) in enumerate(groups,3):
        slides.append(f"""<section class="slide events">{brand()}<h2>{e(name)}</h2><p class="subtitle">Els nostres recomanats · {date}</p><div class="grid" data-count="{len(items)}">{''.join(card(a) for a in items)}</div>{footer(i,n)}</section>""")
    slides.append(f"""<section class="slide cta end">{brand()}<h1 class="headline">VOLS L’AGENDA<span class="pink">COMPLETA?</span></h1>
<p class="subtitle">Més activitats, horaris i enllaços. Gratis cada setmana.</p><div class="hero">{photo(img,'Agenda cultural de Tarragona')}</div>
<div class="keyword">ESCRIU AGENDA</div><div class="cta-note">Subscriu-te a Primera Fila · @AGENDATGN</div>{footer(n,n)}</section>""")
    out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(args=["--disable-dev-shm-usage"])
        page=browser.new_page(viewport={"width":1080,"height":1350},device_scale_factor=1)
        for i,slide in enumerate(slides,1):
            page.set_content('<!doctype html><html lang="ca"><head><meta charset="utf-8">'+FONTS+'<style>'+CSS+'</style></head><body>'+slide+'</body></html>',wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            page.evaluate("""() => {
              for(const el of document.querySelectorAll('h1,h2')){
                const max=el.tagName==='H1'?405:205;
                while((el.scrollWidth>el.clientWidth+3 || el.scrollHeight>max) && parseFloat(getComputedStyle(el).fontSize)>52)
                  el.style.fontSize=(parseFloat(getComputedStyle(el).fontSize)-2)+'px';
              }
              for(const info of document.querySelectorAll('.event-info')){
                const t=info.querySelector('.event-title'), row=info.closest('.event');
                while(info.offsetHeight>row.clientHeight-20 && parseFloat(getComputedStyle(t).fontSize)>20)
                  t.style.fontSize=(parseFloat(getComputedStyle(t).fontSize)-1)+'px';
              }
            }""")
            issues=page.evaluate("""() => {
              const result=[];
              for(const el of document.querySelectorAll('h1,h2')){
                const max=el.tagName==='H1'?405:205;
                if(el.scrollHeight>max+5 || el.scrollWidth>el.clientWidth+5)result.push(el.textContent);
              }
              for(const el of document.querySelectorAll('.event-info')){
                if(el.offsetHeight>el.closest('.event').clientHeight-10 || el.scrollWidth>el.clientWidth+4)result.push(el.textContent);
              }
              return result;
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
