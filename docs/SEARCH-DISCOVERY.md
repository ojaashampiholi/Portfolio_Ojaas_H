# Portfolio discovery and measurement

Canonical portfolio: <https://ojaashampiholi.github.io/Portfolio_Ojaas_H/>  
Sitemap: <https://ojaashampiholi.github.io/Portfolio_Ojaas_H/sitemap.xml>

## Observed baseline: 20 December 2026

- Signed-out Google exact-name search: the portfolio was not on the first results page observed. This is not proof of exclusion from Google's index.
- The production homepage and main sections returned HTTP 200, allowed indexing and used self-referencing canonical URLs. The sitemap was accessible.
- Search Console storage/index status, Google-selected canonical, branded impressions and clicks have not been verified. They are unknown, not zero.

## Follow-up: 21 December 2026

- The live homepage returned HTTP 200 with `index, follow` and a self-referencing canonical. The [project sitemap](https://ojaashampiholi.github.io/Portfolio_Ojaas_H/sitemap.xml) returned HTTP 200 and contained 13 URLs.
- The host-wide `/robots.txt` returned HTTP 404. The generated project-path `/Portfolio_Ojaas_H/robots.txt` returned 200, but is **not host-wide crawler policy**. Google checks robots rules at the [root of the host](https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt) and treats a missing root file as no robots restrictions. Submit the project sitemap directly through Search Console rather than relying on the project-path robots file for discovery.
- The portfolio did not appear in the name-search results sampled. This does not establish index exclusion. Google-selected canonical, indexing reason, branded visibility and feature reporting remain unverified without the Search Console property.
- The live homepage has a named, task-specific description and a crawlable link to the native review-queue article. Preserve article canonicals and honest result caveats. The live homepage did not have an Open Graph image; a branded share image could improve link previews, but is not an indexing fix.

### Discovery priorities

1. Inspect the exact homepage URL in Search Console and record whether and why it is indexed, the last crawl, and Google's chosen canonical. Submit the sitemap if it is not already submitted. Measure 28-day branded impressions and clicks, plus the pages that receive them.
2. Audit whether LinkedIn Featured and the Medium bio already point back to the canonical portfolio before changing either platform. Keep one clear destination; do not change domains to try to fix unmeasured visibility.
3. Answer real questions in the portfolio's own HTML. For example, “When is Precision@K more useful than AUROC?” belongs near the answer in the worked example, with the review-budget assumption and link to its evidence. Use equivalent question–answer–evidence structure in the VariErr post without implying its inconclusive result settled the question.
4. Follow [Google’s generative-search guidance](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide): keep critical content and links crawlable, publish original evidence, and avoid AI-only schema, thin FAQ pages, or promises that an `llms.txt` file will drive citations.

## Search Console setup

1. Use the exact portfolio URL above as a URL-prefix property, including the project path. If it is already verified, use that property. Otherwise a verified owner can use the HTML-file method and add the file Google supplies to the site's public output at the requested URL. Do not guess or substitute a verification file.
2. Capture URL Inspection's current result for the canonical homepage before requesting any recrawl. Record indexing status, last crawl and Google's selected canonical if returned. Use Live Test to separate current access from Google's stored result.
3. Submit the listed sitemap in this property and record the date and status. For the homepage, request indexing once if appropriate after inspecting the current result.
4. Record branded impressions and clicks from the last complete 28 days, filtered to the name query and the portfolio. If no property access, no query rows, or no historical coverage is available, record that exact condition, not a made-up baseline. Compare the same window and filters after rollout.

[Ownership verification](https://support.google.com/webmasters/answer/9008080) · [URL Inspection](https://support.google.com/webmasters/answer/9012289)

## Referral routes

- GitHub profile README and Cosmic Notebook About: add one direct link to the canonical portfolio. These are separate repositories and require separate review changes.
- LinkedIn Featured and Medium author bio: check the signed-in profile before editing. Prefer one site link and retain the existing author identity. Do not infer a link is absent just because the public profile cannot be read.
- The planned classifier-vs-ranker LinkedIn post has a natural destination: [the runnable queue example](https://ojaashampiholi.github.io/Portfolio_Ojaas_H/blog/auroc-vs-precision-at-k/). Keep the portfolio article canonical; don't republish the full article on another channel as part of this change.
- Use one portfolio article a week as the baseline; publish up to three only when each adds distinct, verified work. Track publication and referral activity separately from branded search. Search Console does not measure social referrals.

## Portfolio editorial cadence

- Plan **one original portfolio post each week**. A second or third is optional when it answers a different reader question and has distinct evidence; do not publish filler to meet a count.
- Alternate between **applied ML field notes** (a decision, a worked example, or an operational trade-off) and **research notes** (a reproduction, a proposed test, or an evidence update). Say which of those a post is. Keep Industry and Research represented over consecutive weeks.
- For each post, use a descriptive title and a short answer at the top. State the evidence, the comparison or setup that makes it interpretable, and the main limitation. Link to at least one relevant portfolio case, study, or companion article when the relationship is useful to a reader.
- Use social posts as selective distribution: share one useful finding with a link to the original; do not merely post announcements or duplicate complete articles on multiple platforms. Track search impressions and clicks separately from referred visits; missing access or data is **unknown**, not zero.
- Keep unpublished copy out of this public repository. Confirm publication approval and the date before making the draft public, then verify the live URL, author, canonical, RSS, and sitemap after deployment. The external writing refresh imports material already published elsewhere; it does not publish native blog posts.
