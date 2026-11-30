#!/usr/bin/env python3
"""Validate official outcomes in the backmatter, never in teaching parts."""
from pathlib import Path
import json
from lxml import etree, html

site = Path("output/web")
manifest = json.loads(Path("source/learning-outcomes-pages.json").read_text(encoding="utf-8"))
entries = manifest["pages"]
assert len(entries) == 55
book = etree.parse("source/main.ptx")
book.xinclude()
ns = {"xml": "http://www.w3.org/XML/1998/namespace"}
ids = book.xpath("//@xml:id", namespaces=ns)
assert len(ids) == len(set(ids)), "Duplicate XML IDs"
back = book.find(".//backmatter")
appendices = back.findall("appendix")
expected = ["chapter-glossary", "geometry-appendix-b", "jc-learning-outcomes-appendix",
            "lc-fl-learning-outcomes-appendix", "lc-ol-introduction", "lc-hl-introduction"]
assert [a.get("{http://www.w3.org/XML/1998/namespace}id") for a in appendices[:6]] == expected
for part in book.findall(".//part"):
    for node in part.iter():
        if node.tag in {"chapter", "section", "subsection", "paragraphs"}:
            title = node.findtext("title") or ""
            assert "learning outcome" not in title.lower() and "curriculum signpost" not in title.lower(), title
            ident = node.get("{http://www.w3.org/XML/1998/namespace}id") or ""
            assert not ident.startswith(("jc-outcomes-", "lc-ol-outcomes-")), ident
# Index rendered native sections once: subsections can be on a strand page,
# rather than a standalone page, depending on PreTeXt chunking.
wanted = {item["id"]: item for item in entries}
found = set()
for path in site.glob("*.html"):
    doc = html.fromstring(path.read_text(encoding="utf-8"))
    for section in doc.xpath("//section[@id]"):
        ident = section.get("id")
        if ident not in wanted:
            continue
        item = wanted[ident]
        if item["code"] not in section.text_content():
            raise ValueError("Incorrect outcome code: " + ident)
        if not section.xpath(".//div[contains(concat(' ', normalize-space(@class), ' '), ' para ')]"):
            raise ValueError("Missing outcome statement: " + ident)
        if section.xpath(".//*[contains(concat(' ', normalize-space(@class), ' '), ' remark ')]"):
            raise ValueError("Teaching remark in " + ident)
        found.add(ident)
for ident in wanted:
    nodes = back.xpath(".//*[@xml:id=$ident]", namespaces=ns, ident=ident)
    assert len(nodes) == 1, "Outcome missing from appendix: " + ident
assert found == set(wanted), "Missing rendered outcomes: " + str(sorted(set(wanted)-found))
print("Verified 55 official JC/OL outcomes in appendices C and E, no outcome chapters in teaching Parts.")
