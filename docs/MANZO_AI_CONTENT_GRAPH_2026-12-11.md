# IA02 — Site architecture & content graph (2026-12-11)

## Authoritative deployment
Production: https://marcelojfc.github.io/manzo-ai/ — repository marcelojfc/manzo-ai, main f68350d8eddcd7e93516f14b2e75e7dbbd299081 (Cognitive Flow v1.0).
Evidence: https://github.com/marcelojfc/manzo-ai/actions/runs/48599027571 — Pages artifact 16431400275 downloaded and parsed locally.
Legacy: manzo8b/manzo-ai main c9950826ce182ceb62caab62c357d1d4f66def8a, run https://github.com/manzo8b/manzo-ai/actions/runs/48520405612, artifact 16391667190.
The old domain applies 147 client-side redirects after preflight. IA01 PR #86 there is superseded for the production catalogue; do not merge it into the legacy site. IA01 code was ported to the actual production repository with corrected origin.

## Verified HTML inventory
| Locale | index.html pages | self-canonical indexable | noindex |
|---|---:|---:|---:|
| IT |72|66|6|
| EN |55|49|6|
| ES |55|49|6|
| Common |1|1|0|
| Total |183|165|18|

Two supplemental HTML files (404 and verification file) excluded from the page graph. 25 Academy cards in each locale; Teaching Lab remains an Italian edition. Static HTML analysis, not a Google indexing report or rendered browser audit.

Graph: 2,381 unique directed page pairs, 3,187 inter-page anchor occurrences (excludes self links); 1,770 fragment links to index pages; 38 links to existing non-index files; 740 links outside site scope. No missing internal destinations or page fragments. All 165 indexable pages in sitemap.xml; all reachable; none orphaned except root by design. Click depth from language selector: 0=1, 1=3, 2=67, 3=94. No exact duplicate titles within an indexed locale; semantic overlap still requires editorial analysis. Zero public alternate issues. 33 alternate observations concern excluded pages pointing to excluded pages and are informational, not public translation failures.

## Editorial gaps: 17 indexed Italian-only pages
- Teaching Lab: course, start, glossary, multimedia lab, modules 01–05, presentation, image/video/voice studios, multimedia workspace (14 pages).
- Podcast episode 00, Oracle City issue 01, prompt-engineering video page (3).
No artificial hreflang targets; review native translations before publishing.

## Critical migration discrepancy
Legacy final artifact: 147 meta-refresh redirects to MarceloJFC, 18 self-canonical pages (Human Intelligence Lab, enterprise course and four units per language), 18 noindex. Legacy sitemap still advertises 165 URLs, including 147 redirect URLs. This is a separate migration cleanup task: validate exact target content, expand redirect map to all equivalent routes, rebuild old sitemap after overlay, preserve privacy/noindex, avoid changing canonical URLs without verification. GitHub Pages does not provide HTTP 301 in this implementation. Do not remove legacy pages or force a redirect without checking target parity.

## Next implementation
IA03: preserve Cognitive Flow v1.0 and all existing route identities; audit actual journey links and prerequisite graph, then prioritize guided journeys, with explicit change to catalog-first QA contract. IA04: localize genuine gaps; IA05: migration parity, canonical and sitemap reconciliation, Search Console verification.
No CSS, HTML visual layouts, auth or production deploy modified here. IA01 candidate build and browser QA pending; no claim of Google indexation. Full page inventory and graph generated locally and delivered with reproducible Python script. Baseline script assertions passed against both downloaded deploy archives.
