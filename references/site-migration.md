# Moving a site: hosting, domain, and URL changes

Migrations break approvals in quiet ways. The site that
was reviewed is the site that must keep existing: same
URLs, same content, same trust pages, reachable the whole
time. This file covers moving host, changing domain, and
changing URL structure around an application or review.

## The first rule: do not migrate mid-review

Once a site is submitted, freeze it. Moving host, changing
the domain, or restructuring URLs while a review is open
means the reviewer may land on a half-moved site, a
staging copy, or a redirect chain. If a move is urgent
(hosting failure, suspension), finish the move completely,
verify the site live, let it be recrawled, and only then
apply or request review. A few days of patience is
cheaper than a rejection earned by downtime.

## Changing host, keeping the domain

The safe pattern:

1. Take a full backup (files and database) on the old
   host before touching anything.
2. Restore on the new host and test through a temporary
   address or hosts entry before switching DNS.
3. Keep every URL identical. A host move should be
   invisible to visitors and crawlers.
4. Preserve the records that are not the website: email
   (MX, SPF, DKIM), verification TXT records, and the
   TLS certificate. Losing MX records during a "website
   move" is a classic self-inflicted outage.
5. Switch DNS, then verify in a real browser: homepage,
   a post, images, forms, HTTPS with a valid certificate,
   and no mixed-content warnings.
6. Take a fresh backup on the new host once verified.
   The pre-move backup is a safety net, not the archive.

Two staging traps cause most migration rejections:

- **Staging protections left on.** Staging copies are
  often set to noindex or a robots.txt that disallows
  everything. If those settings ride along to
  production, the site becomes invisible. Check the
  homepage for noindex and read robots.txt after every
  move.
- **Mixed content after HTTPS.** Old http:// image and
  script URLs inside posts survive the move. Browsers
  block or warn, pages look broken, and the deep audit
  flags http images on https pages. Fix the sources, not
  just the symptom.

## Changing the domain

A domain change is a bigger event than a host move:

- The new domain is a new site for review purposes. It
  needs its own verification, its own ads.txt, and its
  own review. Approval does not transfer by redirect.
- Redirect every old URL to its exact new counterpart
  with 301s, page by page — not everything to the new
  homepage. Keep the redirects for at least a year.
- Submit the new sitemap in Search Console, use the
  change-of-address tool where it applies, and wait for
  the new URLs to be indexed before applying. Applying
  while Google still shows the old domain mixes two
  sites into one review.
- Do not run the same content live on both domains
  without redirects; duplicate sites split signals and
  look careless.

## Changing URLs on the same domain

Slug cleanups and category restructures are sometimes
worth it, but each changed URL needs a 301 to its new
home, and internal links should point at the new URL
directly. Batch these changes before applying, not
during review, and re-check with the deep audit: it flags
sitemap URLs that redirect, sitemap URLs that return
errors, and internal links that no longer return 200.

## ads.txt and verification continuity

- ads.txt lives at the domain root. After any move, open
  `https://yourdomain/ads.txt` in a browser and confirm
  the publisher line is still served.
- If verification used the ads.txt or meta-tag method,
  confirm the code survived the move (theme changes
  often drop head snippets).
- If the domain changed, the old ads.txt does nothing
  for the new domain; publish a fresh one.

## A migration checklist before applying

1. Full backup taken before the move; fresh backup taken
   after verification.
2. Every old URL returns 200 or a single 301 to its new
   home. No redirect chains.
3. Homepage has no noindex; robots.txt allows crawling
   and names the sitemap.
4. Sitemap lists only live final URLs; submitted in
   Search Console; key pages indexed.
5. HTTPS valid everywhere; no mixed content.
6. Email records (MX/SPF/DKIM) intact if the domain's
   DNS moved.
7. ads.txt live at the root; verification code present.
8. Deep audit run after the move, blockers fixed, then
   the normal pre-apply checklist.
