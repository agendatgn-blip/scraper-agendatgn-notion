"""
Plantilles HTML de Primera Fila (estil fanzine/riso: crema, blau, rosa, groc).
Cada funció torna l'HTML d'una pàgina A4.
"""
import base64
import os
from html import escape as e

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
MESOS = ["gener", "febrer", "març", "abril", "maig", "juny", "juliol", "agost",
         "setembre", "octubre", "novembre", "desembre"]
DIES = ["DILLUNS", "DIMARTS", "DIMECRES", "DIJOUS", "DIVENDRES", "DISSABTE", "DIUMENGE"]

CSS = """
@page { size: 210mm 262.5mm; margin: 0; }
* { box-sizing: border-box; }
:root { --blau:#1F4FC1; --rosa:#FF3EA5; --groc:#FFD60A; --crema:#F2ECDF; --tinta:#1A2F66; --magenta:#B8126B; }
html, body { margin:0; padding:0; background:var(--crema); }
.pg { width:210mm; height:262.5mm; padding:32px 38px 26px; background:var(--crema); color:var(--blau);
      font-family:'Archivo',sans-serif; display:flex; flex-direction:column; gap:14px; overflow:hidden;
      position:relative; page-break-after:always; break-after:page; }
.pg.full { padding:0; }
.bowl { font-family:'Bowlby One',sans-serif; font-weight:400; }
.mono { font-family:'Space Mono',monospace; font-weight:700; }
.cats { text-align:center; font-weight:800; font-size:12px; letter-spacing:.14em; flex-shrink:0; }
.hdr { display:flex; align-items:center; gap:16px; height:118px; flex-shrink:0; }
.hdr .bar { width:14px; height:118px; background:var(--rosa); flex-shrink:0; }
.hdr .tit { flex-grow:1; display:flex; flex-direction:column; gap:8px; min-width:0; }
.hdr .big { font-family:'Bowlby One',sans-serif; font-size:76px; line-height:.95; text-shadow:4px 4px 0 var(--rosa); white-space:nowrap; }
.chip { align-self:flex-start; background:var(--groc); color:var(--blau); font-size:13px; font-weight:800; padding:4px 10px; }
.stamp { width:118px; height:118px; border-radius:50%; background:var(--rosa); color:var(--crema); display:flex; flex-direction:column;
         align-items:center; justify-content:center; transform:rotate(-9deg); flex-shrink:0; text-align:center; }
.stamp b { font-family:'Bowlby One',sans-serif; font-weight:400; font-size:52px; line-height:.9; }
.stamp small { font-family:'Space Mono',monospace; font-weight:700; font-size:11px; letter-spacing:.12em; }
.foot { margin-top:auto; display:flex; justify-content:space-between; font-family:'Space Mono',monospace; font-size:11px;
        font-weight:700; border-top:3px solid var(--blau); padding-top:8px; flex-shrink:0; }
.row { display:flex; gap:14px; flex-shrink:0; }
.card { position:relative; flex:1 1 0; min-width:0; display:flex; border:2px dashed var(--blau); }
.card.feat { border:3px solid var(--blau); }
.card.v { flex-direction:column; }
.media { background:var(--blau); overflow:hidden; flex-shrink:0; }
.card.feat .media { background:var(--rosa); }
.media img { width:100%; height:100%; object-fit:cover; display:block; filter:none; mix-blend-mode:normal; }
.media.buit { background:repeating-linear-gradient(45deg,#1F4FC1 0 10px,#5A80D9 10px 20px); }
/* Imatge tipus: quan l'activitat no té imatge pròpia */
.media.tipus { position:relative; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:8px;
               background:repeating-linear-gradient(45deg,#1F4FC1 0 10px,#2E5DCC 10px 20px); padding:10px; }
.card.feat .media.tipus { background:repeating-linear-gradient(45deg,#FF3EA5 0 12px,#FF5BB2 12px 24px); }
.media.tipus .tcat { font-family:'Bowlby One',sans-serif; color:var(--groc); text-transform:uppercase; text-align:center;
                     line-height:.95; text-shadow:3px 3px 0 var(--rosa); max-width:100%; overflow-wrap:anywhere; }
.card.feat .media.tipus .tcat { text-shadow:3px 3px 0 var(--blau); }
.media.tipus .tmarca { font-family:'Space Mono',monospace; font-weight:700; font-size:10px; letter-spacing:.14em;
                       color:var(--crema); background:var(--blau); padding:2px 6px; }
.info { flex-grow:1; min-width:0; padding:10px 12px 11px; display:flex; flex-direction:column; gap:6px; }
.card.h .info { padding:16px 18px; gap:8px; }
.chips { display:flex; gap:6px; align-items:center; flex-wrap:wrap; }
.hora { background:var(--groc); font-family:'Bowlby One',sans-serif; padding:1px 8px; line-height:1.25; }
.cat { border:2px solid var(--rosa); color:var(--magenta); font-size:10.5px; font-weight:800; letter-spacing:.08em;
       padding:2px 7px; text-transform:uppercase; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:100%; }
.pin { width:22px; height:22px; border-radius:50%; background:var(--groc); border:2px solid var(--blau); font-weight:800;
       font-size:11px; display:inline-flex; align-items:center; justify-content:center; flex-shrink:0; }
.ttl { font-weight:800; line-height:1.12; text-transform:uppercase; }
.feat .ttl, .hero .ttl { font-family:'Bowlby One',sans-serif; font-weight:400; }
.blurb { font-size:13px; font-weight:500; line-height:1.45; color:var(--tinta); }
.venue { font-size:11.5px; font-weight:700; }
.preu { align-self:flex-start; padding:3px 8px; font-weight:800; text-transform:uppercase; letter-spacing:.06em; font-size:10.5px; }
.preu.free { background:var(--blau); color:var(--crema); }
.preu.paid { border:2px solid var(--blau); padding:1px 8px; }
.stick { position:absolute; top:-14px; right:12px; background:var(--rosa); color:var(--crema); font-family:'Bowlby One',sans-serif;
         font-size:14px; padding:4px 10px; transform:rotate(6deg); }
.sp { flex-grow:1; }
.peu-card { display:flex; align-items:center; gap:8px; flex-wrap:wrap; }
.btn-ent { display:inline-block; background:var(--rosa); color:var(--crema); font-family:'Bowlby One',sans-serif; font-size:12px;
           letter-spacing:.06em; padding:4px 10px 3px; border:2px solid var(--blau); box-shadow:2px 2px 0 var(--blau);
           text-decoration:none; white-space:nowrap; }
.card.feat .btn-ent, .card.h .btn-ent { font-size:14px; padding:5px 12px 4px; }
a { color:inherit; text-decoration:none; }
.sec { font-family:'Bowlby One',sans-serif; font-size:17px; color:var(--crema); background:var(--blau); align-self:flex-start; padding:3px 12px; }
.hatch-b { background:repeating-linear-gradient(45deg,#1F4FC1 0 10px,#5A80D9 10px 20px); }
.hatch-p { background:repeating-linear-gradient(45deg,#FF3EA5 0 12px,#F7A3CF 12px 24px); }
.cta { display:flex; align-items:center; justify-content:space-between; gap:16px; background:var(--groc); border:3px solid var(--blau);
       padding:14px 20px; color:var(--blau); flex-shrink:0; }
.cta .bt { background:var(--rosa); color:#1A1033; font-family:'Bowlby One',sans-serif; font-size:16px; padding:8px 12px; transform:rotate(4deg); white-space:nowrap; }

/* Primera Fila 2.0: agenda de lectura compacta, sense publicitat. */
.pg.v2-day { gap:10px; }
.v2-day .hdr { height:96px; }
.v2-day .hdr .bar { height:96px; width:10px; }
.v2-day .stamp { width:96px;height:96px;transform:none; }
.v2-day .stamp b { font-size:42px!important; }
.v2-day .stamp small { font-size:10px; }
.v2-body { display:flex; flex-direction:column; gap:5px; flex-shrink:0; }
.v2-label { font-family:'Bowlby One',sans-serif;font-size:19px;border-bottom:3px solid var(--rosa);padding:3px 0; }
.v2-feature { display:flex; border:2px solid var(--blau);border-radius:11px;overflow:hidden;min-height:135px;flex-shrink:0; }
.v2-feature .media { width:34%;min-height:135px;align-self:stretch; }
.v2-feature .media img { filter:none;mix-blend-mode:normal;object-fit:cover; }
.v2-feature-info { padding:9px 11px;display:flex;flex-direction:column;gap:6px;min-width:0;flex:1; }
.v2-title { font-weight:800;font-size:19px;line-height:1.13;text-transform:uppercase;overflow-wrap:anywhere; }
.v2-meta { font-size:12px;line-height:1.35;color:var(--tinta); }
.v2-category { font-weight:800;color:var(--magenta);font-size:13px;border-bottom:2px solid var(--rosa);padding:6px 0 2px; }
.v2-event { display:grid;grid-template-columns:112px minmax(0,1fr) 145px;gap:9px;align-items:start;border-bottom:1px solid #90a5d7;padding:6px 0;font-size:14px;line-height:1.2;flex-shrink:0;overflow-wrap:anywhere; }
.v2-event .hora { font-size:12px;display:inline-block; }
.v2-place { font-size:12px;color:var(--tinta);margin-top:4px; }
.v2-price { font-size:12px;color:var(--tinta);font-weight:700; }
.v2-price .btn-ent,.v2-meta .btn-ent { font-family:'Archivo',sans-serif;font-size:10px;white-space:normal;padding:2px 5px;margin-top:3px;box-shadow:none; }
.lloc-link { text-decoration:underline;text-underline-offset:2px; }
.v2-day .foot { font-size:10px; }
.pg:not(.v2-day) { gap:10px; }

/* 2.1: portada editorial variable, basada en la maqueta aprovada. */
.pg.cover-v21 { padding:24px 30px 24px;gap:8px; }
.cover-top { display:flex;align-items:center;gap:15px;flex-shrink:0; }
.cover-top b { font-size:22px;border-bottom:5px solid var(--rosa);font-style:italic; }
.cover-top span { font-size:10px;font-weight:800;letter-spacing:1.4px; }
.cover-mast { font-family:Anton,sans-serif;font-size:117px;line-height:1.02;letter-spacing:-1px;text-shadow:4px 4px var(--rosa);border-left:16px solid var(--rosa);padding-left:12px;white-space:nowrap; }
.cover-sub { font-size:11px;font-weight:800;letter-spacing:2px;text-align:center; }
.cover-date { display:flex;align-items:stretch;background:var(--blau);color:white;min-height:44px; }
.cover-date b { flex:1;font-size:25px;padding:8px 14px; }
.cover-date strong { background:var(--rosa);font-size:35px;padding:2px 22px; }
.cover-tags { display:flex;justify-content:space-between;gap:5px; }
.cover-tags span { border:1.5px solid var(--blau);border-radius:20px;padding:5px 12px;font-size:11px;font-weight:800; }
.cover-stage { display:flex;gap:12px;align-items:stretch;flex:1;min-height:0;position:relative; }
.reverse .cover-stage { flex-direction:row-reverse; }
.cover-main { width:68%;min-height:0;position:relative;display:flex;align-items:center;justify-content:center;isolation:isolate;overflow:hidden; }
.cover-main:before { content:'';position:absolute;z-index:-1;background:var(--accent);width:95%;aspect-ratio:1;border-radius:50%;transform:rotate(-8deg); }
.cover-main img { width:100%;height:100%;object-fit:contain;display:block; }
.collage .cover-main img { mix-blend-mode:multiply; }
.retall .cover-main img { mix-blend-mode:normal; }
.fotografic .cover-main img { object-fit:cover;mix-blend-mode:normal; }
.fotografic .cover-main { border:3px solid var(--blau); }
.illustracio .cover-main:before { border-radius:22%;transform:rotate(-12deg); }
.cover-missing { width:100%;height:100%; }
.cover-side { flex:1;display:flex;flex-direction:column;justify-content:center;gap:10px;min-width:0; }
.cover-stage.solo .cover-main { width:100%; }
.cover-stage.solo .cover-side { display:none; }
.cover-teaser { display:flex;flex-direction:column;min-height:0;flex:1;max-height:160px;border:2px solid var(--blau);transform:rotate(-2deg);background:var(--crema); }
.cover-teaser:nth-child(2) { transform:rotate(2deg); }
.cover-teaser .media { height:47%;min-height:54px; }
.cover-teaser .media img { filter:none;mix-blend-mode:normal; }
.cover-teaser .tcat { font-size:18px!important; }
.cover-teaser-text { padding:4px 7px;display:flex;flex-direction:column;gap:3px;overflow-wrap:anywhere; }
.cover-teaser-text b { font-size:15px;line-height:1.05;font-weight:800;text-transform:uppercase;background:var(--groc);padding:3px 4px;align-self:flex-start; }
.cover-teaser-text span { font-size:11px;line-height:1.12;font-weight:700; }
.cover-bottom { border-top:3px solid var(--blau);font-family:Anton,sans-serif;font-size:39px;text-align:center;white-space:nowrap; }
.cover-slogan { align-self:center;background:var(--groc);font-size:13px;font-weight:800;letter-spacing:2px;padding:7px 22px; }
.v21-hero { min-height:200px; }
.v21-hero .media { width:46%;min-height:200px; }
.v21-hero .v2-title { font-size:23px; }
.v21-blurb { font-size:13px;line-height:1.3;color:var(--tinta); }
.v21-pair { display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;flex-shrink:0; }
.v21-small { min-height:0; }
.v21-small .media { width:42%;min-height:0;aspect-ratio:4/5;align-self:stretch; }
.v21-small .v2-feature-info { padding:7px;gap:4px; }
.v21-small .v2-title { font-size:15px; }
.v21-small .cat { font-size:9px;white-space:normal; }
.v21-small .hora { font-size:12px; }
.v21-small .v2-meta { font-size:11px; }
.v21-small .media.tipus .tcat { font-size:19px!important; }
.v2-day.continuacio .hdr { height:64px; }
.v2-day.continuacio .hdr .bar { height:64px; }
.v2-day.continuacio .hdr .big { font-size:38px!important; }
.v2-day.continuacio .stamp { width:64px;height:64px; }
.v2-day.continuacio .stamp b { font-size:28px!important; }
.v2-day.continuacio .stamp small { font-size:8px; }

/* 2.2: proporcions de les maquetes de referència (794 × 992 CSS px). */
:root { --blau:#1039AE; --rosa:#F50088; --groc:#FFD600; --crema:#FAF4E9; --tinta:#123078; --magenta:#D60072; }
.pg.cover-v21 { padding:12px 30px 24px; gap:0; }
.cover-top { height:34px;gap:22px; padding:0 12px; }
.cover-top b { font-size:20px;letter-spacing:-.7px;border-bottom:5px solid var(--rosa);line-height:1; }
.cover-top span { border-left:2px solid var(--blau);padding-left:22px;font-size:10px;letter-spacing:2px; }
.cover-mast { margin-top:17px;margin-left:6px; height:121px; font-size:112px;line-height:1.04;letter-spacing:0;border-left:19px solid var(--rosa);padding-left:17px;text-shadow:5px 5px 0 var(--rosa);flex-shrink:0; }
.cover-sub { height:25px;font-size:12px;letter-spacing:3.1px;padding-left:28px; }
.cover-date { height:53px;min-height:53px;margin:12px 0 0;flex-shrink:0; }
.cover-date b { font-size:29px;font-weight:800;line-height:1.1;padding:10px 22px; }
.cover-date strong { font-size:43px;line-height:1.08;min-width:126px;text-align:center;clip-path:polygon(15% 0,100% 0,100% 100%,0 100%);padding:3px 14px 3px 25px; }
.cover-tags { height:32px;margin-top:12px;flex-shrink:0;align-items:center; }
.cover-tags span { display:flex;align-items:center;gap:7px;justify-content:center;padding:4px 11px;font-size:12px; }
.cover-tags svg { width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round; }
.cover-stage { flex:1;min-height:0;margin:13px -4px 12px;gap:15px; }
.cover-main { width:68%; }
.cover-main:before { width:84%; top:5%;left:8%; }
.cover-main img { object-fit:contain; }
.cover-side { gap:15px; justify-content:space-evenly; padding:8px 8px 8px 0; }
.cover-teaser { flex:0 0 30%;height:30%;max-height:none;min-height:0;transform:skewX(-7deg);border:0;background:transparent; }
.cover-teaser:nth-child(2) { transform:skewX(-7deg); }
.cover-teaser .media { height:61%;min-height:0;background:var(--blau);overflow:hidden; }
.cover-teaser:first-child .media { background:var(--rosa); }
.cover-teaser .media img { filter:grayscale(1) contrast(1.25) brightness(1.05);mix-blend-mode:screen;transform:skewX(7deg) scale(1.13); }
.cover-teaser-text { position:relative;border:2px solid var(--blau);border-top:0;flex:1;padding:10px 11px 5px;gap:2px; }
.cover-teaser-text b { margin-top:-24px;position:relative;font-size:21px;font-weight:800;font-style:italic;line-height:.98;padding:4px 9px;max-width:100%; }
.cover-teaser-text span { font-size:12px;line-height:1.12;font-style:italic;font-weight:800; }
.cover-bottom { flex-shrink:0;height:65px;font-size:46px;line-height:1.25;padding-top:6px; }
.cover-slogan { flex-shrink:0;font-size:15px;letter-spacing:3px;clip-path:polygon(3% 0,100% 0,97% 100%,0 100%);padding:8px 28px; }
.pg.v2-day { padding:12px 24px 19px; gap:10px; }
.v2-day .cover-top { margin:0 12px; }
.v2-day .hdr { height:145px;gap:16px; }
.v2-day .hdr .bar { width:19px;height:137px; }
.v2-day .hdr .big { font-family:Anton,sans-serif;font-size:92px!important;line-height:1.08;text-shadow:5px 5px var(--rosa); }
.v2-day .chip { font-size:23px;font-style:italic;padding:3px 17px;clip-path:polygon(2% 0,100% 0,97% 100%,0 100%); }
.v2-day .stamp { width:151px;height:151px;transform:rotate(-9deg); }
.v2-day .stamp b { font-size:74px!important; }
.v2-day .stamp small { font-size:16px; }
.v2-body { gap:15px; }
.v21-hero { height:286px;min-height:286px;max-height:286px;padding:8px;border:2.5px solid var(--blau);gap:10px; }
.v21-hero .media { width:49%;height:100%;min-height:0;border-radius:4px;clip-path:polygon(0 0,100% 0,88% 100%,0 100%); }
.v21-hero .v2-feature-info { padding:0 5px 3px 0;gap:6px;justify-content:flex-start; }
.v21-hero .v2-title { font-size:24px;line-height:1.02; }
.v21-hero .hora { font-size:20px; }
.v21-hero .cat { font-size:12px; }
.v21-blurb { font-size:14px;line-height:1.2; }
.v21-pair { gap:12px; }
.v21-small { height:184px;min-height:184px;max-height:184px;padding:7px;gap:9px;border:2px solid var(--blau); }
.v21-small .media { width:42%;height:auto;aspect-ratio:4/5;align-self:center;border-radius:4px; }
.v21-small .v2-feature-info { padding:0;gap:5px; }
.v21-small .v2-title { font-size:16px;line-height:1.05; }
.v21-small .hora { font-size:14px; }
.v21-small .cat { font-size:10px; }
.v21-small .v2-meta { font-size:12px;line-height:1.15; }
.v2-feature .v2-meta { margin-top:auto; }
.v2-feature .v2-meta b { display:inline-block;background:var(--rosa);color:white;padding:2px 6px;font-weight:800; }
.v2-feature .hora { border-radius:3px; }
.v2-feature .cat { border-radius:2px; }
.v2-feature .media img { filter:none;mix-blend-mode:normal; }
.v2-category { font-size:14px;padding:2px 0;border-bottom:2px solid var(--rosa); }
.v2-event { padding:4px 0; }
.v2-day .v2-body:has(.v2-event) { gap:6px; }
.v2-day .foot { font-size:10px;margin-top:auto; }
.v2-day.continuacio .hdr { height:64px; }
.v2-day.continuacio .hdr .bar { height:64px; }
.v2-day.continuacio .hdr .big { font-size:42px!important; }
.v2-day.continuacio .chip { font-size:13px; }
.v2-day.continuacio .stamp { width:64px;height:64px; }
.v2-day.continuacio .stamp b { font-size:28px!important; }
.v2-day.continuacio .stamp small { font-size:8px; }

/* 2.2.1: tres destacats de portada més petits, equilibrats i sense solapaments. */
.cover-side { gap:12px; padding:14px 13px 14px 6px; justify-content:center; }
.cover-teaser { flex:0 0 29%; height:29%; width:94%; align-self:center; min-height:0; transform:skewX(-5deg); }
.cover-teaser:nth-child(2) { transform:skewX(-5deg); }
.cover-teaser .media { height:49%; min-height:0; flex-shrink:0; }
.cover-teaser .media img { transform:skewX(5deg) scale(1.09); }
.cover-teaser-text { min-height:0; padding:6px 8px 5px; gap:4px; }
.cover-teaser-text b { margin-top:-14px; font-size:14px; line-height:1.04; padding:3px 5px; overflow-wrap:anywhere; }
.cover-teaser-text span { font-size:10px; line-height:1.13; }

/* 2.3: avançament editorial, sense modificar les pàgines aprovades. */
.proxim-grid { display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px; }
.proxim-card { display:flex;flex-direction:column;border:2px solid var(--blau);height:345px;min-width:0;padding:8px;gap:7px; }
.proxim-card .media { width:100%;height:174px;flex-shrink:0; }
.proxim-card .media img { object-fit:cover;filter:none;mix-blend-mode:normal; }
.proxim-info { display:flex;flex-direction:column;gap:6px;flex:1;min-height:0;overflow-wrap:anywhere; }
.proxim-date { background:var(--groc);font-size:15px;font-weight:800;padding:4px 8px;align-self:flex-start; }
.proxim-title { font-family:Archivo,sans-serif;font-size:20px;line-height:1.08;font-weight:800; }
.proxim-meta { font-size:13px;line-height:1.2; }
.proxim-links { margin-top:auto; }
"""

FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Bowlby+One&family=Anton&'
         'family=Archivo:wght@500;700;800&family=Space+Mono:wght@700&display=swap" rel="stylesheet">')


def asset_uri(nom):
    with open(os.path.join(ASSETS, nom), "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


def nom_dia(d):
    return f"{DIES[d.weekday()]} {d.day}"


def dates_txt(ini, fi):
    if not ini:
        return ""
    if fi and fi.month != ini.month:
        return f"DEL {ini.day} DE {MESOS[ini.month - 1].upper()} AL {fi.day} DE {MESOS[fi.month - 1].upper()}"
    return f"DEL {ini.day} AL {(fi or ini).day} DE {MESOS[ini.month - 1].upper()}"


def peu(ctx):
    return (f'<div class="foot"><span>PRIMERA FILA // @AGENDATGN</span>'
            f'<span>SETMANA {e(ctx["dates"])} · {{{{PAG}}}}</span></div>')


def capcalera(gran, chip, s1, s2, mida=76):
    return (f'<div class="hdr"><div class="bar"></div><div class="tit">'
            f'<span class="big" style="font-size:{mida}px">{e(gran)}</span><span class="chip">{e(chip)}</span></div>'
            f'<div class="stamp"><b style="font-size:{44 if len(s1) > 2 else 52}px">{e(s1)}</b><small>{e(s2)}</small></div></div>')


def boto_entrades(url):
    """Botó clicable del PDF que porta directe a comprar entrades / inscriure's."""
    return f'<a class="btn-ent" href="{e(url, quote=True)}">ENTRADES →</a>' if url else ""


def media(img, h=None, w=None, cat=""):
    estil = (f"height:{h}px;" if h else "") + (f"width:{w}px;" if w else "")
    if img:
        return f'<div class="media" style="{estil}"><img src="{img}"></div>'
    # Imatge tipus: trama riso + categoria (o "Agenda") + marca
    rotul = (cat or "Agenda").strip()
    costat = min(h or 300, w or 420)
    mida = max(18, min(54, int(costat / max(4, len(rotul)) * 1.7)))
    return (f'<div class="media tipus" style="{estil}"><span class="tcat" style="font-size:{mida}px">{e(rotul)}</span>'
            f'<span class="tmarca">@AGENDATGN</span></div>')


# ---------------------------------------------------------------- 1 · portada
def icona_portada(n):
    formes = [
        '<path d="M3 7l17-4 2 6c-4 1-3 5 1 4l1 5-17 4-2-6c4-1 3-5-1-4z"/>',
        '<path d="M9 18V5l12-3v13M9 8l12-3"/><ellipse cx="5" cy="18" rx="4" ry="3"/><ellipse cx="17" cy="15" rx="4" ry="3"/>',
        '<circle cx="12" cy="6" r="3"/><circle cx="4" cy="10" r="2"/><circle cx="20" cy="10" r="2"/><path d="M7 22v-6a5 5 0 0110 0v6M1 22v-5a3 3 0 014-3M23 22v-5a3 3 0 00-4-3"/>',
        '<rect x="2" y="3" width="20" height="18" rx="1"/><circle cx="8" cy="9" r="2"/><path d="M3 19l7-7 4 4 4-5 4 5"/>',
        '<path d="M20 9c0 6-8 13-8 13S4 15 4 9a8 8 0 1116 0z"/><circle cx="12" cy="9" r="3"/>'
    ]
    return '<svg viewBox="0 0 24 24" aria-hidden="true">' + formes[n] + '</svg>'


def portada(ctx, ed):
    img = ed.get("portada_uri")
    estil = ed.get("estil_portada", "Automàtic")
    if estil == "Automàtic":
        estil = "Collage"
    color = {"Rosa": "#F50088", "Blau": "#1F4FC1", "Groc": "#FFD60A"}.get(ed.get("color_portada"))
    if not color:
        color = ["#F50088", "#FFD60A", "#1F4FC1"][sum(ord(ch) for ch in str(ed.get("numero", ""))) % 3]
    dreta = ed.get("composicio_portada") == "Protagonista dreta"
    cls = {"Collage": "collage", "Fotogràfic": "fotografic", "Il·lustració": "illustracio"}.get(estil, "collage")
    foto = f'<img src="{img}" alt="Imatge de portada">' if img else '<div class="hatch-p cover-missing"></div>'
    cards = []
    for a in ed.get("destacats_portada", []):
        titol = a.get("titol_curt") or a["nom"]
        subtitol = a.get("subtitol") or " · ".join(v for v in [a.get("cat"), a.get("lloc")] if v)
        visual = media(a.get("img"), cat=a.get("cat") or categoria(a))
        cards.append(f"""<a class="cover-teaser" href="#dia-{a['dia'].isoformat() if a.get('dia') else 'agenda'}">{visual}
<div class="cover-teaser-text"><b>{e(titol)}</b><span>{e(subtitol)}</span></div></a>""")
    retall = " retall" if ed.get("tractament_portada") == "Retall sense fons" else ""
    return f"""<section class="pg cover-v21 {cls}{' reverse' if dreta else ''}{retall}" style="--accent:{color}">
<div class="cover-top"><b>AgendaTGN</b><span>ESPECTACLES / EXPOS / MÚSICA / TEATRE / CINEMA / PLANS</span></div>
<div class="cover-mast">PRIMERA FILA</div>
<div class="cover-sub">EL NEWSLETTER DE L’AGENDA NO OFICIAL DE TARRAGONA</div>
<div class="cover-date"><b>{e(ctx["dates"])}</b><strong>{e(str(ed["numero"]))}</strong></div>
<div class="cover-tags">{''.join(f'<span>{icona_portada(i)}{nom}</span>' for i, nom in enumerate(["CULTURA","MÚSICA","FAMÍLIA","EXPOSICIONS","PLANS"]))}</div>
<div class="cover-stage{' solo' if not cards else ''}"><div class="cover-main">{foto}</div><div class="cover-side">{''.join(cards)}</div></div>
<div class="cover-bottom">DIJOUS · DIVENDRES · CAP DE SETMANA</div>
<div class="cover-slogan">ESTIMA LA CULTURA · ESTIMA TARRAGONA</div></section>"""


# ---------------------------------------------------------------- 2 · canal
def canal(ctx):
    return f"""<section class="pg" style="gap:16px">
<div style="position:relative;height:128px;background:var(--blau);overflow:hidden;flex-shrink:0">
<img src="{asset_uri('rosassa.jpg')}" style="width:100%;height:128px;object-fit:cover;display:block;filter:grayscale(1) contrast(1.2);mix-blend-mode:screen">
<div style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) rotate(-1.5deg);background:var(--groc);border:3px solid var(--blau);padding:8px 20px;white-space:nowrap">
<span class="bowl" style="font-size:26px">L'AGENDA NO OFICIAL DE TARRAGONA</span></div></div>
<div style="display:flex;flex-direction:column;gap:8px">
<span class="bowl" style="font-size:30px;line-height:1.1;text-shadow:3px 3px 0 var(--rosa)">CADA DIJOUS, ENDINSA'T EN LA TARRAGONA REAL:</span>
<span style="font-weight:800;font-size:18px;line-height:1.35;color:var(--tinta)">la que ningú t'explica, la que no surt ni als diaris ni a les apps.</span></div>
<div style="display:flex;gap:34px;align-items:center;height:390px;flex-shrink:0;padding:0 6px">
<div style="width:360px;height:350px;border:4px solid var(--blau);box-shadow:12px 12px 0 var(--rosa);transform:rotate(-2deg);flex-shrink:0;overflow:hidden">
<img src="{asset_uri('nena.jpg')}" style="width:100%;height:100%;object-fit:cover;display:block"></div>
<div style="flex-grow:1;display:flex;flex-direction:column;gap:18px">
<span class="bowl" style="align-self:flex-start;background:var(--blau);color:var(--crema);font-size:34px;padding:8px 16px;transform:rotate(2deg)">SENSE APPS</span>
<span class="bowl" style="align-self:flex-start;background:var(--blau);color:var(--crema);font-size:34px;padding:8px 16px;transform:rotate(-2deg)">NI REGISTRES</span>
{f'<span style="font-weight:800;font-size:16px;line-height:1.45;color:var(--tinta)">{ctx["subs_txt"]} persones ja reben Primera Fila cada dijous, directament al mòbil.</span>' if ctx.get("subs_txt") else ""}
</div></div>
<div class="cats" style="border-top:3px solid var(--blau);border-bottom:3px solid var(--blau);padding:7px 0">ESPECTACLES / EXPOS / VERMUTS / CONCERTS / TARDEIGS / TEATRE / CINEMA</div>
<a class="cta" href="{ctx['whatsapp']}"><span class="bowl" style="font-size:25px;line-height:1.1">SUBSCRIU-TE GRATUÏTAMENT AL NOSTRE CANAL DE WHATSAPP</span><span class="bt">CLICA AQUÍ →</span></a>
{peu(ctx)}</section>"""


# ---------------------------------------------------------------- 3 · article
def article(ctx, a):
    img = a.get("imatge_uri")
    paras = "".join(f"<p style='margin:0 0 10px'>{e(x.strip())}</p>" for x in a["text"].split("\n") if x.strip())
    return f"""<section class="pg">
{capcalera("ARTICLE", "La crònica de la setmana", "3′", "LECTURA")}
<span class="bowl" style="font-size:40px;line-height:1.05">{e(a["titol"].upper())}</span>
<span style="font-weight:800;font-size:18px;line-height:1.45;color:var(--tinta);border-bottom:3px solid var(--blau);padding-bottom:14px">{e(a["entradeta"])}</span>
<div style="display:flex;gap:22px;height:290px;flex-shrink:0">
<div style="width:400px;height:290px;border:3px solid var(--blau);flex-shrink:0;overflow:hidden" class="media{'' if img else ' buit'}">{f'<img src="{img}">' if img else ''}</div>
<div style="flex-grow:1;display:flex;flex-direction:column;justify-content:center;gap:12px">
{f'<span class="bowl" style="font-size:24px;line-height:1.15;color:var(--magenta)">«{e(a["cita"])}»</span>' if a["cita"] else ""}
<span class="mono" style="font-size:12px">— {e(a["signatura"].upper())}</span>
{f'<span style="font-size:11px;font-weight:700">{e(a["peu"])}</span>' if a["peu"] else ""}</div></div>
<div style="column-count:2;column-gap:28px;font-size:14.5px;font-weight:500;line-height:1.6;color:var(--tinta);overflow:hidden;flex-grow:1">{paras}</div>
{peu(ctx)}</section>"""


# ---------------------------------------------------------------- dies (motor adaptable)
PLANS_D = {1: [1], 2: [1, 1], 3: [1, 2], 4: [1, 3], 5: [1, 2, 2], 6: [1, 3, 2], 7: [1, 3, 3]}
PLANS_N = {1: [1], 2: [1, 1], 3: [1, 1, 1], 4: [2, 2], 5: [3, 2], 6: [3, 3], 7: [3, 2, 2]}
ALT_D = {1: [856], 2: [421, 421], 3: [440, 402], 4: [380, 462], 5: [260, 284, 284], 6: [260, 284, 284], 7: [240, 294, 294]}
ALT_N = {1: [856], 2: [421, 421], 3: [276, 276, 276], 4: [421, 421], 5: [421, 421], 6: [421, 421], 7: [276, 276, 276]}


def _targeta(a, h, n_fila, destacada, num):
    horiz = n_fila == 1 and h <= 500
    hero = n_fila == 1 and h > 500
    ts = 38 if hero else (30 if h >= 380 else 22) if horiz else (18 if n_fila == 2 else 14)
    hora = a["hora_curta"]
    pin = f'<span class="pin">{num}</span>' if num else ""
    preu = ""
    if a["preu"]:
        preu = f'<span class="preu {"free" if a["preu"] == "Gratuït" else "paid"}">{e(a["preu"])}</span>'
    if a.get("reserva"):
        preu += boto_entrades(a["reserva"])
    if preu:
        preu = f'<div class="peu-card">{preu}</div>'
    blurb = (f'<span class="blurb">{e(a["descripcio"][:220])}</span>'
             if a["descripcio"] and (hero or (horiz and h >= 240)) else "")
    lloc = a["lloc"] + (f' ({a["municipi"]})' if a["municipi"] and "tarragona" not in a["municipi"].lower() else "")
    hora_html = f'<span class="hora" style="font-size:{20 if (hero or horiz) else 16}px">{e(hora)}</span>' if hora else ""
    cat_html = f'<span class="cat">{e(a["cat"])}</span>' if a["cat"] else ""
    info = (f'<div class="info"><div class="chips">{pin}{hora_html}{cat_html}</div>'
            f'<span class="ttl" style="font-size:{ts}px">{e(a["nom"])}</span>{blurb}<div class="sp"></div>'
            f'<span class="venue">{e(lloc)}</span>{preu}</div>')
    stick = '<span class="stick">GRATIS!</span>' if destacada and a["preu"] == "Gratuït" else ""
    cls = "card " + ("feat " if destacada else "") + ("h" if horiz else "v") + (" hero" if hero else "")
    if horiz:
        return f'<div class="{cls}">{media(a["img"], w=420 if h >= 380 else 340, cat=a.get("cat") or a.get("categoria"))}{info}{stick}</div>'
    info_h = 230 if hero else (150 if n_fila == 2 else 158)
    return f'<div class="{cls}">{media(a["img"], h=h - info_h, cat=a.get("cat") or a.get("categoria"))}{info}{stick}</div>'


def categoria(a):
    return (a.get("categoria") or a.get("cat") or "Altres").strip()


def ubicacio(a):
    from urllib.parse import urlencode
    lloc = a.get("lloc") or "Lloc per confirmar"
    if a.get("municipi") and "tarragona" not in a["municipi"].lower():
        lloc += " (" + a["municipi"] + ")"
    if a.get("lloc") and "confirmar" not in lloc.lower():
        url = a.get("google_maps") or ("https://www.google.com/maps/search/?" +
              urlencode({"api": 1, "query": lloc + " Tarragona"}))
        return f'<a class="lloc-link" href="{e(url, quote=True)}">{e(lloc)}</a>'
    return e(lloc)


def fitxa_destacada(a, nums, principal=False):
    hora = a.get("hora_curta") or a.get("hora") or "Hora per confirmar"
    preu = a.get("preu") or "Preu per confirmar"
    img = media(a.get("img"), cat=a.get("cat") or categoria(a))
    num = nums.get(a["id"])
    pin = f'<span class="pin">{num}</span>' if num else ""
    desc = a.get("subtitol") or a.get("descripcio") or ""
    if len(desc) > 280:
        desc = desc[:277].rsplit(" ", 1)[0] + "…"
    blurb = f'<div class="v21-blurb">{e(desc)}</div>' if principal and desc else ""
    titol = a.get("titol_curt") or a["nom"]
    return f"""<div class="v2-feature {'v21-hero' if principal else 'v21-small'}" data-act="{e(a["id"])}">{img}
<div class="v2-feature-info"><div class="chips">{pin}<span class="hora">{e(hora)}</span><span class="cat">{e(a.get("cat") or categoria(a))}</span></div>
<div class="v2-title">{e(titol)}</div>{blurb}
<div class="v2-meta">{ubicacio(a)} · <b>{e(preu)}</b> {boto_entrades(a.get("reserva"))}</div></div></div>"""


def fila_dia(a, nums):
    num = nums.get(a["id"])
    pin = f'<span class="pin">{num}</span> ' if num else ""
    hora = a.get("hora_curta") or a.get("hora") or "Per confirmar"
    preu = a.get("preu") or "Preu per confirmar"
    return f"""<div class="v2-event" data-act="{e(a["id"])}">
<div><span class="hora">{e(hora)}</span></div>
<div><b>{e(a["nom"])}</b><div class="v2-place">{pin}{ubicacio(a)}</div></div>
<div class="v2-price">{e(preu)} {boto_entrades(a.get("reserva"))}</div></div>"""


def pagina_dia(ctx, dia, acts, continuacio, nums):
    # Un únic bloc per dia. El navegador pagina els elements mesurant l'alçada real.
    destacades = [a for a in acts if a.get("foto_destacada")]
    resta = [a for a in acts if not a.get("foto_destacada")]
    files = []
    if destacades:
        files.append(fitxa_destacada(destacades[0], nums, principal=True))
        for i in range(1, len(destacades), 2):
            cards = "".join(fitxa_destacada(a, nums) for a in destacades[i:i+2])
            files.append(f'<div class="v21-pair">{cards}</div>')
    if resta:
        files.append('<div class="v2-label">LA RESTA DEL DIA</div>')
    anterior = None
    for a in resta:
        cat = categoria(a)
        if cat != anterior:
            files.append(f'<div class="v2-category">{e(cat.upper())}</div>')
            anterior = cat
        files.append(fila_dia(a, nums))
    chip = f"{ctx['n_dia'][dia]} activitats d’oci i cultura"
    return f"""<section class="pg v2-day" data-day="{dia.isoformat()}" id="dia-{dia.isoformat()}">
<div class="cover-top"><b>AgendaTGN</b><span>ESPECTACLES / EXPOS / MÚSICA / TEATRE / CINEMA / PLANS</span></div>
{capcalera(DIES[dia.weekday()], chip, str(dia.day), MESOS[dia.month - 1].upper(), mida=59)}
<div class="v2-body">{''.join(files)}</div>
{peu(ctx)}</section>"""


# ---------------------------------------------------------------- festes
def pagina_festes(ctx, barris):
    blocs = ""
    for b in barris:
        cols = ""
        for dia, items in b["dies"]:
            files = "".join(
                f'<div style="display:flex;gap:6px;align-items:flex-start"><span class="hora" style="font-size:12px;padding:1px 5px;white-space:nowrap">{e(h)}</span>'
                f'<span style="font-size:12.5px;font-weight:700;line-height:1.3">{e(t)}</span></div>' for h, t in items[:7])
            cols += f'<div style="display:flex;flex-direction:column;gap:8px"><span class="bowl" style="font-size:16px;color:var(--magenta)">{e(dia)}</span>{files}</div>'
        img = b.get("img")
        cartell = (f'<div class="media" style="width:116px"><img src="{img}" style="mix-blend-mode:normal;filter:none"></div>' if img
                   else '<div class="hatch-b" style="width:116px;flex-shrink:0"></div>')
        blocs += f"""<div style="display:flex;flex-direction:column;border:3px solid var(--blau);height:410px;flex-shrink:0">
<div style="display:flex;justify-content:space-between;align-items:center;background:var(--blau);color:var(--crema);padding:8px 16px">
<span class="bowl" style="font-size:22px">{e(b["nom"].upper())}</span><span class="mono" style="font-size:12px">{e(b["dates"])}</span></div>
<div style="display:flex;gap:16px;padding:14px 16px;flex-grow:1;min-height:0">{cartell}
<div style="flex-grow:1;display:grid;grid-template-columns:repeat({max(1, min(3, len(b["dies"])))},minmax(0,1fr));gap:14px;overflow:hidden">{cols}</div></div></div>"""
    return f"""<section class="pg">{capcalera("FESTES", "Programes resumits dels barris en festa", str(len(barris)), "BARRIS")}
{blocs}{peu(ctx)}</section>"""


# ---------------------------------------------------------------- exposicions
def pagina_expos(ctx, grups):
    cos = ""
    for nom, items in grups:
        if not items:
            continue
        cos += f'<span class="sec">{e(nom)}</span>'
        for x in items:
            thumb = (f'<div class="media" style="width:76px;height:76px"><img src="{x["img"]}"></div>' if x["img"]
                     else '<div class="hatch-b" style="width:76px;height:76px;flex-shrink:0"></div>')
            cos += f"""<div style="display:flex;gap:14px;align-items:center;height:88px;border-bottom:2px dashed var(--blau);flex-shrink:0">{thumb}
<div style="flex-grow:1;min-width:0;display:flex;flex-direction:column;gap:4px"><span class="bowl" style="font-size:18px;line-height:1.1">{e(x["nom"])}</span>
<span style="font-size:12.5px;font-weight:700;color:var(--tinta)">{e(x["lloc"])}</span></div>
<div style="display:flex;flex-direction:column;align-items:flex-end;gap:5px;flex-shrink:0">
<span style="font-size:12px;font-weight:800">{e(x["quan"])}</span>
{f'<span style="font-size:10.5px;font-weight:800;text-transform:uppercase;letter-spacing:.06em">{e(x["preu"])}</span>' if x["preu"] else ""}
{boto_entrades(x.get("reserva"))}</div></div>"""
    return f"""<section class="pg">{capcalera("EXPOS", "Índex d'exposicions a Tarragona", "ART", "I MÉS")}
<div style="display:flex;flex-direction:column;gap:6px">{cos}</div>{peu(ctx)}</section>"""



def pagina_proximament(ctx, acts, numero, total):
    cards = []
    for a in acts:
        dia = a["dia"]
        quan = f"{dia.day} {MESOS[dia.month - 1].upper()} {dia.year}"
        if a.get("fi") and a["fi"] > dia:
            fi = a["fi"]
            quan += f" – {fi.day} {MESOS[fi.month - 1].upper()} {fi.year}"
        foto = media(a.get("img"), cat=a.get("cat") or categoria(a))
        tit = a.get("titol_curt") or a["nom"]
        cards.append(f"""<div class="proxim-card" data-futur="{e(a['id'])}">{foto}
<div class="proxim-info"><span class="proxim-date">{e(quan)}</span>
<div class="proxim-title">{e(tit)}</div>
<div class="proxim-meta">{e(a.get("hora") or "")} · {e(a.get("lloc") or "Lloc per confirmar")}</div>
<div class="proxim-meta">{e(a.get("preu") or "Preu per confirmar")}</div>
<div class="proxim-links">{boto_entrades(a.get("reserva"))}</div></div></div>""")
    return f"""<section class="pg proxim-pg">{capcalera("PRÒXIMAMENT", "Reserva't la data", "TGN", f"{numero}/{total}", mida=57)}
<div class="proxim-grid">{''.join(cards)}</div>{peu(ctx)}</section>"""


# ---------------------------------------------------------------- museus
def pagina_museus(ctx, grups):
    cos = ""
    for nom, items in grups:
        cel = "".join(f'<div style="display:flex;flex-direction:column;gap:2px;min-height:44px"><span style="font-weight:800;font-size:14px;text-transform:uppercase">{e(x["nom"])}</span>'
                      f'<span style="font-size:12.5px;font-weight:700;color:var(--tinta)">{e(" · ".join(v for v in [x["adreca"], x["horari"]] if v))}</span></div>' for x in items)
        cos += (f'<span class="sec">{e(nom)}</span><div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:28px;'
                f'row-gap:10px;border-top:3px solid var(--blau);padding-top:12px">{cel}</div>')
    return f"""<section class="pg">{capcalera("MUSEUS", "Museus i espais culturals de Tarragona", "TGN", "CULTURA")}
<div style="display:flex;flex-direction:column;gap:10px">{cos}</div>{peu(ctx)}</section>"""


# ---------------------------------------------------------------- negoci
def pagina_negoci(ctx, b):
    foto = (f'<img class="fit" src="{b["foto_uri"]}" style="width:100%;height:100%;object-fit:cover;display:block">' if b.get("foto_uri")
            else '<div class="hatch-p" style="width:100%;height:100%"></div>')
    demanar = "".join(f'<span style="border:2px dashed var(--blau);font-weight:800;font-size:13px;padding:4px 10px">{e(x.strip())}</span>'
                      for x in b["demanar"].split(",") if x.strip())
    etiqueta = "PATROCINAT" if (b["tipus"] or "").lower().startswith("patro") else ""
    onquan = "".join(f"<span>{e(v)}</span>" for v in [b["adreca"], b["horari"], b["instagram"], b["preu"]] if v)
    return f"""<section class="pg">{capcalera("NEGOCI", "Negoci local recomanat · " + (b["sector"] or "gastronomia o comerç").lower(), "TOP", "LOCAL")}
<div style="position:relative;height:290px;flex-shrink:0;border:3px solid var(--blau);overflow:hidden">{foto}
{f'<span style="position:absolute;top:14px;left:14px;background:var(--groc);font-weight:800;font-size:12px;letter-spacing:.1em;padding:4px 10px">{e(b["sector"].upper())}</span>' if b["sector"] else ""}
{f'<span class="mono" style="position:absolute;bottom:14px;right:14px;background:var(--crema);border:2px solid var(--blau);font-size:11px;padding:3px 8px">{etiqueta}</span>' if etiqueta else ""}</div>
<span class="bowl" style="font-size:44px;line-height:1">{e(b["nom"].upper())}</span>
{f'''<div style="display:flex;gap:18px;background:#fff;border:2px dashed var(--blau);padding:16px 18px;flex-shrink:0">
<span class="bowl" style="font-size:64px;line-height:.8;color:var(--rosa);flex-shrink:0">“</span>
<div style="display:flex;flex-direction:column;gap:8px"><span class="bowl" style="font-size:17px;color:var(--magenta)">LA SEVA HISTÒRIA</span>
<span style="font-size:15px;font-weight:500;line-height:1.6;color:var(--tinta)">{e(b["historia"])}{f" «{e(b['cita'])}»" if b["cita"] else ""}</span>
{f'<span class="mono" style="font-size:12px">— {e(b["qui"])}</span>' if b["qui"] else ""}</div></div>''' if b["historia"] else ""}
<div style="display:flex;gap:26px">
<div style="flex-grow:1;display:flex;flex-direction:column;gap:10px">
{f'<span class="bowl" style="font-size:17px;color:var(--magenta)">PER QUÈ HI ANEM</span><span style="font-size:15px;font-weight:500;line-height:1.6;color:var(--tinta)">{e(b["perque"])}</span>' if b["perque"] else ""}
{f'<span class="bowl" style="font-size:17px;color:var(--magenta)">QUÈ DEMANAR</span><div style="display:flex;gap:8px;flex-wrap:wrap">{demanar}</div>' if demanar else ""}</div>
{f'<div style="width:230px;flex-shrink:0;background:var(--blau);color:var(--crema);padding:16px;display:flex;flex-direction:column;gap:10px;font-size:13px;font-weight:700"><span class="bowl" style="font-size:16px">ON I QUAN</span>{onquan}</div>' if onquan else ""}
</div>{peu(ctx)}</section>"""


# ---------------------------------------------------------------- ofertes
def pagina_ofertes(ctx, ofertes, pag, total):
    cards = ""
    for i, o in enumerate(ofertes):
        img = o.get("img")
        foto = (f'<div style="width:190px;flex-shrink:0;overflow:hidden"><img class="fit" src="{img}" style="width:100%;height:100%;object-fit:cover;display:block"></div>'
                if img else f'<div class="{"hatch-b" if i % 2 == 0 else "hatch-p"}" style="width:190px;flex-shrink:0"></div>')
        cards += f"""<div style="display:flex;height:158px;border:2px dashed var(--blau);flex-shrink:0">{foto}
<div style="flex-grow:1;min-width:0;padding:12px 16px;display:flex;flex-direction:column;gap:5px">
{f'<span class="cat" style="align-self:flex-start">{e(o["tipus"])}</span>' if o["tipus"] else ""}
<span class="bowl" style="font-size:21px;line-height:1.1">{e(o["nom"].upper())}</span>
{f'<span style="font-weight:800;font-size:14.5px;color:var(--tinta)">{e(o["linia"])}</span>' if o["linia"] else ""}
{f'<span style="font-size:12px;font-weight:500;color:var(--tinta)">{e(o["condicions"][:140])}</span>' if o["condicions"] else ""}</div>
<a href="{e(o["enllac"])}" style="width:150px;flex-shrink:0;background:var(--groc);border-left:2px dashed var(--blau);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;padding:10px;text-align:center">
<span class="bowl" style="font-size:20px;line-height:1">{ "CLICA AQUÍ" if o["enllac"] else "NO DISPONIBLE" }</span><span style="font-weight:800;font-size:11.5px;line-height:1.25">per gaudir de l'oferta →</span></a></div>"""
    return f"""<section class="pg">{capcalera("AVANTATGES TGN", "Ofertes de comerç local · PUBLICITAT", f"{pag}/{total}", "PÀGINA", mida=40)}
<div style="display:flex;flex-direction:column;gap:12px">{cards}</div>{peu(ctx)}</section>"""


# ---------------------------------------------------------------- comunitat
def pagina_comunitat(ctx):
    stats = ""
    if ctx.get("seg_txt"):
        stats += f'<div style="background:var(--blau);color:var(--crema);padding:22px;display:flex;flex-direction:column;gap:6px"><span class="bowl" style="font-size:64px;line-height:1">{ctx["seg_txt"]}</span><span style="font-weight:800;font-size:15px">seguidors a Instagram · @agendatgn</span></div>'
    if ctx.get("subs_txt"):
        stats += f'<div style="background:var(--rosa);color:#1A1033;padding:22px;display:flex;flex-direction:column;gap:6px"><span class="bowl" style="font-size:64px;line-height:1">{ctx["subs_txt"]}</span><span style="font-weight:800;font-size:15px">subscriptors directes a Primera Fila</span></div>'
    return f"""<section class="pg">{capcalera("GRÀCIES", "La comunitat que fa possible AgendaTGN", "TGN", "GRÀCIES")}
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px">{stats}</div>
<div style="font-size:17px;font-weight:700;line-height:1.5;color:var(--tinta)">Aquest projecte creix gràcies a vosaltres. Gràcies per seguir-nos, llegir-nos i confiar cada setmana en la nostra agenda cultural.</div>
<a class="cta" href="{ctx['whatsapp']}"><span class="bowl" style="font-size:19px">COMPARTEIX PRIMERA FILA AMB QUI ESTIMIS</span><span style="font-weight:800;font-size:13px">CANAL DE WHATSAPP →</span></a>
{peu(ctx)}</section>"""


# ---------------------------------------------------------------- mapa
def pagina_mapa(ctx, img, fora, te_zoom, total_llocs):
    pins = "".join(f'<div style="display:flex;align-items:center;gap:8px;font-size:12.5px;font-weight:700;color:var(--tinta)">'
                   f'<span class="pin" style="width:30px;height:30px;font-size:13px">{x["num"]}</span><span>{e(x["nom"])}</span></div>' for x in fora)
    return f"""<section class="pg">{capcalera("MAPA", "Els llocs d'aquesta setmana", str(total_llocs), "LLOCS")}
<div style="width:706px;height:460px;border:3px solid var(--blau);overflow:hidden;flex-shrink:0"><img src="{img}" style="width:100%;height:100%;object-fit:cover;display:block"></div>
<div style="display:flex;gap:16px"><div style="flex:1 1 0;display:flex;flex-direction:column;gap:10px">
<span class="bowl" style="font-size:17px;color:var(--magenta)">COM LLEGIR EL MAPA</span>
<div style="display:flex;align-items:center;gap:10px;font-size:13.5px;font-weight:700;color:var(--tinta)"><span class="pin" style="width:30px;height:30px">7</span><span>El número és el mateix que a la targeta de cada activitat i a la llista de llocs.</span></div>
{'<div style="display:flex;align-items:center;gap:10px;font-size:13.5px;font-weight:700;color:var(--tinta)"><span class="bowl" style="width:30px;text-align:center;font-size:20px">→</span><span>La zona amb més llocs la tens ampliada a la pàgina següent.</span></div>' if te_zoom else ""}</div>
{f'<div style="width:250px;flex-shrink:0;border:2px dashed var(--blau);padding:12px 14px;display:flex;flex-direction:column;gap:8px"><span class="bowl" style="font-size:15px">FORA DEL MAPA</span>{pins}</div>' if fora else ""}</div>
{peu(ctx)}</section>"""


def pagina_zoom(ctx, img):
    return f"""<section class="pg"><div style="display:flex;align-items:center;gap:16px;height:64px;flex-shrink:0">
<div style="width:12px;height:64px;background:var(--rosa)"></div><span class="bowl" style="font-size:50px;line-height:1;text-shadow:3px 3px 0 var(--rosa)">ZOOM</span>
<span class="chip" style="align-self:center">La zona amb més plans</span><div class="sp"></div><span class="mono" style="font-size:12px">MAPA 2/2</span></div>
<div style="width:706px;height:790px;border:3px solid var(--blau);overflow:hidden;flex-shrink:0"><img src="{img}" style="width:100%;height:100%;object-fit:cover;display:block"></div>
{peu(ctx)}</section>"""


def pagina_llocs(ctx, llocs):
    cel = "".join(f"""<div style="display:flex;gap:12px;align-items:flex-start;min-height:62px">
<span class="bowl" style="width:40px;height:40px;border-radius:50%;background:var(--blau);color:var(--crema);font-size:17px;display:flex;align-items:center;justify-content:center;flex-shrink:0">{x["num"]}</span>
<div style="display:flex;flex-direction:column;gap:3px;min-width:0"><span style="font-weight:800;font-size:14px;text-transform:uppercase">{e(x["nom"])}</span>
{f'<a href="{e(x["google_maps"])}" style="font-size:12.5px;font-weight:700;color:var(--tinta);text-decoration:underline">{e(x["adreca"] or "Veure a Google Maps")}</a>' if x.get("google_maps") else f'<span style="font-size:12.5px;font-weight:700">{e(x["adreca"] or "")}</span>'}
{f'<span style="font-size:12px;font-weight:700;color:var(--magenta)">{e(x["instagram"])}</span>' if x.get("instagram") else ""}</div></div>""" for x in llocs)
    return f"""<section class="pg">{capcalera("LLOCS", "Clica l'adreça i vas directe a Google Maps", str(len(llocs)), "LLOCS")}
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:28px;row-gap:12px;border-top:3px solid var(--blau);padding-top:18px">{cel}</div>
{peu(ctx)}</section>"""


# ---------------------------------------------------------------- contraportada
def contraportada(ctx, o):
    img = o.get("arxiu_uri")
    fons = (f'<img src="{img}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">' if img
            else '<div class="hatch-b" style="position:absolute;inset:0"></div>')
    return f"""<section class="pg full">{fons}
<a href="{e(o["enllac"] or ctx["whatsapp"])}" style="position:absolute;inset:0"></a>
<span class="mono" style="position:absolute;top:18px;left:18px;background:var(--crema);border:2px solid var(--blau);font-size:11px;letter-spacing:.12em;padding:3px 8px">PUBLICITAT</span>
<div class="mono" style="position:absolute;left:0;right:0;bottom:0;height:30px;background:var(--blau);color:var(--crema);display:flex;align-items:center;justify-content:space-between;padding:0 18px;font-size:11px">
<span>PRIMERA FILA // @AGENDATGN</span><span>SETMANA {e(ctx["dates"])} · {{{{PAG}}}}</span></div></section>"""


# Ajusta cada foto al seu espai abans de fer el PDF. La foto SEMPRE omple l'espai (cover);
# el que canvia és quina part es veu:
#  - si la imatge té text (un cartell amb títol), es busca la franja amb més "lletra"
#    (moltes vores fines i alternades) i es centra aquesta franja a l'espai;
#  - si és una foto sense text clar, es centra la imatge.
AJUST = """<script>
(function () {
  function puntuacio(img, vertical) {
    // energia de "text" per files (vertical) o columnes (horitzontal)
    var N = 160, w, h;
    if (img.naturalWidth >= img.naturalHeight) { w = N; h = Math.max(8, Math.round(N * img.naturalHeight / img.naturalWidth)); }
    else { h = N; w = Math.max(8, Math.round(N * img.naturalWidth / img.naturalHeight)); }
    var c = document.createElement('canvas'); c.width = w; c.height = h;
    var x = c.getContext('2d'); x.drawImage(img, 0, 0, w, h);
    var d; try { d = x.getImageData(0, 0, w, h).data; } catch (e) { return null; }
    var g = new Float32Array(w * h);
    for (var i = 0; i < w * h; i++) g[i] = 0.3 * d[i * 4] + 0.59 * d[i * 4 + 1] + 0.11 * d[i * 4 + 2];
    var n = vertical ? h : w, m = vertical ? w : h, s = new Float32Array(n);
    for (var a = 0; a < n; a++) {
      var canvis = 0, prev = 0;
      for (var b = 1; b < m; b++) {
        var p = vertical ? a * w + b : b * w + a, q = vertical ? a * w + b - 1 : (b - 1) * w + a;
        var dif = g[p] - g[q], sg = dif > 40 ? 1 : (dif < -40 ? -1 : 0);
        if (sg && sg !== prev) { canvis++; prev = sg; }
      }
      s[a] = canvis * canvis;  // al quadrat: destaca les franges amb text (molts canvis seguits)
    }
    return s;
  }
  function ajusta(img) {
    img.style.objectFit = 'cover';
    var r = img.parentElement.getBoundingClientRect();
    if (!img.naturalWidth || !r.width || !r.height) return;
    var ri = img.naturalWidth / img.naturalHeight, rc = r.width / r.height;
    var vertical = ri < rc;               // sobra imatge per dalt i per baix
    var frac = vertical ? ri / rc : rc / ri;  // part visible (0-1) de l'eix retallat
    if (frac > 0.97) { img.style.objectPosition = '50% 50%'; return; }
    var s = puntuacio(img, vertical);
    var pos = 0.5;
    if (s) {
      var n = s.length, fin = Math.max(1, Math.round(n * frac)), tot = 0, i;
      for (i = 0; i < n; i++) tot += s[i];
      var mitja = tot / n, acum = 0, millor = -1, ini = 0;
      for (i = 0; i < fin; i++) acum += s[i];
      for (var k = 0; k + fin <= n; k++) {
        if (k) acum += s[k + fin - 1] - s[k - 1];
        if (acum > millor) { millor = acum; ini = k; }
      }
      var centre = Math.round((n - fin) / 2), acC = 0;
      for (i = centre; i < centre + fin; i++) acC += s[i];
      // Només es mou si hi ha text clar (moltes vores) i la franja millor guanya bé al centre
      if (mitja > 16 && millor > acC * 1.25 && n > fin) pos = ini / (n - fin);
    }
    var pc = Math.round(pos * 100) + '%';
    img.style.objectPosition = vertical ? ('50% ' + pc) : (pc + ' 50%');
  }
  function tot() {
    document.querySelectorAll('.media img, img.fit').forEach(function (img) {
      if (img.complete) ajusta(img); else img.addEventListener('load', function () { ajusta(img); });
    });
    document.body.setAttribute('data-ajustat', '1');
  }
  if (document.readyState === 'complete') tot(); else window.addEventListener('load', tot);
})();
</script>"""


def document(pagines):
    cos = ""
    for i, p in enumerate(pagines, 1):
        cos += p.replace("{{PAG}}", str(i))
    return f'<!doctype html><html lang="ca"><head><meta charset="utf-8">{FONTS}<style>{CSS}</style></head><body>{cos}{AJUST}</body></html>'
