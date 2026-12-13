# Primera Fila · generador automàtic del PDF

## Com es fa servir (des de Notion)
1. Crea l'edició a 📰 PRIMERA FILA · EDICIONS i omple: Setmana, Número edició, Portada,
   Article, Negoci recomanat, Ofertes vinculades, Subscriptors i Seguidors IG.
2. Vincula-hi les activitats (columna "Edició Primera Fila" de cada activitat).
3. Posa l'Estat a **Maquetant**.
4. En uns 15 minuts: el PDF t'arriba per Telegram, es puja a Drive, s'omple "Link descàrrega"
   i l'edició passa sola a **Revisió**. Per refer-lo, torna-la a posar a Maquetant.

## Què hi surt (en aquest ordre; les seccions sense dades no surten)
Portada · Canal de WhatsApp · Article · Dies (dijous→diumenge, màx. 7 per pàgina, destacada en gran) ·
Festes als barris (camp "Festa / barri") · Exposicions (categoria Exposició) · Museus i espais
(Llocs amb "Surt a l'índex de museus") · Negoci recomanat · Ofertes (5 per pàgina, màx. 10) ·
Comunitat · Mapa + zoom + llista de llocs de la setmana · Contraportada (oferta amb Format = Contraportada).

## Proves a l'ordinador
pip install -r requirements.txt && python -m playwright install chromium
set NOTION_TOKEN=...   (Windows)   ·   export NOTION_TOKEN=...   (Mac/Linux)
python generar_pdf.py --edicio "URL de l'edició" --local


## Primera Fila 2.0 — prova segura
Format 210 × 262,5 mm (4:5). Totes les activitats marcades com a Destacada a Notion, sense límit diari, amb fotografia original quan estigui disponible i en ordre horari. Si falta la fotografia, es manté la fitxa destacada i cal revisar la imatge a Notion. La resta s'agrupa per Categoria, hora ascendent. Publicitat agrupada al final. No es canvien els camps de Notion. Preus absents: per confirmar.

```bash
python generar_pdf.py --edicio 4235d017-2af5-80ef-9d55-c52095142577 --local
```
A GitHub Actions, obre el workflow Primera Fila · generar PDF, selecciona la branca `primera-fila-v2` i executa manualment amb l'edició buida (86 per defecte). El PDF és un artefacte de prova: no s'envia per Telegram, no es puja a Drive ni s'actualitza Notion. No fusionar a main fins a revisar el PDF, pàgines, enllaços i activitats.


## Primera Fila 2.1 — direcció artística i portada
A l'edició de Notion, tria una activitat vinculada a cadascun dels tres camps Destacat portada 1, 2 i 3. No es fan seleccions automàtiques si estan buits. Estil portada: Automàtic (collage), Collage, Fotogràfic o Il·lustració. Color protagonista: Automàtic (segons número d'edició), Rosa, Blau o Groc. Composició: protagonista esquerra per defecte o protagonista dreta. Tractament imatge: Original o Retall sense fons (requereix pujar una imatge ja transparent, no elimina el fons automàticament).
A Activitats, marca Destacada i assigna Ordre destacat dia (1 = principal; els números següents ordenen la resta, sense límit). Si no hi ha ordre, es fa servir l'hora. Títol curt PDF i Subtítol PDF són opcionals. Hero horitzontal amb descripció, parelles de targetes amb fotografia 4:5 i text lateral, llista compacta per categoria i hora, continuacions amb capçalera reduïda. Totes les ofertes al final. No activar a main fins a validar la prova.
