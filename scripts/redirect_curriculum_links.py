#!/usr/bin/env python3
"""Preserve previously published curriculum links without duplicating content."""
from pathlib import Path
from html import escape
from lxml import html
site = Path('output/web')
anchors = {}
for p in sorted(site.glob('*.html')):
    doc = html.fromstring(p.read_text(encoding='utf-8'))
    for ident in doc.xpath('//section/@id | //article/@id | //div/@id | //li/@id | //p/@id'):
        if ident not in anchors or p.stem == ident:
            anchors[ident] = p.name + '#' + ident
aliases = {}
for strand, prefix, number, count, target in [
    ('statistics','sp',1,7,'statistics-and-probability-strand'),
    ('geometry','gt',2,4,'geometry-and-trigonometry-strand'),
    ('number','n',3,4,'number-strand'),
    ('algebra','af',4,4,'algebra-and-functions-strand'),
    ('functions','af',5,2,'algebra-and-functions-strand'),
]:
    aliases[f'lc-ol-{strand}-outcomes'] = 'lc-ol-' + target
    for i in range(1,count+1):
        aliases[f'lc-ol-{strand}-{number}-{i}'] = f'lc-ol-{prefix}{i+4 if strand=="functions" else i}'
for ident in list(anchors):
    if ident.startswith('jc-outcomes-') or ident.startswith(('lc-ol-n','lc-ol-gt','lc-ol-af','lc-ol-sp','lc-hl-n','lc-hl-gt','lc-hl-af','lc-hl-sp','lc-fl-n','lc-fl-gt','lc-fl-af','lc-fl-sp')):
        aliases.setdefault(ident,ident)
for alias, target in aliases.items():
    page = site/(alias+'.html')
    if page.exists():
        continue
    if target not in anchors:
        raise RuntimeError(f'Missing curriculum link target: {target}')
    url = escape(anchors[target],quote=True)
    page.write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Learning outcomes</title><meta http-equiv="refresh" content="0; url={url}"><link rel="canonical" href="{url}"></head><body><p><a href="{url}">Open the learning outcome in its curriculum appendix.</a></p></body></html>\n',encoding='utf-8')
print('Preserved legacy and direct learning outcome URLs without duplicating official text.')
