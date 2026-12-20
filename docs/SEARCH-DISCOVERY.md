# Portfolio discovery and measurement

Canonical portfolio: <https://ojaashampiholi.github.io/Portfolio_Ojaas_H/>  
Sitemap: <https://ojaashampiholi.github.io/Portfolio_Ojaas_H/sitemap.xml>

## Observed baseline: 20 December 2026

- Signed-out Google exact-name search: the portfolio was not on the first results page observed. This is not proof of exclusion from Google's index.
- The production homepage and main sections returned HTTP 200, allowed indexing and used self-referencing canonical URLs. The sitemap was accessible.
- Search Console storage/index status, Google-selected canonical, branded impressions and clicks have not been verified. They are unknown, not zero.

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
