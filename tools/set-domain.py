"""Setează domeniul public al site-ului în toate locurile care au nevoie de URL absolut.

Folosire (din rădăcina proiectului):
    python tools/set-domain.py https://atventura.ro

Actualizează: <link rel="canonical">, og:url, og:image, JSON-LD (url/image),
robots.txt și sitemap.xml. Se poate rula de oricâte ori.
"""
import datetime
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = {  # pagină -> prioritate în sitemap
    'index.html': '1.0',
    'trasee.html': '0.9',
    'preturi.html': '0.8',
    'galerie.html': '0.7',
    'contact.html': '0.8',
    'proiect-cofinantat.html': '0.4',
    'termeni-si-conditii.html': '0.2',
    'politica-cookies.html': '0.2',
}


def page_url(site, name):
    return site + '/' if name == 'index.html' else f'{site}/{name}'


def main():
    if len(sys.argv) != 2 or not sys.argv[1].startswith('https://'):
        sys.exit('Folosire: python tools/set-domain.py https://domeniu.ro')
    site = sys.argv[1].rstrip('/')

    for name in PAGES:
        path = ROOT / name
        html = path.read_text(encoding='utf-8')
        url = page_url(site, name)

        html = re.sub(r'\n  <link rel="canonical" href="[^"]*">', '', html)
        html = re.sub(r'\n  <meta property="og:url" content="[^"]*">', '', html)
        html = html.replace('  <meta property="og:type"',
                            f'  <link rel="canonical" href="{url}">\n  <meta property="og:url" content="{url}">\n  <meta property="og:type"', 1)
        html = re.sub(r'<meta property="og:image" content="[^"]*">',
                      f'<meta property="og:image" content="{site}/assets/og-image.jpg">', html)
        if '<meta name="twitter:card"' not in html:
            html = html.replace('  <link rel="icon"', '  <meta name="twitter:card" content="summary_large_image">\n  <link rel="icon"', 1)

        def fix_ld(match):
            data = json.loads(match.group(1))
            data['url'] = site + '/'
            data['image'] = f'{site}/assets/og-image.jpg'
            return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'
        html = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_ld, html, flags=re.S)

        path.write_text(html, encoding='utf-8', newline='\n')

    today = datetime.date.today().isoformat()
    urls = '\n'.join(
        f'  <url><loc>{page_url(site, n)}</loc><lastmod>{today}</lastmod><priority>{p}</priority></url>'
        for n, p in PAGES.items())
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '\n</urlset>\n',
        encoding='utf-8', newline='\n')
    (ROOT / 'robots.txt').write_text(
        f'User-agent: *\nAllow: /\n\nSitemap: {site}/sitemap.xml\n', encoding='utf-8', newline='\n')
    print('Domeniu setat:', site)


if __name__ == '__main__':
    main()
