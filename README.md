# Ojaas Hampiholi · Portfolio

[Live portfolio](https://ojaashampiholi.github.io/Portfolio_Ojaas_H/) · [Industry](https://ojaashampiholi.github.io/Portfolio_Ojaas_H/work/#industry) · [Research](https://ojaashampiholi.github.io/Portfolio_Ojaas_H/research/) · [Writing](https://ojaashampiholi.github.io/Portfolio_Ojaas_H/writing/)

An Astro site for Ojaas’s applied ML leadership, independent research on AI evaluation, and writing. It builds to static HTML with TypeScript and CSS, with no client framework or database.

## Local development

Use Node.js 22.12+ (the Pages workflow uses Node 22) and Python 3.

```sh
npm ci
npm run dev
```

The development server opens at `http://localhost:4321`. To check the static build without changing the committed writing snapshot:

```sh
npm run check
npx astro build
npm run verify
```

`npm run build` runs the public-writing importer first through its `prebuild` hook; use `npx astro build` for a build from the existing snapshot. The HTML verifier checks internal links and anchors, metadata, schema, RSS, sitemap, and indexing rules. The [PR-only review workflow](.github/workflows/preview-check.yml) builds the base and proposed snapshots, checks responsive layouts at 1440, 390 and 320 CSS pixels, exercises related-reading navigation on mobile, and saves screenshots as temporary artifacts. It never deploys the site. For importer or publishing changes, also run `python3 scripts/test-writing.py` and `python3 scripts/test-publishing.py`.

## Where to edit

| Change | Source |
| --- | --- |
| Homepage and Industry/Research entry points | [Homepage](src/pages/index.astro), [path data](src/data/portfolio-paths.ts) |
| Profile, professional evidence and case studies | [Profile data](src/data/profile.ts), [content sources](docs/CONTENT-SOURCES.md) |
| Technical writing picks and the full archive | [Writing picks](src/data/writing-picks.ts), [Writing page](src/pages/writing/index.astro), [archive](src/pages/writing/archive.astro) |
| Original portfolio posts and their images | [Writing collection](src/content/writing/) |
| Global styles and layout | [Styles](src/styles/global.css), [base layout](src/layouts/Base.astro) |

## Publishing a post

Add Markdown under `src/content/writing/` with an accurate `title`, `description`, and `published` date. Posts default to drafts: set `draft: false` only when the piece is approved. Drafts and future-dated posts are excluded from the built pages, sitemap, and native RSS. A future timestamp is a build-time filter, not a deployment scheduler. Because the repository is public, keep embargoed drafts out of Git until they can be public.

Original posts appear at `/blog/<slug>/`. Use the author byline provided by the template; add an optional `seoTitle` only when it makes the search title clearer. Use `format` for Benchmark replay, Experiment, Field note, or Case study; `takeaway` for a plain-language finding with its limitations; and `updated` only for substantive changes. Keep article images alongside the Markdown. Optional `shareImage` needs meaningful alt text. Use `tags` for concise topics, `next` for the primary recommended internal page, and `related` for up to three additional meaningful internal links. See the [content schema](src/content.config.ts) for the exact fields.

## External writing

The homepage keeps a selected technical essay. The Writing page features native articles and points to a technical archive, with fiction and astronomy kept separate. External pieces link to their original platform; the site’s RSS feed includes only native posts.

`npm run refresh:writing` updates the committed [public-writing snapshot](src/data/public-writing.json). The [refresh workflow](.github/workflows/refresh.yml) is scheduled daily at 7:47 a.m. IST (02:17 UTC; best-effort timing) and can also be run manually. If a source fails, the importer retains its last successful snapshot rather than dropping its entries. Substack tries RSS, then public archive data. Verified public metadata in [Substack backup](src/data/substack-backup.json) or [Medium backup](src/data/medium-backup.json) can be merged without marking the source fresh. Add only confirmed published URLs, dates and titles; never drafts or copied story bodies. Rolling feeds do not remove previously verified pieces. The Actions job summary reports fetched and included counts, last successful fetch and latest included date; cached/partial/unavailable sources emit a warning. Daily commits include health timestamps even when the article set does not change, so last-check information remains auditable. Beyond Tech lists the four latest known fiction and astronomy entries while the Technical Archive excludes both.

## Deployment and indexing

[GitHub Pages](.github/workflows/deploy.yml) builds and verifies the committed snapshot on pushes to `master`. The refresh workflow calls the same deployment workflow when it commits a changed snapshot or résumé. Production uses `SITE_URL=https://ojaashampiholi.github.io`, `BASE_PATH=/Portfolio_Ojaas_H`, and `PUBLIC_INDEXABLE=true`. Preview builds are non-indexable by default. Production indexing requires an explicit HTTPS origin; crawl eligibility does not guarantee search placement.

For background and implementation decisions, see [architecture](docs/ARCHITECTURE.md) and [search discovery](docs/SEARCH-DISCOVERY.md). The approved résumé is public; don’t put private source PDFs or other personal material in this repository.
