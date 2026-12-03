# Payments, tax, and the terms behind them

Most payment problems are verification problems in disguise. This
file covers the contract, how payment works, the holds that block
it, the tax forms that affect withholding, and the edge cases that
catch experienced publishers. For fixing identity, PIN, and
payment-method problems step by step, read
`verification-and-payments.md`.

This is general information, not legal or tax advice. The Terms in
the publisher's AdSense account, in the publisher's country
version, control. Figures labelled reported come from secondary
sources; the account's own shown figures always win. Recheck the
live Terms and Help pages before advising on any payment, hold, or
termination question.

## The contract in one paragraph

AdSense is a contract between the publisher and Google. The
publisher agrees to follow the Terms and Conditions, the Program
policies, and the Google Publisher Policies, to keep them current
as they change, and to accept that Google may disable ad serving
or terminate the account for violations. The publisher is paid a
share of advertising revenue under the revenue-share structure in
force, subject to verification, thresholds, and deductions for
invalid traffic.

## Key terms every publisher should understand

- **Eligibility and one account:** the applicant must be 18 or
  over and may hold one AdSense account per payee. Details must be
  accurate and kept current.
- **Policy compliance is ongoing:** approval is not a one-time
  pass. Policies apply for the whole life of the account, and
  Google may change them at any time.
- **Invalid traffic:** earnings from invalid traffic are deducted.
  Repeated or serious invalid traffic can lead to suspension or
  termination, and in termination cases the balance may be
  forfeited under the Terms. The exact forfeiture wording depends
  on the Terms version and the reason for termination. Do not
  quote a clause number from memory: read the live Terms.
- **Payment holds:** payments can be held while identity, address,
  tax, or policy checks are unresolved. A hold is not the same as
  a forfeiture, and the account's Payments section shows which
  checks are open.
- **Termination and final payment:** the Help Center describes a
  final-payment path for the portion of earnings not identified
  as invalid, after a hold period, in some termination cases.
  Whether it applies depends on the termination reason and the
  Terms version. Treat any claim about a specific case as
  unproven until the account notice and the live Terms are read
  together.
- **Appeals:** where an appeal route exists, it has a deadline and
  a limit on attempts. Read the notice in the account for the
  exact deadline. Do not submit repeated appeals with no new
  information.
- **Confidentiality of account data:** do not share publisher IDs,
  payment profile IDs, bank details, or identity documents in
  public places, screenshots, or support threads beyond what
  Google asks for through its own secure channels.

## Revenue share history

- **2003 to early 2024:** publishers received 68% of revenue for
  AdSense for Content display ads and 51% for AdSense for Search,
  within a single transaction.
- **Early 2024 to today:** for AdSense for Content, publishers
  receive 80% of revenue after the advertiser platform takes its
  fee. When the buyer is Google Ads, with an average buy-side fee
  of about 15%, the overall publisher share is expected to remain
  around 68%. AdSense for Search stays at 51%. Payment is on a
  per-impression (eCPM) basis for AdSense for Content. See
  `history.md`.

## How payment works

1. Earnings accrue in the AdSense account during the month.
2. Earnings are finalised early in the following month, after
   invalid traffic deductions.
3. If the balance reaches the payment threshold (US $100 or the
   local equivalent) and all verification holds are clear, payment
   is typically issued between the 21st and 26th of the month.
   Changes to payment details made before about the 20th
   typically apply to that month's payment, reported.
4. Payment is made by the method set up in the account, such as
   wire transfer, where supported in the payment country.
5. Tax information must be on file where Google requests it. US
   tax withholding may apply to earnings from US viewers for
   non-US publishers without the correct tax form. Check the live
   tax pages.

A balance below the threshold carries forward. Confirm the
threshold, timing, and methods on the live Help pages for the
publisher's country. Do not rely on a remembered figure.

## Holds, suspensions, and terminations: keep them separate

- **Hold:** payment is paused while a check is open. Fix the check
  and the hold can clear.
- **Ad serving disabled or restricted:** ads stop on a page, a
  site, or the account while a policy issue is open. Fix the
  issue and request review where offered.
- **Suspension:** the account is temporarily unable to serve ads
  or receive payment. Follow the notice instructions exactly.
- **Termination / closure:** the account is closed. The notice
  states the reason and any appeal route and deadline. Balance
  treatment depends on the reason and the Terms version. Do not
  promise a payment outcome.

## Payment holds, one by one

A hold blocks payment until its cause is fixed. Holds can stack.
Fixing one hold does not clear the others. The Payments page lists
active holds. Check it before assuming a payment is late.

- **Identity hold.** Identity verification is incomplete or
  failed. Fix it through the verification flow in the account,
  with documents that match the payments profile exactly. See
  `verification-and-payments.md`.
- **Address hold.** The PIN has not been entered. The PIN is
  mailed after earnings reach about $10 equivalent, reported.
  Entry windows and re-request counts are shown in the account.
- **Payment method hold.** No valid payment method is on file, or
  the method failed. The bank account name must match the payee
  name. In India the payment method is wire transfer only,
  reported.
- **Tax information hold.** Tax forms are missing or incomplete.
  See the tax section below.
- **Policy hold.** A policy action on the account blocks payment.
  The Policy Center states the cause. No payment fix clears a
  policy hold. The policy issue must be fixed first.

When a payment does not arrive, list the holds before doing
anything else. "Payment is late" is not a diagnosis. "One hold,
tax information, since 12 March" is.

Verification deadlines are shown inside the account and control
over anything written here. Name mismatches are the most common
verification failure: a shortened name, a different spelling, or a
name that does not match the identity document. Repeated failed
submissions can exhaust attempts and lock the front-end flow, so
get the first submission right. The full workflow is in
`verification-and-payments.md`.

## Tax forms and withholding

Tax information is collected in the account, and it affects
withholding on some earnings. The forms depend on who the payee
is.

- US persons submit Form W-9.
- Non-US individuals submit Form W-8BEN.
- Non-US entities submit Form W-8BEN-E.
- Treaty benefits are claimed on the form where a tax treaty
  applies. The India to US treaty royalties rate is reported at
  15 percent. Verify the current treaty position on the live tax
  pages and with a tax adviser, not from memory.
- Without tax information, withholding of up to 24 percent on
  worldwide YouTube earnings is reported. US tax withholding
  mainly bites YouTube earnings, which are treated as royalties.
  Keep tax information current in all cases, and read the live
  tax Help pages for the current scope.

Practical rules that prevent most tax problems:

- Submit tax information as soon as the account asks for it. Do
  not wait for the first payment to approach.
- Resubmit tax information after a payee name change, because the
  tax form name is copied from the payments profile. This is
  reported practice from Google's Help pages. Verify the current
  instruction on the live page.
- Keep the legal name identical across the payments profile, the
  tax form, the bank account, and the identity document. A
  mismatch in any one of them can stall payment or verification.
- This skill is not tax advice. Treaty claims, entity
  classification, and withholding questions belong to a qualified
  tax adviser in the publisher's country.

## Closing an account and the final payment

Closing an account is a one-way action. Read the live Help page
on closing an account before starting, and contact support about
the unpaid balance where the page advises it.

- A final payment is issued when the balance is above the
  cancellation threshold and verification is complete. The
  cancellation threshold is reported at $10 or the local
  equivalent, and the final payment is reported to arrive within
  about 90 days after the end of the month of closure. Both
  figures are reported. The live Help page and the account's own
  messages govern a real case.
- A failed payment returns to the balance. A wire transfer that
  is cancelled by the bank is credited back, and the payment
  method must be fixed before the next cycle.
- Accounts terminated for Terms violations are treated
  differently under the Terms. Support wording in the individual
  case governs whether any balance is paid. Do not generalise one
  case's outcome into a rule.
- Never close an account to escape a limit, a failed
  verification, or a policy flag. Closure does not reset history,
  and a new account for the same payee is not allowed after a
  termination.

## Edge cases that catch experienced publishers

- **Country moves.** The payee country cannot be changed inside
  an existing account. The path is close and recreate, with the
  final payment rules above. See `account-structure.md`.
- **Account type changes.** Individual versus organisation is
  locked after activation. The path is cancel and reapply. There
  is no difference in services or payment structure between the
  types.
- **Payee name changes.** Limited to fixing a misspelling or
  reflecting marriage, death, or a company merger. After identity
  verification, the edit may be locked and support contact may be
  needed. Resubmit tax information after a name change.
- **Reporting currency.** The currency is chosen at sign-up.
  Changing it is not offered in the account. Verify the current
  position on the live Help page before planning around a
  currency change.
- **Deceased payee.** Google has a separate process through
  support for a deceased publisher's account. Do not attempt to
  transfer the account or keep operating it under the deceased
  payee's name. Contact support and follow the process they
  describe.
- **Multiple payments profiles.** Creating extra profiles to
  dodge a failed verification is not advised. A new profile can
  inherit the failed state of the old one, and the tangle takes
  longer to unwind than the original problem. Fix verification on
  the profile that holds the earnings.
- **Bank changes.** Update the payment method before the cycle
  cutoff, and confirm the new method shows as the primary method.
  A payment sent to a closed bank account returns to the balance,
  but the cycle is lost.

## What support can and cannot do

Support can explain a hold, confirm what a notice means, route a
case to a specialist team, and describe the correct process.
Support cannot promise a timeline that Google does not publish,
bypass identity verification, change a policy decision by chat
alone, or lift a limit on request. Outcomes arrive by email on
the case thread. Keep every case thread in one place, reply on
the same thread, and keep the dated log described in
`policy-center-and-appeals.md`.

Never merge two accounts' cases. Ticket numbers, balances, names,
and verification states belong to one account only. When helping
with a support case, read the whole thread for that ticket before
drafting anything.

## The pre-payment checklist

Run this before every payment cycle when a payment matters.

- No holds on the Payments page.
- Identity verification complete.
- PIN entered and address verification complete.
- Payment method valid, primary, and name-matched.
- Tax information submitted and current.
- Balance above the threshold.
- Policy Center clear of account level issues.

If all seven pass and no payment arrives in the cycle window, the
next step is a support contact with the specifics: the cycle
dates, the balance, the holds list, and the payment method
status. General complaints without specifics get general answers.
