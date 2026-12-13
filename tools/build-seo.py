"""Generează metadatele SEO ale site-ului din datele de mai jos.

Folosire (din rădăcina proiectului):
    python tools/build-seo.py https://atventura-ecorides.vercel.app

Rulează-l din nou când se schimbă domeniul sau când editezi titlurile de aici.
Actualizează în fiecare pagină: <title>, meta description, canonical, Open Graph,
Twitter card și JSON-LD (firmă, site, breadcrumbs, trasee). Scrie și sitemap.xml
(cu imagini) și robots.txt.
"""
import datetime
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BRAND = 'ATVentura EcoRides'

# pagină -> (titlu, descriere, nume în breadcrumbs, prioritate sitemap)
PAGES = {
    'index.html': (
        'Ture și închirieri ATV în Munții Apuseni, Alba · ATVentura',
        'Închirieri ATV și ture ghidate în Munții Apuseni, din Avram Iancu, Alba: drumuri de pădure, Muntele Găina și Vârful Bihor (1849 m). Rezervări pe WhatsApp.',
        'Acasă', '1.0'),
    'trasee.html': (
        'Trasee ATV în Apuseni: Vârful Bihor și Muntele Găina · ATVentura',
        'Trasee ghidate cu ATV-ul din Avram Iancu: Vârful Bihor (1849 m), Muntele Găina, drumuri de pădure pentru prima tură și ture pe zăpadă.',
        'Trasee', '0.9'),
    'preturi.html': (
        'Prețuri închiriere ATV în Apuseni · ATVentura EcoRides',
        'Tarife pentru ture cu ATV-ul în Apuseni: o oră, 2–3 ore, jumătate de zi sau o zi întreagă, plus grupuri. Cere tariful exact pe WhatsApp.',
        'Prețuri', '0.8'),
    'galerie.html': (
        'Galerie foto: ture cu ATV-ul în Apuseni · ATVentura EcoRides',
        'Fotografii din turele cu ATV-ul ATVentura: Vârful Bihor, Muntele Găina, păduri și ture pe zăpadă în Munții Apuseni.',
        'Galerie', '0.7'),
    'contact.html': (
        'Contact și rezervări ture ATV, Avram Iancu · ATVentura EcoRides',
        'Rezervă o tură cu ATV-ul în Apuseni: WhatsApp 0744 242 567, telefon 0741 233 121. Baza de ture: sat Incești, nr. 1, comuna Avram Iancu, județul Alba.',
        'Contact', '0.8'),
    'proiect-cofinantat.html': (
        'Proiect cofinanțat de Uniunea Europeană · ATVentura EcoRides',
        'ATVENTURA ECORIDES S.R.L. este beneficiar al proiectului „START SOCIAL RURAL”, cofinanțat din Fondul Social European prin PIDS. Cod SMIS 303554.',
        'Proiect cofinanțat UE', '0.3'),
    'termeni-si-conditii.html': (
        'Termeni și condiții · ATVentura EcoRides',
        'Termenii de utilizare a site-ului ATVentura EcoRides și condițiile generale pentru rezervarea turelor cu ATV-ul în Munții Apuseni.',
        'Termeni și condiții', '0.2'),
    'politica-cookies.html': (
        'Politica de cookies · ATVentura EcoRides',
        'Site-ul ATVentura EcoRides nu folosește cookie-uri: fără statistici de trafic, publicitate sau urmărire. Vezi ce se întâmplă la linkurile WhatsApp și Google Maps.',
        'Politica de cookies', '0.2'),
}

# Trasee (pagina trasee.html), doar fapte deja afișate pe site.
TRIPS = [
    ('bihor', 'Tură cu ATV-ul pe Vârful Bihor',
     'Tură ghidată cu ATV-ul până pe Vârful Bihor (1849 m), cel mai înalt punct al Munților Apuseni.', 'Vârful Bihor'),
    ('gaina', 'Tură cu ATV-ul pe Muntele Găina',
     'Tură ghidată cu ATV-ul pe pășunile și drumurile de creastă ale Muntelui Găina, deasupra comunei Avram Iancu.', 'Muntele Găina'),
    ('padure', 'Tură cu ATV-ul pe drumuri de pădure',
     'Tură ghidată mai blândă, prin pădurile din jurul bazei din Incești, potrivită pentru prima tură.', 'Avram Iancu, Munții Apuseni'),
    ('iarna', 'Tură cu ATV-ul pe zăpadă',
     'Ture ghidate iarna, pe zăpadă, pe traseul ales de ghid după condițiile din ziua turei.', 'Munții Apuseni'),
]

SKIP_IMAGES = ('assets/finantare/', 'logo', 'favicon', 'apple-touch-icon')


def page_url(site, name):
    return site + '/' if name == 'index.html' else f'{site}/{name}'


def business(site):
    return {
        '@type': 'SportsActivityLocation',
        '@id': f'{site}/#firma',
        'name': BRAND,
        'legalName': 'ATVENTURA ECORIDES S.R.L.',
        'taxID': '52482182',
        'description': 'Închirieri ATV și ture ghidate cu ATV-ul în Munții Apuseni, din comuna Avram Iancu, județul Alba.',
        'url': site + '/',
        'logo': f'{site}/assets/logo.webp',
        'image': [f'{site}/assets/og-image.jpg', f'{site}/assets/photos/baza-atventura.webp'],
        'telephone': '+40741233121',
        'contactPoint': [
            {'@type': 'ContactPoint', 'contactType': 'reservations', 'telephone': '+40744242567',
             'url': 'https://wa.me/40744242567', 'availableLanguage': 'ro'},
            {'@type': 'ContactPoint', 'contactType': 'customer service', 'telephone': '+40741233121',
             'availableLanguage': 'ro'},
        ],
        'address': {'@type': 'PostalAddress', 'streetAddress': 'Sat Incești, nr. 1', 'addressLocality': 'Avram Iancu',
                    'addressRegion': 'Alba', 'postalCode': '517087', 'addressCountry': 'RO'},
        'hasMap': 'https://www.google.com/maps/search/?api=1&query=Ince%C8%99ti%2C%20Avram%20Iancu%2C%20Alba',
        'areaServed': [{'@type': 'Place', 'name': n} for n in
                       ('Munții Apuseni', 'Comuna Avram Iancu, județul Alba', 'Țara Moților')],
        'openingHoursSpecification': {
            '@type': 'OpeningHoursSpecification',
            'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
            'opens': '09:00', 'closes': '17:00'},
        'knowsAbout': ['ture cu ATV-ul', 'închirieri ATV', 'Vârful Bihor', 'Muntele Găina', 'Munții Apuseni'],
    }


def graph_for(site, name):
    url = page_url(site, name)
    title, desc, crumb, _ = PAGES[name]
    nodes = []
    webpage = {'@type': 'WebPage', '@id': url + '#pagina', 'url': url, 'name': title, 'description': desc,
               'inLanguage': 'ro-RO', 'isPartOf': {'@id': f'{site}/#site'}, 'about': {'@id': f'{site}/#firma'}}
    if name == 'index.html':
        nodes.append({'@type': 'WebSite', '@id': f'{site}/#site', 'url': site + '/', 'name': BRAND,
                      'inLanguage': 'ro-RO', 'publisher': {'@id': f'{site}/#firma'}})
        nodes.append(business(site))
    else:
        webpage['breadcrumb'] = {'@id': url + '#breadcrumbs'}
        nodes.append({'@type': 'BreadcrumbList', '@id': url + '#breadcrumbs', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Acasă', 'item': site + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': crumb, 'item': url}]})
    if name == 'contact.html':
        webpage['@type'] = 'ContactPage'
        nodes.append(business(site))
    if name == 'trasee.html':
        nodes.append({'@type': 'ItemList', '@id': url + '#trasee', 'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'item': {
                '@type': 'TouristTrip', '@id': f'{url}#{anchor}', 'url': f'{url}#{anchor}', 'name': trip,
                'description': text, 'touristType': 'Ture ghidate cu ATV-ul',
                'itinerary': {'@type': 'Place', 'name': place},
                'provider': {'@id': f'{site}/#firma'}}}
            for i, (anchor, trip, text, place) in enumerate(TRIPS, 1)]})
    nodes.insert(0, webpage)
    return {'@context': 'https://schema.org', '@graph': nodes}


def set_meta(html, attr, key, value, after):
    tag = f'<meta {attr}="{key}" content="{value}">'
    pattern = re.compile(rf'<meta {attr}="{re.escape(key)}" content="[^"]*">')
    if pattern.search(html):
        return pattern.sub(lambda _: tag, html, count=1)
    return html.replace(after, f'{tag}\n  {after}', 1)


def esc(text):
    return text.replace('&', '&amp;').replace('"', '&quot;')


def main():
    if len(sys.argv) != 2 or not sys.argv[1].startswith('https://'):
        sys.exit('Folosire: python tools/build-seo.py https://domeniu.ro')
    site = sys.argv[1].rstrip('/')
    images = {}

    for name, (title, desc, _, _) in PAGES.items():
        path = ROOT / name
        html = path.read_text(encoding='utf-8')
        url = page_url(site, name)

        html = re.sub(r'<title>.*?</title>', lambda _: f'<title>{title}</title>', html, count=1)
        html = re.sub(r'<meta name="description" content="[^"]*">',
                      lambda _: f'<meta name="description" content="{esc(desc)}">', html, count=1)
        html = re.sub(r'\n  <link rel="canonical" href="[^"]*">', '', html)
        html = html.replace('  <meta name="theme-color"', f'  <link rel="canonical" href="{url}">\n  <meta name="theme-color"', 1)
        anchor = '<link rel="icon"'
        html = set_meta(html, 'property', 'og:url', url, anchor)
        html = set_meta(html, 'property', 'og:title', esc(title), anchor)
        html = set_meta(html, 'property', 'og:description', esc(desc), anchor)
        html = set_meta(html, 'property', 'og:image', f'{site}/assets/og-image.jpg', anchor)
        html = set_meta(html, 'property', 'og:image:width', '1200', anchor)
        html = set_meta(html, 'property', 'og:image:height', '630', anchor)
        html = set_meta(html, 'property', 'og:image:alt', 'ATV-uri ATVentura EcoRides pe traseu în Munții Apuseni', anchor)
        html = set_meta(html, 'name', 'twitter:card', 'summary_large_image', anchor)

        html = re.sub(r'\n  <script type="application/ld\+json">.*?</script>', '', html, flags=re.S)
        ld = json.dumps(graph_for(site, name), ensure_ascii=False, separators=(',', ':'))
        html = html.replace('</head>', f'  <script type="application/ld+json">{ld}</script>\n</head>', 1)
        path.write_text(html, encoding='utf-8', newline='\n')

        body = html[html.index('<main'):html.index('</main>')]
        found = []
        for src, alt in re.findall(r'<img[^>]*?\ssrc="([^"]+)"[^>]*?\salt="([^"]*)"', body):
            if not any(s in src for s in SKIP_IMAGES) and src not in [f for f, _ in found]:
                found.append((src, alt))
        images[name] = found

    today = datetime.date.today().isoformat()
    entries = []
    for name, (_, _, _, priority) in PAGES.items():
        imgs = ''.join(f'\n    <image:image><image:loc>{site}/{src}</image:loc></image:image>' for src, _ in images[name])
        entries.append(f'  <url>\n    <loc>{page_url(site, name)}</loc>\n    <lastmod>{today}</lastmod>\n'
                       f'    <priority>{priority}</priority>{imgs}\n  </url>')
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + '\n'.join(entries) + '\n</urlset>\n',
        encoding='utf-8', newline='\n')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {site}/sitemap.xml\n',
                                     encoding='utf-8', newline='\n')
    print('SEO generat pentru', site)


if __name__ == '__main__':
    main()
