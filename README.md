# Ojaas portfolio — local trial

Astro 7, TypeScript, native CSS, static HTML. Requires Node compatible with Astro 7 and Python 3. No client framework or database.

## Run

- `npm install`
- `npm run dev` — local preview at http://localhost:4321
- `npm run check`
- `npm run build` — refresh public writing, then generate static output
- `npm run verify` — validate generated HTML, links, schema, feeds, and index policy
- `python3 scripts/test-writing.py` — date boundaries and safe importer behavior
- `python3 scripts/test-publishing.py` — temporary published/future post fixtures, then restore clean trial build

## Authoring

Profile and project content: `src/data/profile.ts`. Add original portfolio blog posts as Markdown under `src/content/writing/`. Published posts appear at `/blog/<slug>/`, on the blog index and in RSS. Put an image alongside its Markdown file and link to it with a relative path. The collection validates title, description, publication date, optional update date, tags, and draft state. Posts default to drafts; both drafts and future-dated posts are excluded from pages, sitemap, and RSS. The first-post file is a hidden template, not an article attributed to Ojaas.

For new posts, start with one reader question and an accurate title and description. Use `seoTitle` only when a concise search title is helpful; the template adds Ojaas Hampiholi to the page title and handles the byline. Optional `format` is Benchmark replay, Experiment, Field note, or Case study. Add an optional `takeaway` (up to 280 characters) for a plain-English finding or conclusion on the post and its Blog card. Preserve uncertainty and limitations in the takeaway. Add `updated` only for a substantive revision. Use `shareImage: { src: ./figure.webp, alt: "Description of the figure" }` for a relevant share preview, and `next: { label: "Read the related study", path: /research/#proposed-study }` for one useful internal next step. Keep drafts and unpublished materials out of public links.

## Public writing and inferred themes

`npm run refresh:writing` updates the public writing snapshot. GitHub Actions runs it weekly; the Pages build publishes the committed snapshot. Substack tries RSS first, then the publication's public archive data. If both fail, it keeps the last snapshot and merges any verified public stories listed in `src/data/substack-backup.json`. Only add an entry after checking its title, date and canonical link on the public archive; the backup does not mark a blocked source as fresh.

The importer stores plain-text metadata and brief public excerpts in `src/data/public-writing.json`; no remote HTML executes. URLs are restricted to the supplied publication hosts. Tracking parameters are removed, repeated titles are deduplicated, future dates are excluded, and network failures retain the source's last successful snapshot with a visible stale-data notice.

Current interests are a **rule-based inference prototype**, not an LLM service. Six transparent topic rules use titles, excerpts, source tags and known publication context over a rolling 60-day window. Each result links to evidence. The Substack fiction theme describes the publication; fictional events are not treated as biographical facts or personal beliefs. Topic rules can be expanded as the writing changes. Feed/archive availability bounds coverage; public availability is not proof of search-engine indexing.

The homepage shows one latest article from each source; the writing hub shows three per source so daily astronomy notes do not displace technical work. Original-platform links remain external; the native RSS feed contains only original native posts.

## Public launch

This trial has not been deployed. It defaults to noindex and robots Disallow. Choose the final domain, then set `SITE_URL=https://your-domain` and `PUBLIC_INDEXABLE=true` when building. Public mode requires an explicit HTTPS origin. Serve `dist/` through a static host with directory-index support and a real 404 response using `404.html`. Test deployed headers, status codes, crawl access and performance before launch. Metadata and readable HTML support discovery; search or AI-answer inclusion cannot be guaranteed.

Raw résumé/profile PDFs and phone numbers are not included in public assets. Source-derived professional claims are tracked in ../docs/CONTENT-SOURCES.md.
