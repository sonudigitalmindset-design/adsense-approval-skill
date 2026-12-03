# Check catalog

Every check in `scripts/deep-audit.py` and
`scripts/quick-check.py`, enumerated from the code, with the
status label of each check and a one-line description of what
it measures. This catalog matches the scripts as of version
2.3.0, 3 December 2026. In 2.3.0 the deep audit gained
a dead-sitemap-URL check and an og:image count. If a listed check is not in the
code, it does not belong here. If the code gains a check,
this catalog must gain it too.

## How the count works

One check means one decision point in the code that produces
its own verdict line, its own information line, or its own
per-page flag type. Where one code block emits ok, warn, and
fail variants of the same decision, it counts once. Where a
loop emits one verdict line per item, each item counts
separately, because each produces its own line in the
report. The per-page line mark (FAIL, WARN, or OK) is
derived from the flags and is not a separate check. The
readiness score and the verdict line are computed from
check outcomes and are not checks. The JSON report mirrors
check outcomes and adds no new checks.
`scripts/rejection-decoder.py` is not an audit checker. It
matches keywords to `references/rejection-fixes.md`
and is excluded from this catalog.

## Totals

- `scripts/deep-audit.py`: 61 report checks, 43 information
  lines, 39 per-page flag types. Total 143.
- `scripts/quick-check.py`: 28 report checks, 1 information
  line. Total 29.
- Combined total: 172 check instances across both scripts.
- Status totals: 16 OFFICIAL, 23 REPORTED, 88 INFERRED,
  45 INFO.

Read the total honestly. It counts check instances, not
Google rules. `quick-check.py` repeats the quick subset of
the deep audit on purpose, so unique signals are fewer
than 172. Most checks are INFERRED practice heuristics or
INFO lines. Only 16 mirror a published Google rule. No
count of checks, however large, matches Google's decision,
because the decision includes judgement, account history,
and traffic quality that no crawler can see. Do not pad,
split, or rename checks to reach any target number.

## Status labels

- OFFICIAL: the check mirrors a rule or directive stated
  on a live Google Help, Search Central, or Publisher
  Policies page, or the ads.txt specification Google
  documents. The source page is listed in
  `references/official-sources.md`.
- REPORTED: the check mirrors a rejection-reason category
  or a pattern widely reported by publishers. See
  `references/rejection-fixes.md`.
- INFERRED: a practice heuristic built by this skill. It
  is a tripwire for human attention, never a Google rule.
  Thresholds in these checks are the skill's own.
- INFO: the script reports the fact without judging it.
  Information lines never affect the readiness score.

## deep-audit.py: report checks, site level

In code order. Each item is one decision point.

1. [INFERRED] HTTPS scheme: the input URL uses HTTPS, else
   a fail.
2. [REPORTED] Homepage returns 200: the homepage must
   answer HTTP 200, else a fail and the run stops. Mirrors
   the site down or unavailable rejection category.
3. [INFERRED] Homepage slow: a homepage fetch over 3
   seconds warns as a user experience signal.
4. [INFO] HSTS header: an ok when the HSTS header is
   present, information only when absent. Never affects
   the score.
5. [OFFICIAL] Homepage X-Robots-Tag noindex: a fail when
   the homepage response header carries noindex, because a
   noindexed homepage cannot be reviewed or ranked.
6. [INFERRED] HTTP to HTTPS redirect: the HTTP version
   must redirect to HTTPS, else a warn, with an
   information line when the behaviour is unclear.
7. [INFERRED] Alternate host redirect: the www or bare
   alternate host must redirect to the canonical host,
   else a warn.
8. [OFFICIAL] robots.txt root block: a fail when
   robots.txt disallows all crawling, because the crawler
   cannot review a fully blocked site.
9. [OFFICIAL] Mediapartners-Google block: a fail when
   robots.txt blocks the AdSense crawler at the root.
10. [INFERRED] robots.txt names a sitemap: a warn when no
    Sitemap line is present.
11. [INFERRED] robots.txt reachable: a warn when
    robots.txt returns 404 or cannot be verified.
12. [OFFICIAL] ads.txt Google line: the Google line must
    be well formed with a 16-digit publisher ID, a DIRECT
    relationship, and the certification ID. Multiple IDs,
    malformed lines, and missing lines warn.
13. [INFERRED] Nonsense URL 404: a nonsense URL must
    return 404, not a soft 200.
14. [REPORTED] Trust page About: the page must exist at a
    common slug, else a fail.
15. [REPORTED] Trust page Contact: the page must exist at
    a common slug, else a fail.
16. [REPORTED] Trust page Privacy: the page must exist at
    a common slug, else a fail.
17. [REPORTED] Trust page Terms: the page must exist at a
    common slug, else a warn.
18. [REPORTED] Trust page Disclaimer: the page must exist
    at a common slug, else a warn.
19. [OFFICIAL] Privacy mentions cookies: a warn when the
    Privacy page does not mention cookies.
20. [OFFICIAL] Privacy mentions Google: a warn when the
    Privacy page does not mention Google.
21. [OFFICIAL] Privacy mentions advertising: a warn when
    the Privacy page does not mention advertising.
22. [OFFICIAL] Privacy mentions third parties: a warn when
    the Privacy page does not mention third parties.
23. [OFFICIAL] Privacy mentions opt-out or Ads Settings: a
    warn when the Privacy page mentions neither.
24. [INFERRED] About page depth: a warn when the About
    page has under 100 words of page text.
25. [OFFICIAL] Consent platform markers: a warn when no
    consent platform marker is found on the homepage,
    because consent handling is required for EEA, UK, and
    Swiss traffic.
26. [INFERRED] Sitemap found: a warn when no common
    sitemap URL returns URLs, in which case only the
    homepage is checked.
27. [INFERRED] Sitemap files unreadable: a warn when a
    sitemap file cannot be read after retries, so the
    crawl may be incomplete.
28. [INFERRED] Sitemap lastmod stale: a warn when the
    newest lastmod is over 90 days old.

## deep-audit.py: report checks, cross-page

In code order. Each item is one decision point.

29. [REPORTED] Failed sitemap URLs: a fail when any
    crawled sitemap URL does not return a readable 200
    page.
30. [INFERRED] Duplicate titles: a warn when the same
    title appears on more than one page.
31. [INFERRED] Duplicate descriptions: a warn when the
    same meta description appears on more than one page.
32. [INFERRED] Thin pages: a warn for pages under 200
    words, as a thin-content risk for human judgement.
33. [INFERRED] No H1: a fail for pages with no H1.
34. [INFERRED] Multiple H1s: a warn for pages with more
    than one H1.
35. [INFERRED] Images missing alt text: a warn with the
    site-wide total.
36. [INFERRED] Meta noindex pages: a warn listing crawled
    pages that carry meta noindex.
37. [INFERRED] Header noindex pages: a warn listing
    crawled pages that carry noindex through the
    X-Robots-Tag header.
38. [INFERRED] Affiliate links without disclosure: a warn
    for pages with affiliate links and no disclosure
    wording, labelled a practice heuristic.
39. [INFERRED] No html lang: a warn for pages with no lang
    attribute.
40. [INFERRED] No canonical: a warn for pages with no
    canonical link.
41. [INFERRED] No og:image: a warn for pages with no
    og:image, as a share preview signal.
42. [INFERRED] No trust-page links: a warn for pages that
    link to no trust page.
43. [INFERRED] Sitemap redirects: a warn listing sitemap
    URLs whose final URL differs. Added in v1.11.0.
44. [INFERRED] Robots-blocked sitemap URLs: a warn
    listing sitemap URLs matching a Disallow rule for
    User-agent star, using an approximate parse. Added in
    v1.11.0.
45. [INFERRED] Noindex in sitemap: a warn listing
    noindexed pages still listed in the sitemap. Added in
    v1.11.0.
46. [INFERRED] Dead sitemap URLs: a warn listing sitemap
    URLs that return an HTTP error (4xx or 5xx) when
    crawled. Added in v2.3.0.
47. [INFERRED] Duplicate H1 texts: a warn when the same
    H1 text repeats across pages.
48. [INFERRED] Shared canonical URLs: a warn when one
    canonical URL is shared by more than one page.
49. [INFERRED] Orphan pages: a warn for sitemap pages
    receiving no internal link from any crawled page.
50. [INFERRED] Thin archives: a warn for category or tag
    pages with under 50 article words.
51. [OFFICIAL] Homepage meta noindex: a fail when the
    homepage carries meta noindex.
52. [INFERRED] Thin trust pages: a warn for trust pages
    under 100 words.
53. [INFERRED] Navigation dead ends: a warn for crawled
    pages linking to no other internal page.
54. [INFERRED] Near-duplicate pairs: a warn for page pairs
    sharing over 75 percent article text by shingle
    similarity.
55. [REPORTED] Internal links broken: a fail listing
    verified internal links that do not return 200,
    capped at 250 by default.
56. [INFERRED] External links broken: a warn listing
    verified external links that look broken, capped at
    80 by default.
57. [INFERRED] Images broken: a warn listing verified
    same-origin images that do not load, capped at 100 by
    default.
58. [INFERRED] Images over 1 MB: a warn listing verified
    images larger than 1 MB.
59. [INFERRED] Canonical targets broken: a warn listing
    probed same-origin canonical targets that do not
    return 200, capped at 50. Added in v1.11.0.
60. [INFERRED] P3 title-template concentration: a warn
    when 40 percent or more of article titles share one
    two-word opening. Part of the P1–P10 fix plan in
    `references/low-value-content-fix-plan.md`.
    Added in v1.13.0.
61. [INFERRED] P4 tag sprawl: a warn when tag archives in
    the sitemap number at least the article pages found,
    the crawl-visible half of single-use tag sprawl.
    Added in v1.13.0.

## deep-audit.py: information lines

In code order. Each item reports a fact without judging
it. None of these affects the readiness score.

1. [INFO] Homepage fetch time and body size.
2. [INFO] X-Content-Type-Options header presence.
3. [INFO] Homepage Cache-Control header value or absence.
   Added in v1.11.0.
4. [INFO] Homepage CDN or cache header presence. Added in
   v1.11.0.
5. [INFO] Content-Security-Policy header presence. Added
   in v1.11.0.
6. [INFO] X-Frame-Options header presence. Added in
   v1.11.0.
7. [INFO] ads.txt RESELLER line count.
8. [INFO] RSS feed presence at /feed/.
9. [INFO] Archive pagination /page/2/ status.
10. [INFO] Contact page form presence.
11. [INFO] Ad code markers found on the homepage.
12. [INFO] Sitemap newest lastmod date and age.
13. [INFO] Sitemap oldest lastmod date.
14. [INFO] Sitemap content span in days.
15. [INFO] No sitemap update in over 30 days.
16. [INFO] Pages with under 200 article words.
17. [INFO] Pages with no H2 headings.
18. [INFO] Images with no width and height attributes.
19. [INFO] Structured data types found.
20. [INFO] Pages carrying ad code markers and total ad
    slots.
21. [INFO] Pages with popup or modal markers.
22. [INFO] Pages with no time element.
23. [INFO] Pages with no author or byline signal.
24. [INFO] Open Graph and Twitter completeness counts:
    pages missing og:title, og:description, og:image, or
    twitter:card. Added in v1.11.0; og:image count added
    in v2.3.0.
25. [INFO] Discovered internal URLs not in the sitemap.
26. [INFO] Total links carrying rel=sponsored.
27. [INFO] Median page length and shortest page.
28. [INFO] Homepage structure: navigation, footer, and
    site search.
29. [INFO] Homepage google-site-verification meta tag.
30. [INFO] Homepage content link count.
31. [INFO] Current year missing from homepage HTML.
32. [INFO] Pages with no favicon link.
33. [INFO] Links to social platforms.
34. [INFO] Contact page email link presence.
35. [INFO] Pages with comment form markers.
36. [INFO] Pages with related-content markers.
37. [INFO] Total links carrying rel=nofollow.
38. [INFO] Pages with updated or modified markers.
39. [INFO] Average internal outlinks per page.
40. [INFO] External links that could not be verified.
41. [INFO] Images that could not be verified.
42. [INFO] P4 taxonomy counts: category and tag archive
    counts in the sitemap against article pages found.
    Added in v1.13.0.
43. [INFO] P8 and P10 are human and process checks: a
    closing note in the P1–P10 summary naming the two
    fix-plan points no crawl can settle. The per-point
    flagged-page counts in that summary are derived from
    the per-page flags and are not separate checks.
    Added in v1.13.0.

## deep-audit.py: per-page flag types

In code order. Each item is one flag pattern appended to a
page record. A page line shows FAIL when its flags include
no title, no H1, a thin flag, or a placeholder flag, WARN
when it has any other flags, and OK when it has none.

1. [REPORTED] HTTP error: the page did not return 200.
2. [INFERRED] Redirects to: the final URL differs from
   the requested URL.
3. [INFERRED] No title.
4. [INFERRED] Title too short: under 10 characters.
5. [INFERRED] Title long: over 70 characters.
6. [INFERRED] Title repeats a word 4+ times: possible
   stuffing, read the title.
7. [INFERRED] No meta description.
8. [INFERRED] Description short: under 50 characters.
9. [INFERRED] Description long: over 160 characters.
10. [INFERRED] Description identical to title.
11. [INFERRED] No H1.
12. [INFERRED] Multiple H1s: the count is shown.
13. [INFERRED] Empty H1.
14. [INFERRED] Thin: under 200 words.
15. [INFERRED] Images without alt: the count is shown.
16. [INFERRED] Noindex: meta robots noindex on the page.
17. [INFERRED] X-Robots-Tag noindex header.
18. [INFERRED] No viewport.
19. [INFERRED] No html lang attribute.
20. [INFERRED] No charset meta.
21. [INFERRED] No og:image.
22. [INFERRED] No canonical.
23. [INFERRED] Mixed-content refs: on https pages, the
    count of http:// src or href values is shown.
24. [INFERRED] Ad slots: 6 or more slots, check
    ad-to-content balance.
25. [INFERRED] Popup or modal markers: the count is
    shown, review manually.
26. [INFERRED] No trust-page links on this page.
27. [REPORTED] Placeholder text: one of 7 demo strings
    found in page text.
28. [INFERRED] REVIEW phrase: one of 10 high-risk phrases
    found with word-boundary matching, read the page.
29. [INFERRED] REVIEW copyright signal: one of 5
    copyright-risk phrases found, read the page.
30. [INFERRED] Canonical points elsewhere: the canonical
    path differs from the final URL path.
31. [INFERRED] Affiliate links without disclosure
    wording.
32. [INFERRED] Affiliate links with no sponsored or
    nofollow qualification.
33. [INFERRED] P1 possible truncation: article text ends
    without sentence punctuation; read the ending. An
    article page here means 300+ content words and not a
    homepage or archive. Added in v1.13.0.
34. [INFERRED] P2 no H2 subheadings on a long article.
    Added in v1.13.0.
35. [INFERRED] P5 in-article internal links under 3: the
    count is shown; nav and footer links do not count.
    Added in v1.13.0.
36. [INFERRED] P6 no external citation links: review
    claims manually. Added in v1.13.0.
37. [INFERRED] P7 no author byline signal on an article
    page. Added in v1.13.0.
38. [INFERRED] P9 images without width/height: the count
    is shown. Added in v1.13.0.
39. [INFERRED] P9 images with very short or long alt
    text: alt outside 3–20 words; read them. Added in
    v1.13.0.

## quick-check.py: report checks

In code order. This script checks the homepage and a small
set of common URLs. It is the quick subset of the deep
audit, so most checks below repeat a deep audit check on
the homepage only.

1. [INFERRED] HTTPS scheme: a warn when the input URL is
   HTTP.
2. [REPORTED] Homepage returns 200: a fail and the run
   stops when the homepage does not answer 200.
3. [INFERRED] HTTP to HTTPS redirect: an ok when the HTTP
   version redirects, a warn when it serves content or
   cannot be verified.
4. [INFERRED] Homepage title: a warn when the homepage
   has no title text.
5. [INFERRED] Viewport: a warn when no viewport meta tag
   is found.
6. [OFFICIAL] Homepage noindex: a fail when the homepage
   carries meta noindex.
7. [INFERRED] HTML lang: a warn when no lang attribute is
   found.
8. [INFERRED] Favicon: a warn when no favicon link is
   found.
9. [REPORTED] Demo marker "lorem ipsum": a warn when
   found on the homepage.
10. [REPORTED] Demo marker "hello world": a warn when
    found on the homepage.
11. [REPORTED] Demo marker "sample page": a warn when
    found on the homepage.
12. [REPORTED] Demo marker "just another wordpress": a
    warn when found on the homepage.
13. [REPORTED] Demo marker "under construction": a warn
    when found on the homepage.
14. [REPORTED] Demo marker "coming soon": a warn when
    found on the homepage.
15. [REPORTED] Demo marker "default post": a warn when
    found on the homepage.
16. [OFFICIAL] Consent platform markers: a warn when no
    consent marker is found on the homepage.
17. [INFERRED] 404 behaviour: a warn when a nonsense URL
    does not return 404.
18. [OFFICIAL] robots.txt root block: a fail when
    robots.txt disallows all crawling.
19. [OFFICIAL] Mediapartners-Google block: a fail when
    robots.txt blocks the AdSense crawler.
20. [INFERRED] robots.txt names a sitemap: a warn when no
    Sitemap line is present.
21. [INFERRED] robots.txt reachable: a warn when
    robots.txt returns 404 or cannot be verified.
22. [INFERRED] Sitemap found: a warn when no common
    sitemap URL returns 200.
23. [OFFICIAL] ads.txt Google line: the Google line must
    be well formed with a 16-digit publisher ID, a DIRECT
    relationship, and the certification ID.
24. [REPORTED] Trust page About: the page must exist at a
    common slug, else a fail.
25. [REPORTED] Trust page Contact: the page must exist at
    a common slug, else a fail.
26. [REPORTED] Trust page Privacy: the page must exist at
    a common slug, else a fail.
27. [REPORTED] Trust page Terms: the page must exist at a
    common slug, else a warn.
28. [REPORTED] Trust page Disclaimer: the page must exist
    at a common slug, else a warn.

## quick-check.py: information lines

1. [INFO] Homepage visible word count, rough count.

## What the scripts can only flag

The script finds these. Only a human reading the page can
judge them.

- Whether flagged review phrases are violations or
  legitimate discussion. A fitness article that mentions
  a drug name in a warning is not the same as a page
  selling it.
- Whether near-duplicate pages are true duplicates or
  shared template text around different content.
- Whether popup and modal markers are harmful
  interstitials or harmless newsletter boxes.
- Whether ad density harms the reader on a specific page.
  The slot count is a number. The experience is a judgement.
- Whether thin pages are genuinely low value or short
  pages that fully answer a narrow question.
- Whether images without alt text are decorative or
  meaningful.
- Whether external links are trustworthy. A link that
  returns 200 can still point at a violating page.
- Whether the Privacy disclosure wording is accurate for
  the site's actual data handling. Keyword presence is
  not legal accuracy.
- Whether affiliate disclosure wording is visible to a
  reader. The script finds the words. Only a human can
  judge whether the disclosure sits near the top of the
  page or is buried where nobody reads it.
- Whether affiliate links are qualified with sponsored
  or nofollow. The script flags pages with neither.
  A human confirms each paid link carries the right
  value.
- Whether a navigation dead end page is a real problem.
  The script flags pages with no internal outlinks. A
  landing page may be a dead end on purpose. A post
  with no related links is a missed chance for readers
  and crawlers.
- Whether the consent banner actually renders and works
  for a new visitor. A marker in HTML is not a working
  banner.
- Whether a robots.txt Disallow match is a real block or
  a parse approximation. The script parses only the
  User-agent star group. A human reads robots.txt to
  confirm before changing anything.
- Whether a redirecting sitemap URL should be updated to
  its final URL or the redirect is intentional, for
  example a short URL kept for sharing.

## What no script can check

These decide real reviews, and they live outside any
crawler's reach.

- Originality. Whether the content is genuinely written,
  tested, and owned, or copied, spun, or pasted from
  elsewhere. Plagiarism checking needs comparison against
  the web, and even then a human must judge the result.
- Content value. Whether a page fully answers its
  question, adds experience, and earns its place. Word
  count is not value.
- Policy interpretation. Whether content falls under a
  prohibited or restricted category in context. Keyword
  lists cannot read context.
- Traffic quality. Whether visitors are genuine, where
  they come from, and how they behave. Only Google's own
  systems and the publisher's analytics can show this.
- Account history. Previous applications, warnings,
  limits, and closures on the account and on associated
  accounts. A crawler sees a site, not an account.
- Identity and payment truth. Whether the payee is who
  the documents say, and whether the bank account matches.
  Verification happens inside Google's systems.
- Reviewer judgement. The final call is a human decision
  on the whole site, informed by all of the above. Two
  reviewers can weigh the same site differently, and no
  checklist removes that.

No tool can match Google's approval decision 100 percent,
because the decision includes all of the above. What a
tool can match is the checkable surface: every page,
every link, every tag, every file, and every measurable
signal a reviewer can see from outside the account. For
the three layers of the review itself, read
`references/reviewer-signals.md`.

## Keeping this catalog honest

- When a script gains, loses, or changes a check, update
  this catalog in the same release and record the change
  in `CHANGELOG.md`.
- When a label changes because a rule is verified on a
  live official page or proves unreliable, update the
  label and the source note here.
- Never count a check twice under two names. Never split
  one decision into several entries to raise the total.
  The total is whatever the code contains, no more.
- A high count is not a quality claim. A script with 172
  checks and a clean report can still face rejection for
  reasons no check can see.
