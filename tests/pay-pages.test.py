"""Validate generated calculator discovery, localization and form privacy."""
import html.parser
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
HOST='https://shiftmoon.app'
loc=['en','nl','de','fr','es','it','pt-PT','pt-BR','pl','uk','ru','tr','ar','he','sv','da','nb','fi','ja','ko']
fallback='/tools/shift-pay-calculator/'
paths=dict(zip(loc,[f'/{l.lower()}/tools/shift-pay-calculator/' for l in loc]))
paths.update(en=fallback,nl='/nl/tools/ploegentoeslag-berekenen/',uk='/uk/tools/rozrakhunok-zarplaty-za-zminu/')
wanted={k:HOST+v for k,v in paths.items()}
wanted['x-default']=HOST+fallback

class Page(html.parser.HTMLParser):
    def __init__(self,p):
        super().__init__()
        self.tags=[]
        self.feed(p.read_text(encoding='utf-8'))
    def handle_starttag(self,tag,attrs):
        self.tags.append((tag,dict(attrs)))

urls=[n.text for n in ET.parse(ROOT/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(urls)==len(set(urls))
for locale,path in paths.items():
    doc=Page(ROOT/path.strip('/')/'index.html')
    hs=[a for tag,a in doc.tags if tag=='html']
    assert len(hs)==1 and hs[0]['lang']==locale
    assert (hs[0].get('dir')=='rtl')==(locale in ('ar','he'))
    links=[a for tag,a in doc.tags if tag=='link']
    assert [a['href'] for a in links if a.get('rel')=='canonical']==[HOST+path]
    actual={a['hreflang']:a['href'] for a in links if a.get('rel')=='alternate'}
    assert actual==wanted and HOST+path in urls
    assert not any('noindex' in a.get('content','') for tag,a in doc.tags if tag=='meta')
    assert all('name' not in a for tag,a in doc.tags if tag in ('input','select'))
    for tag,a in doc.tags:
        dest=(a.get('href') if tag in ('link','a') else a.get('src')) or ''
        if dest.startswith('/'):
            p=ROOT/dest.strip('/')
            assert (p/'index.html' if dest.endswith('/') else p).is_file(),dest
    hp=ROOT/(locale.lower() if locale!='en' else '')/'index.html'
    home=Page(hp)
    assert any(tag=='a' and a.get('href')==path and a.get('class')=='button violet' for tag,a in home.tags)
    assert hp.read_text(encoding='utf-8').count('id="pay-home-title"')==1
print(f'{len(paths)} unique localized calculators with reciprocal hreflang, existing routes and homepage links.')
