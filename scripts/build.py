#!/usr/bin/env python3
"""Build a static reference guide. Python standard library only."""
from __future__ import annotations
import argparse, csv, html, json, re, shutil, unicodedata
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "source" / "citations.md"
CANONICAL = "https://assprofdrbergh.github.io/ResearchFindings/"
NAME = "Andreas Bergh"
ORCID = "https://orcid.org/0000-0003-2621-6769"
HOMEPAGE = "https://sites.google.com/view/andreasbergh/home"
PROFILE = "https://portal.research.lu.se/en/persons/andreas-bergh/"
IFN = "https://www.ifn.se/forskare/ifn-forskare/andreas-bergh/"
CV = "https://drbergh.substack.com/p/cv"
MANAGE = "https://github.com/AssProfDrbergh/ResearchFindings/actions/workflows/publish.yml"
HIDDEN = ROOT / "source" / "hidden-papers.json"
UPDATED = "2026-12-27"

# Topic headings from Andreas Bergh's topic-arranged publication CV.
# Topics are independent of publication type, so journal counts stay accurate.
GROUPS = {
    1: ("Populism", "Populism"),
    2: ("The welfare state and inequality", "The welfare state and inequality"),
    3: ("Welfare state reform", "Welfare state reform"),
    4: ("Development & globalization", "Development & globalization"),
    5: ("Corruption & Local government", "Corruption & Local government"),
    6: ("Institutions and social norms", "Institutions and social norms"),
    7: ("Growth", "Growth"),
    8: ("Migration", "Migration"),
    9: ("The sharing economy, technology and entrepreneurship", "The sharing economy, technology and entrepreneurship"),
    10: ("Swedish text books", "Swedish text books"),
    11: ("Book reviews", "Book reviews"),
    12: ("Other writing", "Other writing (selection)"),
}
TOPICS = json.loads((ROOT / "source" / "topics.json").read_text(encoding="utf-8"))
SLUG_MAP = json.loads((ROOT / "source" / "slug-map.json").read_text(encoding="utf-8"))

def esc(s): return html.escape(str(s), quote=True)
def slug(s):
    s = ''.join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))
    return re.sub("[^a-z0-9]+", "-", s).strip("-")

def parse():
    papers, group, paper = [], None, None
    for line in MD.read_text(encoding="utf-8").splitlines():
        group_match = re.match(r"^## (\d+)\.", line)
        if group_match:
            group = int(group_match[1]); paper = None; continue
        if line.startswith("### "):
            heading = re.sub(r"^\d+\.\s+", "", line[4:])
            match = re.match(r"(.+?) \((\d{4}[a-z]?)\)\. (.+)$", heading)
            if not match: raise ValueError(f"Unparseable heading: {heading}")
            authors, year, title = match.groups()
            stable_slug = SLUG_MAP.get(title, f"{year[:4]}-{slug(title)}")
            paper = {"slug": stable_slug, "authors": authors, "year": int(year[:4]),
                     "citation_year": year, "title": title, "group": TOPICS[stable_slug],
                     "topic": GROUPS[TOPICS[stable_slug]][0],
                     "kind": "Journal article" if group <= 4 else "Working paper" if group == 5 else "Book" if "Studentlitteratur" in heading or "kapitalistiska" in title.lower() else "Report",
                     "findings": []}
            papers.append(paper); continue
        if paper and line.startswith("*") and "[" in line:
            source_match = re.search(r"\[([^]]+)\]\((https?://[^)]+)\)", line)
            if not source_match: raise ValueError(line)
            paper["venue"] = line[:source_match.start()].replace("*", "").strip(" .")
            paper["source"] = source_match.group(2)
            paper["doi"] = paper["source"].removeprefix("https://doi.org/") if paper["source"].startswith("https://doi.org/") else None
        if paper and line.startswith("- "):
            item = {"id": f"finding-{len(paper['findings'])+1}", "text": line[2:].strip()}
            if paper["slug"] == "2004-universal-welfare-state" and not paper["findings"]:
                item["locator"] = "Printed p. 746, ‘The Universal Welfare State in Existing Literature’."
                item["note"] = "The article explicitly enumerates universal, social democratic, institutional, comprehensive, encompassing and Scandinavian; Nordic is a related discovery term."
            paper["findings"].append(item)
    if not papers or any(not p.get("source") or not p["findings"] for p in papers):
        raise ValueError("Missing source or findings")
    if set(TOPICS) != {p["slug"] for p in papers} or not set(TOPICS.values()) <= set(GROUPS):
        raise ValueError("Missing or invalid topic assignments")
    if len({p["slug"] for p in papers}) != len(papers):
        raise ValueError("Duplicate publication URL")
    return papers

def hidden_slugs(papers):
    hidden = json.loads(HIDDEN.read_text(encoding="utf-8"))
    if not isinstance(hidden, list) or not all(isinstance(s, str) for s in hidden):
        raise ValueError("hidden-papers.json must contain a list of publication slugs")
    if len(set(hidden)) != len(hidden) or not set(hidden) <= {p["slug"] for p in papers}:
        raise ValueError("Unknown or duplicate hidden publication")
    return set(hidden)

def public_markdown(papers):
    # Reuse source blocks verbatim, but emit them under the CV's topics.
    blocks = {}
    current = None
    for line in MD.read_text(encoding="utf-8").splitlines():
        if re.match(r"^## (\d+)\.", line):
            current = None
        elif line.startswith("### "):
            heading = re.sub(r"^\d+\.\s+", "", line[4:])
            match = re.match(r"(.+?) \((\d{4}[a-z]?)\)\. (.+)$", heading)
            if not match:
                raise ValueError(line)
            current = [line]
            blocks[match.group(3)] = current
        elif current is not None:
            current.append(line)
    chunks = ["# Suggested citations – Andreas Bergh", "",
              f"This selected collection contains {len(papers)} distinct works. Suggested sentences are paraphrases, not quotations. Cite the original publications; year suffixes distinguish works within this guide.", ""]
    number = 0
    for group, (_, heading) in GROUPS.items():
        selected = [p for p in papers if p["group"] == group]
        if not selected:
            continue
        chunks.extend([f"## {heading}", ""])
        for p in selected:
            number += 1
            block = blocks[p["title"]]
            chunks.append(re.sub(r"^### \d+\.\s+", f"### {number}. ", block[0]))
            chunks.extend(block[1:])
    return "\n".join(chunks).rstrip() + "\n"

def meta(title, description, prefix, canonical, preview, about=None):
    obj = {"@context": "https://schema.org", "@type": "WebPage", "name": title,
           "description": description, "url": canonical, "dateModified": UPDATED,
           "author": {"@type": "Person", "name": NAME, "sameAs": [ORCID, HOMEPAGE, PROFILE, IFN]}}
    if about: obj["about"] = about
    robots = "noindex,nofollow" if preview else "index,follow,max-snippet:-1"
    data = json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c")
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(description)}"><meta name="robots" content="{robots}">
<link rel="canonical" href="{esc(canonical)}"><meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{esc(canonical)}">
<link rel="stylesheet" href="{prefix}assets/style.css"><script type="application/ld+json">{data}</script></head>'''

def header(prefix, preview):
    badge = '<div class="preview-banner">Private review · not published on GitHub Pages yet</div>' if preview else ''
    return f'''<body>{badge}<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="header-inner"><a class="brand" href="{prefix}index.html"><span class="monogram">AB</span><span>Andreas Bergh<small>Research findings</small></span></a>
<nav aria-label="Main navigation"><a href="{prefix}index.html#publications">Publications</a><a href="{prefix}about.html">About this guide</a><a href="{CV}">CV</a><a href="{MANAGE}" title="Manage visibility (GitHub repository owner)">Manage papers</a></nav></div></header>'''

def footer(prefix):
    return f'''<footer><div class="footer-inner"><p><strong>Andreas Bergh</strong><br>Associate professor of economics · Lund University &amp; IFN</p>
<p><a href="{HOMEPAGE}">Academic homepage</a> · <a href="{ORCID}">ORCID</a> · <a href="{IFN}">IFN publications</a><br><span class="muted">Guide updated 27 December 2026 · <a href="{prefix}about.html">How to cite</a></span></p></div></footer></body></html>'''

def card(p):
    tags = GROUPS[p["group"]][0]
    search = " ".join([p["title"], p["authors"], str(p["year"]), p["venue"], tags, p["kind"], *[f["text"] + " " + f.get("note", "") for f in p["findings"]]])
    return f'''<article class="paper-card" data-group="{p["group"]}" data-search="{esc(search)}">
<div class="card-meta"><span>{esc(p["authors"])} · {p["year"]}</span><span class="count">{len(p["findings"])} finding{"s" if len(p["findings"])!=1 else ""}</span></div>
<h3><a href="papers/{p["slug"]}/index.html">{esc(p["title"])}</a></h3>
<p class="venue">{esc(p["venue"])}</p><p class="teaser">{esc(p["findings"][0]["text"])}</p>
<div class="card-links"><a href="papers/{p["slug"]}/index.html">Read findings</a><a href="{esc(p["source"])}">Original publication</a></div></article>'''

def home(papers, preview):
    n = len(papers); claims = sum(len(p["findings"]) for p in papers)
    journal = sum(p["kind"] == "Journal article" for p in papers)
    filters = ''.join(f'<button type="button" class="filter" data-filter="{k}" aria-pressed="false">{esc(v[0])}</button>' for k,v in GROUPS.items() if any(p["group"]==k for p in papers))
    sections = ''.join(f'<section class="topic-group" data-topic="{k}"><div class="section-title"><h2>{esc(v[1])}</h2><span>{sum(p["group"]==k for p in papers)} works</span></div><div class="paper-grid">{"".join(card(p) for p in papers if p["group"]==k)}</div></section>' for k,v in GROUPS.items() if any(p["group"]==k for p in papers))
    title = "Andreas Bergh – Research Findings and Citation Guide"
    desc = "Explore selected economic research by Andreas Bergh: findings, suggested citation sentences and links to the original publications."
    return meta(title, desc, "", CANONICAL, preview)+header("", preview)+f'''
<main id="main"><section class="hero"><div class="intro"><p class="eyebrow">SELECTED RESEARCH · 2004–2026</p>
<h1>Research Findings<br> and Citation Guide</h1>
<p class="lede">A searchable guide to the research of Andreas Bergh: what the papers find, what they imply, and how to cite the original work.</p>
<p class="identity"><a href="{HOMEPAGE}">Andreas Bergh</a> · Lund University and the Research Institute of Industrial Economics (IFN)</p>
<div class="hero-actions"><a class="button primary" href="#publications">Explore the research</a><a class="button outline" href="downloads/citation-guide.md" download>Download the guide</a></div></div>
<aside class="stats" aria-label="Scope of this collection"><div><strong>{journal}</strong><span>Journal articles</span></div><div><strong>{claims}</strong><span>Suggested citation sentences</span></div><div><strong>{n}</strong><span>Distinct works, including books, reports and working papers</span></div><p>Selected publications, not the complete CV. Each conclusion is linked to its source.</p></aside></section>
<div class="scope-note"><strong>Cite the original publication.</strong> These sentences are paraphrases for use in literature reviews, not quotations or new research papers. <a href="about.html">How to use this guide</a></div>
<section id="publications" class="catalog"><div class="catalog-head"><h2>Find a publication</h2><p>Search titles, authors, years, journals, topics and findings.</p></div>
<div class="search-panel"><label for="paper-search">Search publications</label><div class="search-row"><input id="paper-search" type="search" placeholder="Try social trust, redistribution or schools" autocomplete="off"><button type="button" id="clear-search" class="clear-search" hidden>Clear</button></div>
<div role="group" aria-label="Filter by topic" class="filters"><button type="button" class="filter active" data-filter="all" aria-pressed="true">All works</button>{filters}</div>
<p id="results" role="status" aria-live="polite">{n} publications · {claims} findings</p></div>
<div id="no-results" class="scope-note" hidden>No matches. Try a broader search or select All works.</div>{sections}</section>
<section class="downloads"><h2>Data and downloads</h2><p>The same guide is available as structured, machine-readable data and plain Markdown.</p><div class="hero-actions"><a class="button outline" href="downloads/citation-guide.md" download>Markdown</a><a class="button outline" href="downloads/findings.csv" download>CSV</a><a class="button outline" href="downloads/findings.json" download>JSON</a></div></section></main>
<script src="assets/search.js" defer></script>'''+footer("")

def detail(p, preview):
    prefix="../../"; canonical=f'{CANONICAL}papers/{p["slug"]}/'
    source = esc(p["source"]); title=f'{p["title"]} – Andreas Bergh Research Findings'
    desc = f'{p["authors"]} ({p["year"]}), {p["venue"]}. {p["findings"][0]["text"]}'
    about={"@type":"CreativeWork","name":p["title"],"url":p["source"],"datePublished":str(p["year"])}
    findings=[]
    for f in p["findings"]:
        note = f'<p class="locator"><strong>Source:</strong> {esc(f["locator"])} {esc(f.get("note", ""))}</p>' if f.get("locator") else ''
        findings.append(f'''<li class="finding" id="{f['id']}"><div class="finding-top"><span class="finding-label">Suggested citation {f["id"].split("-")[-1]}</span><div class="finding-actions"><a href="#{f['id']}" aria-label="Link to finding {f["id"].split("-")[-1]}">Link</a><button type="button" class="copy" data-copy="{esc(f["text"])}">Copy</button></div></div><p class="finding-text">{esc(f["text"])}</p>{note}</li>''')
    return meta(title, desc, prefix, canonical, preview, about)+header(prefix, preview)+f'''
<main class="detail" id="main"><nav class="crumb" aria-label="Breadcrumb"><a href="../../index.html#publications">All publications</a><span>/</span><span>{esc(GROUPS[p["group"]][0])}</span></nav>
<section class="paper-header"><p class="eyebrow">{esc(p["kind"].upper())} · {p["year"]}</p><h1>{esc(p["title"])}</h1>
<p class="authors">{esc(p["authors"])} ({esc(p["citation_year"])})</p><p class="venue">{esc(p["venue"])}</p>
<a class="button primary" href="{source}">Original publication</a>{f'<p class="doi">DOI: <a href="{source}">{esc(p["doi"])}</a></p>' if p["doi"] else ''}
</section><div class="scope-note"><strong>Reference guide, not the original paper.</strong> Cite {esc(p["authors"])} ({esc(p["citation_year"])}) in your bibliography and check the <a href="{source}">publication</a> for full scope and context.</div>
<section><div class="section-title"><h2>Key findings and suggested citations</h2><span>{len(findings)} finding{"s" if len(findings)!=1 else ""}</span></div><ol class="findings">{"".join(findings)}</ol></section>
<p id="copy-status" role="status" aria-live="polite"></p><p class="back"><a href="../../index.html#publications">Browse the other publications</a></p></main>
<script src="../../assets/copy.js" defer></script>'''+footer(prefix)

def about_page(papers, preview):
    title="About this research citation guide – Andreas Bergh"
    desc="How to use the research findings, source links and suggested citations."
    return meta(title,desc,"",CANONICAL+"about.html",preview)+header("",preview)+f'''
<main class="detail" id="main"><nav class="crumb"><a href="index.html">Research findings</a><span>/</span><span>About</span></nav>
<h1>About this guide</h1><p class="lede">A reading and citation aid for selected research by Andreas Bergh and co-authors.</p>
<h2>How to cite</h2><p>Each finding is written as a standalone suggested sentence. Use the original publication as the reference in your bibliography, following the DOI or publication link. The sentences are paraphrases, not quotations. The year suffixes distinguish works within this guide; adapt them to your own bibliography.</p>
<h2>What is included?</h2><p>{len(papers)} distinct works, including the publication types currently selected for the guide. This is a selected collection and does not replace the full <a href="{IFN}">IFN publication list</a> or the <a href="{CV}">CV</a>.</p>
<h2>Research integrity</h2><p>The guide distinguishes theoretical results, associations, historical interpretations and causal evidence. It is not a new paper, independent validation of results, or a substitute for reading the sources. The original article is authoritative; any source-specific note is shown alongside the relevant claim.</p>
<h2>Author</h2><p>Andreas Bergh is an associate professor of economics at Lund University and a fellow at IFN. See his <a href="{HOMEPAGE}">homepage</a>, <a href="{PROFILE}">Lund research profile</a> and <a href="{ORCID}">ORCID</a> for more information.</p>
<h2>Download</h2><p><a href="downloads/citation-guide.md" download>Markdown guide</a> · <a href="downloads/findings.csv" download>CSV</a> · <a href="downloads/findings.json" download>JSON</a>. Last updated 27 December 2026.</p></main>'''+footer("")

def build(out, preview):
    all_papers=parse()
    hidden=hidden_slugs(all_papers)
    papers=sorted((p for p in all_papers if p["slug"] not in hidden), key=lambda p:(p["group"],-p["year"],p["title"].casefold()))
    if not papers:
        raise ValueError("At least one work must remain published")
    out.mkdir(parents=True,exist_ok=True)
    # Delete only stale generated paper directories with known publication slugs.
    for p in all_papers:
        if p["slug"] in hidden:
            stale = out / "papers" / p["slug"]
            if stale.exists():
                shutil.rmtree(stale)
    shutil.copytree(ROOT/"assets",out/"assets",dirs_exist_ok=True)
    (out/"index.html").write_text(home(papers,preview),encoding="utf-8")
    (out/"about.html").write_text(about_page(papers,preview),encoding="utf-8")
    for p in papers:
        d=out/"papers"/p["slug"]; d.mkdir(parents=True,exist_ok=True)
        (d/"index.html").write_text(detail(p,preview),encoding="utf-8")
    downloads=out/"downloads";downloads.mkdir(exist_ok=True)
    (downloads/"citation-guide.md").write_text(public_markdown(papers),encoding="utf-8")
    (downloads/"findings.json").write_text(json.dumps({"updated":UPDATED,"note":"Suggested paraphrases; cite original work.","works":papers},ensure_ascii=False,indent=2),encoding="utf-8")
    with (downloads/"findings.csv").open("w",encoding="utf-8",newline="") as f:
        cols=["authors","year","citation_year","title","venue","kind","topic","source","doi","url","finding","source_locator","source_note"]
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
        for p in papers:
            for item in p["findings"]:
                row={k:p[k] for k in cols if k in p}
                row.update({"topic":GROUPS[p["group"]][0], "url":CANONICAL+"papers/"+p["slug"]+"/#"+item["id"], "finding":item["text"],"source_locator":item.get("locator",""),"source_note":item.get("note","")})
                w.writerow(row)
    (out/".nojekyll").touch()
    urls=[CANONICAL,CANONICAL+"about.html"]+[CANONICAL+"papers/"+p["slug"]+"/" for p in papers]
    if not preview:
        (out/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{esc(u)}</loc><lastmod>{UPDATED}</lastmod></url>\n' for u in urls)+'</urlset>\n',encoding="utf-8")
    print(f"Built {len(papers)} works, {sum(len(p['findings']) for p in papers)} findings, {len(urls)} HTML pages ({'review' if preview else 'public-ready'}).")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",type=Path,default=ROOT/"dist")
    ap.add_argument("--preview",action="store_true")
    args=ap.parse_args();build(args.out,args.preview)
