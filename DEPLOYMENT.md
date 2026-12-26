# Andreas Bergh – Research Findings and Citation Guide

Static, buildless site for GitHub Pages at the proposed project URL:
`https://assprofdrbergh.github.io/ResearchFindings/`.

The site is independent of the EliteParticipation project. Only the citation guide and public article links are included: no source PDFs, Dropbox URLs, credentials or private review material.

## Publishing

1. Review the content first. The live review copy is owner-private and is intentionally marked `noindex`. The separate public-ready package is generated without the review banner or `noindex`.
2. Sign in to your GitHub account and create a public repository named **ResearchFindings**. Upload the contents of the public-ready package (not the enclosing ZIP or directory) to the default branch. The root must contain `index.html`, `assets/`, `papers/`, `downloads/`, `sitemap.xml` and `.nojekyll`.
3. In repository Settings → Pages, select **Deploy from a branch**, the default branch and the root folder. After a successful deployment, check the exact public URL returned by GitHub. If a different repository name or host is used, change `CANONICAL` in the build script and rebuild.
4. Visit the homepage and a paper page without signing in. Check that the **original publications** link correctly and that all findings are visible even without JavaScript. At the host root, inspect `https://assprofdrbergh.github.io/robots.txt` (not a project-subdirectory robots file). A missing or permissive robots file is fine; do not overwrite existing account-level crawler rules without reviewing their effect on other projects. Check Googlebot and any desired AI search/training bots independently.
5. Link visibly from your academic homepage and CV using **Research Findings and Citation Guide**. Announce it once on your English Substack. In Google Search Console, verify the site property, submit the sitemap and use URL Inspection for the main page. Indexing and training are not guaranteed.

The public resource is a citation guide, not new journal publications or a second version of the original papers. Cite the original publications. The pages deliberately do not declare Google Scholar article metadata for the derivative summaries.

## Updating

The single editable source is `source/citations.md`. Its publication headings, source links and bullets are parsed into the website, JSON, CSV and Markdown downloads. Add newly approved findings or publications there. `source/slug-map.json` preserves existing publication URLs when the source order changes. For an existing publication, keep existing finding numbers stable by appending new findings; if you substantially reorder a publication's findings, review any previously shared claim anchors.

To rebuild locally using Python 3 (no dependencies):

```sh
python3 scripts/build.py --out docs
python3 scripts/check.py docs
```

Upload the regenerated site files to GitHub Pages, replacing previous generated files only after review. The included public-ready package already contains the built site at its root.

For private review use `python3 scripts/build.py --preview --out dist`. Never publish the private review output on the public GitHub repository.

## Suggested CV entry

**Research findings and citation guide:** A searchable guide to selected research publications, with key findings and suggested citations. Link to the verified public URL once live.
