#!/usr/bin/env python3
"""Verify exported site structure against its data, using the standard library."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote
import csv, json, sys, re

class Inspector(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=set();self.links=[];self.cards=0;self.findings=0;self.robots=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a:
            assert a["id"] not in self.ids, f"Duplicate ID {a['id']}"
            self.ids.add(a["id"])
        if tag in ("a","link") and "href" in a:self.links.append(a["href"])
        if tag=="script" and "src" in a:self.links.append(a["src"])
        if "paper-card" in a.get("class","").split():self.cards+=1
        if "finding" in a.get("class","").split():self.findings+=1
        if tag=="meta" and a.get("name")=="robots":self.robots=a.get("content")

root=Path(sys.argv[1]).resolve()
data=json.loads((root/"downloads/findings.json").read_text())
works=data["works"]; claims=sum(len(w["findings"]) for w in works)
assert works and claims and len({w["slug"] for w in works})==len(works)
assert len(list(csv.DictReader((root/"downloads/findings.csv").open(encoding="utf-8"))))==claims
pages={}
for p in root.rglob("*.html"):
    raw=p.read_text()
    assert "dropbox.com" not in raw
    assert raw.count("<h1>")==1, p
    q=Inspector();q.feed(raw);pages[p]=q
assert len(pages)==len(works)+2
assert pages[root/"index.html"].cards==len(works)
total=0
for w in works:
    p=root/"papers"/w["slug"]/"index.html"
    q=pages[p];assert q.findings==len(w["findings"]);total+=q.findings
    for f in w["findings"]:assert f["id"] in q.ids
    assert w["source"] in q.links
    assert w["source"].startswith("https://")
assert total==claims
for p,q in pages.items():
    for link in q.links:
        u=urlparse(link)
        if u.scheme or u.netloc:continue
        target=(p.parent/unquote(u.path)).resolve() if u.path else p
        if target.is_dir():target=target/"index.html"
        assert target.exists(), (p,link)
        if u.fragment and target in pages:assert u.fragment in pages[target].ids,(p,link)
for f in (root/"downloads").iterdir():assert "dropbox.com" not in f.read_text()
preview=pages[root/"index.html"].robots.startswith("noindex")
assert all(p.robots.startswith("noindex" if preview else "index") for p in pages.values())
if not preview:assert (root/"sitemap.xml").read_text().count("<url>")==len(pages)
print(f"Verified {len(pages)} static pages, {len(works)} works, {claims} claim anchors, all internal links and source links; preview={preview}.")
