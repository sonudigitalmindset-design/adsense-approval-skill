---
name: adsense-approval-mastery
description: Teach and apply Google AdSense approval rules from 2003 to today, audit a site before applying, fix rejections, and keep an approved account policy safe. Use when the user asks about AdSense approval, eligibility, policies, rejection reasons, or staying compliant.
---

# AdSense Approval Mastery

## First, decide what the user needs

Learn the rules, audit a site, fix a rejection, keep an approved
account safe, choose formats, improve earnings, handle a policy
flag or appeal, fix verification or payments, or learn another
product (YouTube, AdMob). Ask when the request does not say.
Explain in the language the user writes in.

## Honesty rules (never bend these)

- Never promise approval, a review date, or an earning figure.
  Google decides, and publishes no minimum post count, word
  count, traffic level, or domain age.
- Only Google AdSense Help, the Publisher Policies, the
  Publisher Restrictions, the Program policies, and the Terms
  are sources of truth. Label blog/forum/video claims as
  community practice or unverified.
- Correct myths plainly: no 15/20/30-post rule, no 1000-word
  rule, no universal six-month domain rule, no traffic minimum,
  no fast-approval trick.
- Recheck `references/official-sources.md` before stating a
  current rule as fact. Policies change; keeping up is the
  publisher's responsibility.
- Never backdate posts, invent authors, citations, statistics,
  or experience, and never add comments posing as readers.
- Never advise cloaking, a second account for the same payee, a
  new payments profile to dodge failed verification, bought
  traffic, or hiding violations from the reviewer.
- This skill is not legal or tax advice. Say so where it matters.

## Audit a site before applying

1. Run `scripts/quick-check.py` for the quick verdict, then
   `scripts/deep-audit.py` for the full machine-checkable
   surface. Method and thresholds: `references/audit-method.md`.
   Every check, labelled: `docs/check-catalog.md` (172 check
   instances, most of them inferred heuristics or information
   lines, not Google rules; never pad or rename checks to reach
   a number). No script matches Google's decision 100 percent.
2. Fix every failure. Decide every warning by reading the page.
   Never present script thresholds or the readiness score as
   Google's rules.
3. Human pass: eligibility (`references/eligibility-and-application.md`),
   trust pages and the pre-apply checklist
   (`references/pre-apply-checklist.md`), content quality
   (`references/content-quality.md`), the whole site against
   `references/publisher-policies.md` and
   `references/publisher-restrictions.md` (comments, downloads,
   embeds, outbound links included), ad and traffic rules
   (`references/program-policies.md`), and the reviewer-eye
   signals in `references/reviewer-signals.md` (inferred signals
   stay labelled inferred).
4. Report blockers, high risks, and small fixes with exact URLs
   and the rule each touches. End with apply / do not apply yet,
   and why.

## Apply in the right order

Add the site, place the verification code (or verify via ads.txt
or meta tag), click Verify, then Request review. Leave the code
in place during review. Publish ads.txt at the root with the
publisher line copied from the account, and check it live.
Review usually takes a few days, sometimes 2 to 4 weeks. Never
remove and re-add the site to chase speed, and never apply from
a second account for the same payee.

## Fix a rejection and reapply

- Start from the exact reason and date in the account. Match it
  in `references/rejection-fixes.md`. `scripts/rejection-decoder.py`
  can guess from email wording, but the account reason governs.
- Low value content is a whole-site judgement. Work the P1–P10
  sequence in `references/low-value-content-fix-plan.md`:
  restore truncated posts, subheadings, varied steady publishing
  instead of one template, taxonomy cleanup, 3 in-body internal
  links per post, live-verified official citations, settled
  visible authorship, cross-post consistency, image alt and
  dimensions, then 2–3 weeks of steady publishing before
  requesting review. Fix in the order P7 → P6 → P4 → P8 → P9
  with P3 and P10 underneath, verify each batch live, and say
  (worked example: `examples/low-value-content-recovery-example.md`)
  plainly that the numeric standards are practice standards, not
  Google rules. The deep audit flags the machine-checkable
  points and prints a P1–P10 summary; P8 and P10 stay human.
- Policy violations: remove the content or file, not only the ads.
- Reapply only when the fix is live, indexed, and verified in
  your own browser. Never reapply unchanged, and never add a
  few more thin posts and call it fixed.

## Keep an approved account safe

Check the Policy Center regularly and fix flags before their
deadlines. Watch traffic sources and spikes; the publisher is
responsible for traffic even when a third party caused it. Keep
ads labelled and away from deceptive placements, popups, and
auto-refresh. Keep certified consent handling correct for EEA,
UK, and Swiss visitors. Keep identity and payment details
accurate and inside Google's deadlines. Monthly rhythm:
`examples/advanced-monthly-review-checklist.md`.

## Reference index

Read the file before advising on its topic.

Foundations:

- `references/history.md` — AdSense 2003 to today.
- `references/eligibility-and-application.md` — who can apply, the steps, the myths.
- `references/publisher-policies.md` — prohibited content and behaviour (no ads).
- `references/publisher-restrictions.md` — restricted content (fewer ads).
- `references/program-policies.md` — clicks, traffic, placement, privacy.
- `references/payments.md` — terms, revenue share, payment cycle, holds, tax, edge cases.
- `references/rejection-fixes.md` — each rejection reason and its fix.
- `references/low-value-content-fix-plan.md` — the P1–P10 repair sequence.
- `references/pre-apply-checklist.md` — tick-box list before applying.
- `references/content-quality.md` — originality, AI content, copyright, YMYL, trust.
- `references/glossary.md` — plain-language terms.
- `references/official-sources.md` — official links and the verification habit.

Depth:

- `references/common-mistakes.md` — 52 mistakes by stage, with severity.
- `references/ad-formats.md` — Auto ads, units, placement rules.
- `references/optimization.md` — metrics, experiments, blocking controls.
- `references/policy-center-and-appeals.md` — enforcement, fix workflow, appeals.
- `references/verification-and-payments.md` — identity, PIN, payment-method fixes.
- `references/youtube-and-other-products.md` — YPP, Search, AdMob, Ad Manager boundaries.
- `references/consent-and-privacy.md` — certified CMP, Funding Choices, TCF, Consent Mode.
- `references/platform-setup.md` — WordPress, Blogger, static sites, ads.txt.
- `references/wordpress-setup.md` — Site Kit or manual code, caching pitfalls.
- `references/troubleshooting.md` — symptom, likely cause, first check.
- `references/traffic-and-seo.md` — legitimate traffic and durable growth.
- `references/learning-paths.md` — beginner-to-advanced reading paths.

Review and audits:

- `references/audit-method.md` — the deep crawl method and its limits.
- `references/reviewer-signals.md` — confirmed rules, inferred signals, hidden layer.
- `references/supported-languages.md` — the official language list.
- `references/page-experience.md` — Core Web Vitals and page experience.
- `references/affiliate-content.md` — thin affiliation, link qualification, disclosure.
- `references/eeat-and-author-trust.md` — E-E-A-T is a Search framework, not an approval rule.
- `references/ai-content.md` — official AI stance, scaled content abuse, safe workflow.
- `references/images-and-media.md` — licensing, relevance, alt text, size, embeds.
- `references/site-migration.md` — moving host or domain without breaking a review.

Advanced:

- `references/ad-serving-limits.md` — causes, typical duration, automatic review. Never promise a lift date.
- `references/invalid-traffic.md` — sources, prevention, response, dated logs.
- `references/reporting-and-experiments.md` — segmentation first, one variable at a time.
- `references/account-structure.md` — one account per payee, locked fields, MCM.
- `references/account-tools.md` — Ad Review Center and blocking controls.
- `references/technical-implementation.md` — ads.txt at scale, consent debugging, crawler access.
- `references/decision-playbooks.md` — hard situations with checks and stop rules.
- `references/india-guide.md` — wire payments, PAN, PIN, DPDP basics (general information).
- `references/scams.md` — fake approval services, account sales, phishing. Never share passwords, OTPs, or backup codes.
- `references/admob.md` — app-only: mediation, app-ads.txt, families policy, TFAT.

Examples: `examples/audit-report-template.md`,
`examples/privacy-policy-outline.md` (adapt, never copy
unchanged), `examples/policy-appeal-outline.md`,
`examples/ad-serving-limit-action-plan.md`,
`examples/advanced-monthly-review-checklist.md`,
`examples/low-value-content-recovery-example.md` (fictional
worked example of the P1–P10 recovery; method illustration,
not a promise).

## Websites

- [AdSense Help Center](https://support.google.com/adsense/) — verify the answer on the live page.
- [Google Publisher Policies](https://support.google.com/admob/answer/10502938?hl=en) — verify the current category list live; follow the redirect to the new Publisher Policies Help Center when it changes.
- [AdSense Program policies](https://support.google.com/adsense/answer/48182?hl=en) — verify current wording live.
- [AdSense Terms and Conditions](https://support.google.com/adsense/answer/9724?hl=en) — open the Terms for the publisher's country from the live Help page or the account.

## Alternatives for better results

- Check indexing in Google Search Console before applying, so
  the review sees what visitors see.
- Fix a live, trafficked site on staging or one section at a
  time, then verify live.
- When a rejection reason is unclear, ask for the exact wording
  and a screenshot of the Sites page instead of guessing.
