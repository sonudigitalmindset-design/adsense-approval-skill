# P1–P10: Low-Value Content Fix Plan

Use this plan after a "Low value content" rejection, or before a
first application on a site that shows the same weaknesses. It is
a field-tested fix sequence: each point names the defect, how to
detect it, the fix standard, and how to verify the fix live.

Status labels matter here. Google does not publish a post count,
a word count, an internal-link count, or a subheading rule. Every
numeric standard below (3 internal links, 4–5 subheadings, 5–15
word alt text) is a **practice standard** chosen so a fix run is
measurable and consistent. Teach them as working standards, never
as Google rules. The official layer underneath is unchanged:
original, helpful, people-first content, honest authorship, and
no scaled or deceptive content. Read
`references/07-rejection-reasons-and-fixes.md` for the rejection
itself and `references/09-content-quality-guide.md` for the
quality bar each repaired post must meet.

## Work method for all ten points

- Audit read-only first. Recount every defect from the full
  paginated list before planning batches, separating unique
  items from occurrences. Stale audit rows get verified live and
  dropped when the live page clears them.
- Write the per-post standard down before editing: heading
  range, exact internal-link count, citation rule, image alt
  rule, disclaimer rule. One standard for the whole run.
- Fix in batches grouped by defect class. Write progress to a
  report file after every post so an interrupted run resumes
  without loss.
- Verify every batch on the live site before starting the next:
  read the changed posts back, open the front end for
  layout-affecting changes, purge every cache layer before
  concluding a change is missing.
- Keep dates, authorship, and engagement honest. Never backdate
  a post, invent an author story or a citation, or add comments
  that pose as readers. History that looks templated is fixed by
  future varied publishing (P3, P10), never by rewriting dates.
- Back up the fixed site after the fixes land, and verify the
  backup opens before calling the run done.

`scripts/deep_audit.py` flags the machine-checkable half of this
plan (P1, P2, P5, P6, P7, P9 per page; P3 and P4 across pages)
and prints a P1–P10 summary. P8 and P10 stay human and process
checks.

## P1 — Restore truncated or incomplete posts

Defect: posts that end mid-sentence, lose their ending to a bad
import, or publish as stubs. A reviewer reads them as unfinished
work.

Detect: read the last paragraph of every post; the audit flags
article text that ends without sentence punctuation. Compare
word counts against the site's own median.

Fix: restore the missing ending from drafts or backups where
they exist; otherwise finish the post properly or merge it into
a stronger post and redirect. Never pad with filler to reach a
length.

Verify: the post ends with a complete closing section and reads
as finished start to finish.

## P2 — Subheadings on long posts

Defect: long posts with zero subheadings. A wall of text reads
as unedited and is hard to scan, which works against the
helpful-content judgement.

Detect: posts over roughly 400 words with no H2.

Fix standard: 4–5 H2 subheadings placed on real paragraph
breaks, each naming what its section actually covers. Do not
split paragraphs mid-thought to manufacture headings, and do
not demote the post title into a second H1 inside the body.

Verify: heading outline reads as a truthful table of contents
for the post.

## P3 — Break the repetitive template

Defect: most posts share one title formula and one structure
(for example 31 of 49 titles opening "How to…", or dozens of
posts published inside one hour with near-identical lengths).
Scaled, templated output is exactly what the low-value judgement
targets.

Detect: title-opening concentration across article pages (the
audit warns at 40% sharing one two-word opening), publish-date
bursts, and word-count sameness.

Fix: history cannot be edited into variety. From the fix date
forward, publish varied formats on a steady schedule — guides,
comparisons, explainers, tutorials, personal tests — rotating
categories and lengths (for example 800–1,600 words by format).
Two to three posts a week beats a burst. Never backdate to fake
a publishing history; backdating is a flag risk, not a fix.

Verify: the newest ten posts visibly differ in format, length,
and opening, and the schedule holds for weeks, not days.

## P4 — Split mega-categories, merge single-use tags

Defect: one category holding most of the site, hundreds of tags
used once, empty categories and tags in menus and sitemaps.
Taxonomy sprawl makes a site look machine-generated and wastes
crawl on thin archive pages.

Detect: category post counts, single-use tag counts from a CMS
export, empty terms. The audit reports category and tag archive
counts in the sitemap as the crawl-visible half.

Fix standard: split a mega-category into named subcategories a
reader would recognise (5–7 is typical), reassign each post to
exactly one best category, write a real description for every
kept category, merge single-use tags into kept topics, delete
empty terms, and set tag archives to noindex while keeping
category archives indexable. Redirect any removed category URL
that had traffic or links. Field example of scale: tag counts
of 326 → 36, 211 → 142, and 107 → 30 on three repaired sites.

Verify: archive counts match the plan, tag archives carry
noindex in live page source, and no post lost its category.

## P5 — In-body internal links

Defect: posts with zero internal links in the body. Orphaned
posts look unfinished and give a reviewer no path through the
site's own knowledge.

Detect: count unique internal links inside the article body
only — nav, footer, and related-post widgets do not count.

Fix standard: exactly 3 in-body internal links per post, woven
into sentences where the linked post genuinely continues the
topic, with descriptive anchor text. Link to the new slug after
any slug fix, and add a 301 for the old slug.

Verify: recount from the rendered page, not the editor, and
click one link per batch to confirm targets resolve.

## P6 — Source citations on claim-making posts

Defect: posts that state rules, thresholds, fees, dates, or
health and money claims with no source. Unsupported claims are
a trust failure even when they happen to be right.

Detect: list every factual claim that needs a source; the audit
flags article pages with no external links at all as the first
pass.

Fix standard: cite the official source that actually states
the claim (Google Help, the regulator, the standards body),
opened and verified live during the fix run, linked in a short
Sources list. When no official page supports the claim, soften
it to general guidance or remove it, and record the exact
wording change. Never invent a statistic, a study, or a URL.
A citation that does not support its sentence is worse than
none.

Verify: every citation opens, loads, and states the claim it is
attached to.

## P7 — Settle authorship and show the author

Defect: posts with no byline, a default "admin" author, or an
About page that never says who writes the site. Anonymous
content fails the trust side of the review.

Detect: byline presence on article pages, author archive
existence, About page wording.

Fix standard: one settled author identity per site — a real
person where there is one, an honest team byline ("RG Connect
Global Team" style) where there is not. Never fabricate a
person, a photo, or a biography. Show the byline on posts, an
author box with a truthful short bio, an author archive, and an
About section naming who writes the site. Clean the author
slug and 301 the old one.

Verify: byline, box, archive, and About all agree on the same
identity.

## P8 — Fix figure and claim inconsistencies

Defect: the same fact stated differently across posts — a
journey that is 4 months in one title and 5 in the body, two
different prices for one purchase, guidance that says "a dozen
posts" in one guide and "15–20" in another, example characters
whose names and trades drift between posts. Inconsistency reads
as fabrication.

Detect: human cross-reading. Extract every number, name, date,
and recommendation that repeats across posts and compare.
No script can settle this point.

Fix standard: adopt one canonical version of each fact (the
true one where the publisher knows it), align every occurrence,
and label invented example people as examples ("Take an
example: …") with one name per scenario. Where a site's own
guidance gives a target, say plainly that it is the site's
suggested target, not a Google rule. Record each before/after
pair. Scene details the author cannot confirm get flagged for
the author's own check rather than silently kept.

Verify: search the site for the old figure and the old name;
zero hits outside deliberate historical mentions.

## P9 — Image alt text, titles, and dimensions

Defect: images with empty alt text, keyword-stuffed or
file-name alt text, missing width/height (layout shift), and
broken image URLs. Media hygiene is visible in seconds to a
reviewer and to accessibility tools.

Detect: per-image alt presence, alt length, dimensions, and
live load of every src. The audit flags all four.

Fix standard: descriptive alt text of 5–15 words that says what
the image shows, set on both the image block and the media
attachment; width/height from the actual file size; repair or
replace broken srcs with a correct image whose alt matches what
it shows (a caption about router lights over a workshop photo
is a P8 failure wearing a P9 costume). Fix the site icon and
logo alt too. Beware editor "attempt recovery" prompts that
strip hand-added dimensions — verify on the live page instead.

Verify: every image loads live with alt and dimensions in the
rendered HTML.

## P10 — Wait for steady publishing before review

Defect: requesting review the day the fixes land. The reviewer
sees a site whose good state is hours old and whose history
still shows the old pattern.

Fix standard: after P1–P9 land, publish steadily in varied
formats for 2–3 weeks, confirm the fixed pages are indexed,
publish ads.txt with the account's publisher line, and only
then request review or apply. For a rejected site, record what
changed and when, so the next review starts from facts. Rapid
resubmission with no real change extends the rejection loop.

Verify: Search Console shows the fixed URLs indexed, the
newest posts span weeks, and every P1–P9 count above still
passes on a fresh audit run.

## Fix order that works

P7 → P6 → P4 → P8 → P9 → P3+P10. Authorship first because it
touches templates; citations before taxonomy because claim
edits change text other passes then link from; consistency
before images because image swaps follow corrected captions;
steady publishing runs underneath everything from day one.
