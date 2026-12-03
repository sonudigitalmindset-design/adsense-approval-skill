# Contents

Every file in the skill, linked. Start with the guides
in `docs/`, then read the references in the order that
fits your situation.

[Back to the main page](../README.md)

## Guides

- [Installation](installation.md): Muse, Claude Code,
  compatible tools, and reading without installing.
- [Understanding AdSense approval](understanding.md):
  how the review works, in plain language.
- [How to use this skill](usage.md): workflows for a
  first site, a rejection, and an approved account.
- [Audit scripts](audit-scripts.md): the two checkers,
  their options, and how to read their reports.
- [Check catalog](check-catalog.md): every check in both
  scripts, with its status label, counted honestly.
- [FAQ](faq.md): short, honest answers.
- [Hinglish quick start](hinglish-quick-start.md):
  what the skill is and how to use it, in Roman Hinglish.
- [Staying updated](staying-updated.md): how to watch
  official channels and verify claimed changes.
- [Contributing](contributing.md): how to fix or extend
  the skill.

## The skill

- [`SKILL.md`](../SKILL.md): the skill itself: how to
  audit, apply, fix rejections, and stay compliant.
- [`skill.yaml`](../skill.yaml): Muse skill descriptor.

## References: foundations

- [`history.md`](../references/history.md):
  AdSense history, 2003 to today, confirmed vs reported.
- [`eligibility-and-application.md`](../references/eligibility-and-application.md):
  the 4 official checks, myths, and application steps.
- [`publisher-policies.md`](../references/publisher-policies.md):
  prohibited content and behaviour (no ads).
- [`publisher-restrictions.md`](../references/publisher-restrictions.md):
  restricted content (fewer ads).
- [`program-policies.md`](../references/program-policies.md):
  invalid traffic, clicks, traffic, placement, privacy.
- [`payments.md`](../references/payments.md):
  terms, revenue share, payment cycle, holds, tax forms,
  final payments, and edge cases.
- [`rejection-fixes.md`](../references/rejection-fixes.md):
  every common rejection reason and its fix plan.
- [`pre-apply-checklist.md`](../references/pre-apply-checklist.md):
  tick-box checklist before every application.
- [`content-quality.md`](../references/content-quality.md):
  originality, AI content, copyright, YMYL, trust.
- [`glossary.md`](../references/glossary.md):
  plain-language definitions with examples.
- [`official-sources.md`](../references/official-sources.md):
  every official link, with a verification habit.

## References: depth

- [`common-mistakes.md`](../references/common-mistakes.md):
  52 mistakes that get sites rejected or accounts closed.
- [`ad-formats.md`](../references/ad-formats.md):
  Auto ads, ad units, and placement rules.
- [`optimization.md`](../references/optimization.md):
  metrics, experiments, blocking controls, earnings levers.
- [`policy-center-and-appeals.md`](../references/policy-center-and-appeals.md):
  enforcement levels, fix workflow, invalid traffic appeal.
- [`verification-and-payments.md`](../references/verification-and-payments.md):
  identity, PIN, and payment-method troubleshooting.
- [`youtube-and-other-products.md`](../references/youtube-and-other-products.md):
  YPP, AdSense for Search, AdMob, Ad Manager.
- [`consent-and-privacy.md`](../references/consent-and-privacy.md):
  certified CMP, Funding Choices, TCF, Consent Mode.
- [`platform-setup.md`](../references/platform-setup.md):
  WordPress, Blogger, static sites, ads.txt, sellers.json.
- [`troubleshooting.md`](../references/troubleshooting.md):
  25 symptoms with likely cause and first check.
- [`traffic-and-seo.md`](../references/traffic-and-seo.md):
  legitimate traffic, Search Console, durable growth.
- [`learning-paths.md`](../references/learning-paths.md):
  zero-to-advanced reading paths with checks, plus FAQ.

## References: audits and reviewer signals

- [`audit-method.md`](../references/audit-method.md):
  deep crawl method and its limits.
- [`reviewer-signals.md`](../references/reviewer-signals.md):
  what Google confirms, what rejection patterns suggest
  (labelled inferred), and what stays hidden.
- [`supported-languages.md`](../references/supported-languages.md):
  the official supported language list and its footnotes.
- [`page-experience.md`](../references/page-experience.md):
  Core Web Vitals thresholds and the page experience questions.
- [`affiliate-content.md`](../references/affiliate-content.md):
  thin affiliation, link qualification, and disclosure.
- [`india-guide.md`](../references/india-guide.md):
  India payments, tax forms, PIN, and DPDP consent basics.
- [`wordpress-setup.md`](../references/wordpress-setup.md):
  Site Kit setup, manual placement, caching pitfalls.
- [`account-tools.md`](../references/account-tools.md):
  Ad Review Center, blocking controls, reports basics.
- [`eeat-and-author-trust.md`](../references/eeat-and-author-trust.md):
  E-E-A-T as a Search framework, author trust signals.
- [`ai-content.md`](../references/ai-content.md):
  official AI stance, scaled content abuse, safe workflow.
- [`scams.md`](../references/scams.md):
  fake approval services, account sales, phishing.
- [`admob.md`](../references/admob.md):
  AdMob setup, mediation, app-ads.txt, families policy.
- [`low-value-content-fix-plan.md`](../references/low-value-content-fix-plan.md):
  the P1–P10 fix sequence for low-value-content rejections,
  with detection, fix standards, and live verification.
- [`images-and-media.md`](../references/images-and-media.md):
  image licensing, relevance, alt text, size, and embeds.
- [`site-migration.md`](../references/site-migration.md):
  moving host or domain without breaking a review.

## References: advanced

- [`ad-serving-limits.md`](../references/ad-serving-limits.md):
  ad serving limits, limited ads, enforcement ladder.
- [`invalid-traffic.md`](../references/invalid-traffic.md):
  invalid traffic sources, prevention, signals, response.
- [`reporting-and-experiments.md`](../references/reporting-and-experiments.md):
  segmentation, experiments, blocking controls.
- [`account-structure.md`](../references/account-structure.md):
  one account rule, locked fields, multi-site, MCM.
- [`technical-implementation.md`](../references/technical-implementation.md):
  ads.txt at scale, sellers.json, consent debugging.
- [`decision-playbooks.md`](../references/decision-playbooks.md):
  ten hard situations with checks and stop rules.

## Scripts

- [`quick-check.py`](../scripts/quick-check.py): read-only
  readiness checker (Python standard library only).
- [`deep-audit.py`](../scripts/deep-audit.py): deep
  approval-clone crawler: every page, every small point.
  The work lives in the `deepaudit` package beside it
  (site, page, cross-page, and verification phases).

## Examples

- [`audit-report-template.md`](../examples/audit-report-template.md):
  report template for one site audit.
- [`privacy-policy-outline.md`](../examples/privacy-policy-outline.md):
  Privacy Policy structure with ad disclosure.
- [`policy-appeal-outline.md`](../examples/policy-appeal-outline.md):
  fact-based appeal structure for invalid traffic cases.
- [`ad-serving-limit-action-plan.md`](../examples/ad-serving-limit-action-plan.md):
  dated log and action plan for an ad serving limit.
- [`advanced-monthly-review-checklist.md`](../examples/advanced-monthly-review-checklist.md):
  monthly review for an approved account.
- [`low-value-content-recovery-example.md`](../examples/low-value-content-recovery-example.md):
  fictional worked example of the P1–P10 recovery, end to end.
