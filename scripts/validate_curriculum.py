#!/usr/bin/env python3
"""Check the four frozen user-supplied curriculum sources and their rendered pages."""
from pathlib import Path
import hashlib,json,sys
from lxml import etree,html
ROOT=Path('source'); ID='{http://www.w3.org/XML/1998/namespace}id'
ns={'xml':'http://www.w3.org/XML/1998/namespace'}
manifest=json.loads((ROOT/'curriculum/manifest.json').read_text(encoding='utf-8'))
expected_counts={'jc':34,'ol':21,'hl':21,'fl':24}
ids=[]
for level,n in expected_counts.items():
    path=ROOT/'curriculum'/f'{level}.ptx';data=path.read_bytes();meta=manifest[level]
    # Digest protects source fidelity. The manifest must be regenerated from the supplied LaTeX when intentionally edited.
    assert hashlib.sha256(data).hexdigest()==meta['source_sha256'],f'Changed frozen curriculum source: {path}'
    root=etree.fromstring(data); assert root.tag=='appendix'
    topics=meta['topics'];assert len(topics)==n and len(set(topics))==n
    assert len(root.xpath('.//li'))==meta['list_items']
    assert len(root.xpath('.//m'))==meta['math_elements']
    assert not root.xpath('.//url|.//interactive|.//remark|.//figure'),f'External display or injected teaching content: {level}'
    assert all(len(root.xpath('.//*[@xml:id=$i]',namespaces=ns,i=i))==1 for i in topics)
    if level=='ol':assert 'Additional Higher Level outcomes' not in ''.join(root.itertext())
    if level=='hl':assert 'Additional Higher Level outcomes' in ''.join(root.itertext())
    ids.extend(topics)
assert len(ids)==len(set(ids))==100
if '--rendered' not in sys.argv:
    print('Validated all four original-package conversions, 100 outcomes/topics; no external curriculum displays.')
    sys.exit(0)
book=etree.parse(str(ROOT/'main.ptx'));book.xinclude();back=book.find('.//backmatter')
app_ids=[a.get(ID) for a in back.findall('appendix')]
assert app_ids[:6]==['chapter-glossary','geometry-appendix-b','jc-learning-outcomes-appendix','lc-ol-introduction','lc-hl-introduction','lc-fl-learning-outcomes-appendix'],app_ids
for i in ids:
    assert len(back.xpath('.//*[@xml:id=$i]',namespaces=ns,i=i))==1,i
for part in book.findall('.//part'):
    for el in part.xpath('.//chapter|.//section|.//subsection|.//paragraphs'):
        title=(el.findtext('title') or '').lower()
        assert 'learning outcome' not in title and 'curriculum signpost' not in title,title
        assert el.get(ID) not in ids
    for xref in part.xpath('.//xref'):
        assert not any(i in ids for i in (xref.get('ref') or '').split()),xref.get('ref')
seen=set()
for p in Path('output/web').glob('*.html'):
    doc=html.fromstring(p.read_text(encoding='utf-8'))
    seen.update(doc.xpath('//@id'))
assert set(ids)<=seen, sorted(set(ids)-seen)
print('Verified all 100 outcome/topic anchors in native rendered pages; Foundation is last among the curriculum appendices and all curricula are in backmatter.')
