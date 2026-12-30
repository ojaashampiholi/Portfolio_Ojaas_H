# Portfolio discoverability review and maintenance

## Purpose

Make the portfolio easier to find and understand for people looking for applied ML leadership, independent AI evaluation research, teaching and technical writing. Keep industry and research equally visible without inventing achievements, affiliation or readership. Search Console is the only approved measurement source; do not add a tracking script or email collection.

## What changed

- Each indexable HTML page has one canonical URL, a distinct title and description, a resolvable WebPage/CollectionPage or ProfilePage identifier linked to the existing Person and WebSite entities, and explicit author identity. Native articles retain dates, titles and author attribution and now have stable article IDs. External writing remains links to its original source.
- Case titles identify the actual project and problem, not generic project names. The visible technical topics link to real work and published writing. Search terms are editorial hypotheses, not measured keyword volume.
- About now distributes motivation, three principles and career journey across balanced desktop rows; the six direct section links, personal interests and all contact routes remain usable at mobile sizes. Speaking topics and the reusable short bio are visible, and the footer is compact.
- The English-language UI uses the existing local Latin font subsets rather than shipping declarations and unused variants for every script. Browser fallback handles additional scripts and symbols, with approximate adjusted local font metrics. Article columns use stable rem widths. Blog/archive filters reserve layout space before JavaScript initializes; controls are inert until ready and hidden without JS, with all entries still readable. It adds no network origin or extra runtime JS.
- The same 15 canonical content routes, RSS, sitemap, resume and verification file remain; no domain migration or new indexable faceted pages.

## Acceptance and maintenance

Build with the existing public production flags, then run `scripts/verify.py`, `scripts/audit-discoverability.py`, the two filter unit scripts, and writing fixture tests. Use `scripts/verify-responsive.py` for before/after rendering at 1920, 1440, 390 and 320 pixels and `scripts/verify-about.py` for the About grid, section links and keyboard skip. Use `scripts/verify-performance.py` for a cold-cache before/after Chromium lab sample; repeat on the same machine and network settings. Lab LCP, FCP and CLS are not field Core Web Vitals or proof of ranking changes. After deployment inspect the actual public pages, verify the sitemap and Search Console property, and retest contact links without sending messages.

When a new article publishes, verify its canonical, title, description, displayed byline/date, stable article/author identifiers, evidence and source links, topic tags, internal reading paths, RSS and sitemap membership. Use one specific primary topic and related language naturally; don't create pages solely to target near-duplicate keywords. Keep benchmark results auditable and distinguish synthetic/replayed work from employer results.

Review Search Console over comparable 28-day windows. Examine name searches, then industry/research/topic queries and page-level impressions, clicks, CTR and position; inspect URLs excluded from indexing and any structured-data errors. This does not measure total article readers, time on page, leads or causality. If available, examine Google's generative-search performance reporting; do not assume access or traffic. Use clear headings, source-linked original evidence and crawlable links rather than attempting to optimize for hidden ranking factors.

A GitHub Pages project path cannot set the host-root robots.txt or site-name independently. Preserve the existing project sitemap and verification. The separate root-homepage and custom-domain proposals require owner approval and are not part of this PR.

## Primary references

- [Google Search Essentials](https://developers.google.com/search/docs/essentials)
- [Google's guide to optimizing for generative AI features](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) (foundational SEO and useful original information; no special llms.txt requirement)
- [Google ProfilePage structured data](https://developers.google.com/search/docs/appearance/structured-data/profile-page)
- [Google Article structured data](https://developers.google.com/search/docs/appearance/structured-data/article)
- [web.dev font best practices](https://web.dev/articles/font-best-practices)
- [web.dev Optimize LCP](https://web.dev/articles/optimize-lcp)

These are implementation guidance, not an assurance of indexation, rich-result eligibility, AI citations or improved position.
