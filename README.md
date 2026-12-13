# ATVentura EcoRides – site de prezentare

Site static (HTML + CSS + JS, fără build) pentru ATVentura EcoRides, ture cu ATV-ul în Munții Apuseni.

## Structură
- `index.html`, `trasee.html`, `preturi.html`, `galerie.html`, `contact.html` – paginile principale
- `proiect-cofinantat.html` – informații despre proiectul cofinanțat UE (Cod SMIS 303554)
- `termeni-si-conditii.html`, `politica-cookies.html` – pagini legale
- `404.html` – pagina de eroare
- `style.css`, `site.js` – stiluri și interacțiuni
- `assets/` – imagini, fonturi, sigle

## Rulare locală
Deschide `index.html` în browser sau pornește un server static:

    npx serve .

## Publicare
Găzduit pe Vercel, fără build (Framework Preset: Other, Build Command gol, Output Directory: `.`).
Setările de headere sunt în `vercel.json`; `.vercelignore` exclude fișierele care nu trebuie servite.

## Domeniu
Titlurile, descrierile, Open Graph, JSON-LD, sitemap.xml și robots.txt sunt generate de `tools/build-seo.py` (editează titlurile acolo). Când se schimbă domeniul:

    python tools/build-seo.py https://domeniul-nou.ro

## De completat
- Prețurile: în `preturi.html`, marcate cu `<!-- PREȚ -->`.
- Datele proiectului UE (valoare, perioadă, obiectiv): în `proiect-cofinantat.html`, comentariul `<!-- PROIECT -->`.
