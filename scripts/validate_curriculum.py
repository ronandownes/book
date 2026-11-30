#!/usr/bin/env python3
"""Check frozen curriculum sources and verify the requested published back matter."""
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
assert app_ids==['chapter-glossary','geometry-appendix-b'],app_ids
references=back.findall('references')
assert len(references)==1 and references[0].get(ID)=='book-bibliography'
assert references[0].findtext('title')=='Bibliography'
assert not set(back.xpath('.//@xml:id',namespaces=ns)).intersection(ids)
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
assert 'book-bibliography' in seen, 'Bibliography is not rendered'
assert not set(ids).intersection(seen), sorted(set(ids).intersection(seen))
print('Verified the rendered book contains Appendices A and B plus the bibliography; curriculum outcomes are not rendered.')
