"""Generate ShiftMoon calculator pages, localized homepage CTAs and sitemap entries."""
from html import escape
from pathlib import Path
import re
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
HOST='https://shiftmoon.app'
EXISTING={'en':'/tools/shift-pay-calculator/', 'nl':'/nl/tools/ploegentoeslag-berekenen/',
          'uk':'/uk/tools/rozrakhunok-zarplaty-za-zminu/'}
NAME=dict(en='English',nl='Nederlands',de='Deutsch',fr='Français',es='Español',it='Italiano',
          pl='Polski',uk='Українська',ru='Русский',tr='Türkçe',ar='العربية',he='עברית',
          sv='Svenska',da='Dansk',nb='Norsk bokmål',fi='Suomi',ja='日本語',ko='한국어')
NAME.update({'pt-pt':'Português (Portugal)','pt-br':'Português (Brasil)'})
DEFAULT=dict(en='EUR',pl='PLN',uk='UAH',ru='RUB',tr='TRY',ar='SAR',he='ILS',
             sv='SEK',da='DKK',nb='NOK',ja='JPY',ko='KRW')
DEFAULT['pt-br']='BRL'
CURRENCIES=('EUR','USD','GBP','CAD','AUD','NZD','CHF','PLN','CZK','UAH','RUB','TRY','BRL','MXN',
            'SEK','DKK','NOK','ILS','SAR','AED','JPY','KRW','INR','ZAR')
KEYS=('title intro back heading rate currency start end break percent eligible hint overnight calculate '
      'example result base extra paid privacy limits error fix store languages nojs worked badge empty eligibleTime').split()
lines=(ROOT/'tools/pay-tool-locales.txt').read_text(encoding='utf-8').splitlines()
assert len(lines)==2*len(NAME)

def tag(lang):
    return {'pt-pt':'pt-PT','pt-br':'pt-BR'}.get(lang,lang)

def path(lang):
    return EXISTING.get(lang,f'/{lang}/tools/shift-pay-calculator/')

def home(lang):
    return '/' if lang=='en' else f'/{lang}/'

def translated(raw):
    parts=raw.split('|')
    assert len(parts)==len(KEYS) and all(parts)
    return dict(zip(KEYS,map(escape,parts)))

LANGS=dict(zip(lines[::2],map(translated,lines[1::2])))
assert set(LANGS)==set(NAME)
alternates=''.join(f'<link rel="alternate" hreflang="{tag(l)}" href="{HOST+path(l)}">\n' for l in LANGS)
alternates+=f'<link rel="alternate" hreflang="x-default" href="{HOST+path("en")}">'

def update_home(lang, t):
    p=ROOT/home(lang).strip('/')/'index.html'
    s=p.read_text(encoding='utf-8')
    cta=(f'<!-- pay-calculator-cta:start -->\n<section class="container pay-home" aria-labelledby="pay-home-title">'
         f'<div><h2 id="pay-home-title">{t["title"]}</h2><p>{t["badge"]}</p></div>'
         f'<a class="button violet" href="{path(lang)}">{t["calculate"]} <span aria-hidden="true">↗</span></a>'
         f'</section>\n<!-- pay-calculator-cta:end -->\n      ')
    s=re.sub(r'<!-- pay-calculator-cta:start -->.*?<!-- pay-calculator-cta:end -->\s*','',s,flags=re.S)
    matches=list(re.finditer(r'<section class="container product-facts"[^>]*>.*?</section>\s*',s,re.S))
    assert len(matches)==1,lang
    i=matches[0].end()
    p.write_text(s[:i]+cta+s[i:],encoding='utf-8')

def page(lang,t):
    locale=tag(lang)
    direction=' dir="rtl"' if lang in ('ar','he') else ''
    url=HOST+path(lang)
    default=DEFAULT.get(lang,'EUR')
    ordered=(default,)+tuple(c for c in CURRENCIES if c!=default)
    currencies=''.join(f'<option value="{c}">{c}</option>' for c in ordered)
    langlinks=''.join(f'<a lang="{tag(l)}" hreflang="{tag(l)}" href="{path(l)}"'
                      +(' aria-current="page"' if l==lang else '')+f'>{NAME[l]}</a>' for l in LANGS)
    help_svg='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="5" y="10" width="14" height="10" rx="3"/><path d="M8 10V7a4 4 0 1 1 8 0v3"/></svg>'
    s=f'''<!doctype html>
<html lang="{locale}"{direction}>
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t['title']} | ShiftMoon</title><meta name="description" content="{t['intro']}"><meta name="theme-color" content="#f9f8f5">
<link rel="canonical" href="{url}">
{alternates}
<link rel="icon" href="/assets/favicon.png"><link rel="stylesheet" href="/assets/site.css"><link rel="stylesheet" href="/assets/pay-calculator.css">
<meta property="og:type" content="website"><meta property="og:title" content="{t['title']}"><meta property="og:description" content="{t['intro']}"><meta property="og:url" content="{url}"><meta property="og:image" content="{HOST}/assets/social-card.png">
<script defer src="/assets/pay-tool.js"></script>
</head>
<body class="pay-page"><main id="main" class="pay-shell">
<a class="pay-back" href="{home(lang)}"><img src="/assets/app-icon-small.webp" alt="" width="31" height="31">{t['back']}</a>
<header class="pay-intro"><span class="eyebrow">{t['badge']}</span><h1>{t['title']}</h1><p>{t['intro']}</p></header>
<div class="pay-columns">
<section class="pay-card" aria-labelledby="shift-details-title">
<h2 id="shift-details-title">{t['heading']}</h2>
<form id="shift-pay-tool" novalidate>
<div id="pay-error" tabindex="-1" hidden class="pay-error"><p>{t['error']}</p><a href="#rate">{t['fix']}</a></div>
<div class="pay-field-grid">
<div class="pay-field"><label for="rate">{t['rate']}</label><input id="rate" inputmode="decimal" maxlength="12" required></div>
<div class="pay-field"><label for="currency">{t['currency']}</label><select id="currency" dir="ltr">{currencies}</select></div>
<div class="pay-field"><label for="start">{t['start']}</label><input id="start" type="time" required></div>
<div class="pay-field"><label for="end">{t['end']}</label><input id="end" type="time" required aria-describedby="overnight"><p class="pay-next" id="overnight" hidden>{t['overnight']}</p></div>
<div class="pay-field"><label for="break">{t['break']}</label><input id="break" inputmode="numeric" maxlength="4" value="0"></div>
</div>
<fieldset class="pay-premium-fields" aria-label="{t['percent']}">
<div class="pay-field-grid">
<div class="pay-field"><label for="percent">{t['percent']}</label><input id="percent" inputmode="decimal" maxlength="7" value="0" aria-describedby="premium-hint"></div>
<div class="pay-field"><label for="premiumMinutes">{t['eligible']}</label><input id="premiumMinutes" inputmode="numeric" maxlength="4" aria-describedby="premium-hint"></div>
</div><p id="premium-hint" class="pay-hint">{t['hint']}</p>
</fieldset>
<div class="pay-actions"><button class="button violet" type="submit" disabled>{t['calculate']}</button><button class="button secondary" type="button" id="pay-example" disabled>{t['example']}</button></div>
<noscript><p>{t['nojs']}</p></noscript>
</form>
<p class="pay-note">{help_svg}<span>{t['privacy']}</span></p>
</section>
<section class="pay-card pay-result" aria-labelledby="pay-result-title"><h2 id="pay-result-title">{t['result']}</h2>
<p id="pay-empty">{t['empty']}</p>
<div id="pay-results" tabindex="-1" hidden>
<p class="pay-total"><bdi id="pay-total"></bdi></p>
<dl>
<div><dt>{t['paid']}</dt><dd><bdi id="pay-paid"></bdi></dd></div>
<div id="pay-eligible-row" hidden><dt>{t['eligibleTime']}</dt><dd><bdi id="pay-eligible"></bdi></dd></div>
<div><dt>{t['base']}</dt><dd><bdi id="pay-base"></bdi></dd></div>
<div><dt>{t['extra']}</dt><dd><bdi id="pay-premium"></bdi></dd></div>
</dl></div></section>
</div>
<section class="pay-card pay-guide" aria-labelledby="pay-example-title">
<h2 id="pay-example-title">{t['example']}</h2><p>{t['worked']}</p><p>{t['limits']}</p>
<a class="button secondary" href="https://apps.apple.com/app/id6818250917">{t['store']}</a>
<details class="pay-lang"><summary>{t['languages']}</summary><nav aria-label="{t['languages']}">{langlinks}</nav></details></section>
</main></body></html>
'''
    f=ROOT/path(lang).strip('/')/'index.html'
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(s,encoding='utf-8')

for lang,t in LANGS.items():
    update_home(lang,t)
    page(lang,t)

ns='http://www.sitemaps.org/schemas/sitemap/0.9'
q=lambda v:f'{{{ns}}}{v}'
ET.register_namespace('',ns)
p=ROOT/'sitemap.xml'
tree=ET.parse(p)
byloc={node.findtext(q('loc')):node for node in tree.getroot()}
for lang in LANGS:
    for url in (HOST+path(lang),HOST+home(lang)):
        node=byloc.get(url)
        if node is None:
            node=ET.SubElement(tree.getroot(),q('url'))
            ET.SubElement(node,q('loc')).text=url
        lm=node.find(q('lastmod'))
        if lm is None: lm=ET.SubElement(node,q('lastmod'))
        lm.text='2026-12-19'
ET.indent(tree,space='  ')
tree.write(p,encoding='utf-8',xml_declaration=True)
