# What reviewers look for

Google does not publish its full internal review checklist. Anyone
who claims to know every check Google runs is guessing. This file
separates three layers: what Google confirms in public, what
rejection patterns suggest reviewers weigh, and what stays hidden
inside Google. The middle layer is labelled INFERRED throughout.
An inferred signal must never be taught as a confirmed Google
rule, and no signal here guarantees approval or explains a
rejection on its own.

For what a script can check, flag, or never check, read
`../docs/check-catalog.md`. For the audit method, read
`audit-method.md`.

## Layer 1: what Google confirms in public

These come from official Help pages and policy documents. They
are rules, not guesses.

- The site must follow the Publisher Policies and the Publisher
  Restrictions. Prohibited content cannot be monetised at all.
  Restricted content can be monetised only with limited demand.
- The applicant must be 18 or older, or apply through a parent or
  guardian. The applicant must own or control the site and be
  able to edit its HTML.
- Content must be original and high quality. Google publishes no
  minimum post count, no minimum word count, no minimum traffic
  level, and no universal domain age rule. Any checklist that
  states one as a Google rule is inventing it.
- A site review usually takes a few days and sometimes takes two
  to four weeks.
- The review looks at the whole site, not a single page. One
  violating page can hold back an otherwise clean site.
- Identity verification, address verification by PIN, and payment
  details are checked inside the account, not on the public site.
- Consent rules apply to EEA, UK, and Swiss traffic: a certified
  consent platform and Consent Mode signals where required.

## Myths this file rejects

These circulate on blogs and videos. None is a published Google
rule, and none belongs in a fix plan as a target:

- "You need exactly 30 posts" (or 15, or 20). No post minimum is
  published. A thin site fails on value, not on count.
- "Your domain must be 6 months old." No universal domain-age
  rule is published. A new empty site fails on content.
- "Every post needs 1000 words." No word minimum is published. A
  short page that fully answers a narrow question can be fine; a
  long page of filler is still low value.
- "Traffic minimums." No traffic minimum is published for
  AdSense for Content. Bought traffic is a violation, not a
  shortcut.
- "A script or service can clone the review 100 percent." The
  decision includes human judgement and account-side signals no
  crawler can see.

## Layer 2: signals rejection patterns suggest

A reviewer forms an impression of the whole site in minutes: is
this a real project run by a real person, does it serve readers,
and is it finished enough to carry ads. The signals below shape
that impression. Treat each as a risk to remove, never as a
guaranteed cause of rejection. Removing a weak signal never
hurts a good site.

### Identity and trust

INFERRED: a visible human behind the site.

- A named author with a short bio on posts, and an author archive
  page that lists their work.
- An About page that tells a specific story with real detail, not
  generic mission statements.
- A Contact page with a working form, and ideally an email
  address a reader can write to.
- Links to social profiles that are active and match the site's
  name and topic.
- A Privacy page long enough to describe actual data handling,
  not three copied sentences.
- Consistent naming across the site, the author pages, and the
  social profiles.

The script checks About depth, Contact form presence, email
links, social links, and thin trust pages. A human must judge
whether the identity feels real.

### Content depth

INFERRED: content that shows experience and effort.

- Posts with first-hand detail: numbers from the author's own
  tracking, photos from their own camera, mistakes they made,
  results over time.
- Posts that answer the question fully instead of repeating the
  question in different words.
- Internal links between related posts, showing one body of work
  rather than disconnected pages.
- Updated dates on posts that change over time.
- Comments or other reader interaction, showing real visitors
  rather than an empty shell.
- Per-screen inventory judgement. INFERRED from two 2026 case
  audits, applied to the Inventory value policy in
  `publisher-policies.md`. The SlayerLegendWiki audit (26 August
  2026, after two low value content rejections) and the CalcFuel
  remediation spec (21 August 2026) both report that the verdict
  appears to judge screens individually: one strong guide does
  not offset many empty-looking screens, and a navigation-only
  homepage carrying an ad unit was the clearest single violation
  found. The policy page itself does not state a per-screen
  rule, so this reading stays INFERRED. The practical fix is the
  same either way: every screen that will carry ads needs
  publisher content as its focal point, including hub, archive,
  and tool pages. Sources: SlayerLegendWiki AdSense acceptance
  plan (GitHub, 26 August 2026) and CalcFuel AdSense remediation
  spec (GitHub, 21 August 2026), read 18 November 2026. Policy
  text: Publisher Policies Help, answer 11112688, read via
  official search result 18 November 2026.

The script checks article word counts, near-duplicate text,
related-content markers, updated markers, comment markers,
internal link depth, and orphan pages. A human must judge
whether the content shows real experience.

### Freshness and activity

INFERRED: a site that is alive and maintained.

- New content at a steady rhythm, not a burst of posts in one
  week followed by silence.
- A sitemap whose newest dates are recent, and whose oldest
  dates show history rather than a site built yesterday.
- A footer copyright year that matches the current year.
- No stale banners, expired offers, or dead seasonal content on
  the homepage.

The script checks sitemap lastmod freshness and span, current
year on the homepage, and homepage content links. A human must
judge whether the rhythm looks natural.

### Navigation and completeness

INFERRED: a finished site with no dead ends.

- Every sitemap page reachable through menus, archives, or
  related links. Orphan pages suggest assembly for approval
  rather than building for readers.
- No empty categories, no empty tags, and no archive pages that
  list nothing.
- A working site search, a footer with trust links on every
  template, and a navigation menu that covers the site's
  sections.
- No placeholder text, no demo content, and no pages that say
  under construction.

The script checks orphan pages, sitemap coverage, thin archives,
homepage structure, trust links per page, and placeholder
strings. A human must walk the site as a stranger and confirm
every path works.

### Technical quality

INFERRED: a site that loads well and respects the reader.

- Fast pages with images sized for the web. Very heavy images
  slow every visit.
- A mobile layout that works, with a viewport tag and no
  horizontal scrolling.
- No homepage noindex, no accidental noindex on important pages,
  and no robots.txt block on the AdSense crawler.
- HTTPS everywhere with no mixed content, one canonical host, and
  clean redirects.
- A favicon, a language attribute, and share previews that render
  correctly.
- What the crawler sees. INFERRED. A JavaScript-rendered site can
  look complete in a browser while serving an empty shell to a
  crawler. The SlayerLegendWiki audit (26 August 2026) found
  every route returning HTTP 200 with an empty body when fetched
  with a Googlebot user agent, which read as site-wide screens
  without publisher content. Fetch key pages with curl using a
  crawler user agent and confirm article text is present in the
  raw HTML. The deep audit script fetches raw HTML without
  running JavaScript, so its word counts reflect the crawler
  view, not the rendered view. Source: SlayerLegendWiki AdSense
  acceptance plan (GitHub, 26 August 2026), read 18 November
  2026.

The script checks homepage timing, image file sizes, viewport,
noindex flags, robots.txt depth, mixed content, host
consistency, favicon, language, and Open Graph tags. A human
must open the site on a phone and read it.

### Monetisation hygiene

INFERRED: a site built for readers first, ads second.

- No ad code before approval, and no competing ad networks
  stacked on the same page.
- Ad slots that leave the content dominant. A page that is
  mostly ad units reads as built for clicks.
- Sponsored and affiliate links marked and disclosed, with
  disclosure visible on the page itself.
- An ads.txt file with only the account's own line and resellers
  actually used, not a copied block of dozens of lines.
- No popup that covers the content on arrival, and no
  interstitial that blocks reading.

The script checks ad slot counts, ad code markers, sponsored
link counts, ads.txt line validation and RESELLER counts, and
popup markers. A human must read the page and judge the balance.

## Layer 3: what stays hidden

These checks exist inside Google and cannot be observed,
reproduced, or audited from outside the account.

- Account history. Previous applications, warnings, limits, and
  closures on the same account and on associated accounts,
  devices, and payment details.
- Traffic quality scoring. How Google scores the genuineness of
  the site's visitors, and which sources it distrusts. Sudden
  spikes, bought sources, and behaviour that does not look like
  reading all live here.
- Reviewer judgement. The final call weighs the whole site in
  context. Two reviewers can weigh the same site differently.
- Policy interpretation updates. Enforcement emphasis shifts
  over time, and the current emphasis is not published in
  advance. Keyword lists cannot judge whether health claims,
  financial advice, or adult-adjacent content crosses a line; a
  human reads the page in full.
- Association signals. Links between the applicant and other
  accounts, sites, or payment profiles that Google treats as
  related, including a domain with a history the applicant does
  not know about.

No tool, checklist, or consultant can check Layer 3. Any service
that promises otherwise is selling confidence it cannot deliver.

## How to use this file before applying

- Fix every Layer 1 failure. These are real rules.
- Remove every Layer 2 risk you can find. Read the site as a
  stranger who has never seen it and who is paid to be
  suspicious. Treat each signal as a risk to remove, not a rule
  to game: adding a fake author bio or fake social links creates
  a new trust problem instead of solving one.
- Answer the Layer 3 questions honestly. If the account has
  history, or the traffic has a doubtful source, no site polish
  removes that risk. Fix the underlying problem first, or wait
  until the history is clean.
- Run the deep audit, fix the failures, read every flagged page
  in full, and complete the human checklist in
  `pre-apply-checklist.md`.
- Never present a clean script report as a promise of approval.
  The script checks the visible surface. The decision stays with
  Google.
