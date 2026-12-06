# Courtney McCormack Commission Dashboard: Complete Rules

Written December 6, 2026. This is the full set of rules, decisions and tweaks behind `courtneyscommissiontracker.html`, in enough detail for someone new to rebuild it exactly. Where a rule came from a specific decision in the build history, the reason is given so nobody reverses it by accident.

---

## 1. Purpose and scope

One person, one book. The dashboard shows Courtney McCormack where her qualified revenue stands against quota, what she has earned, and the events behind the number.

**Courtney only.** No other salesperson's name, revenue, commission or plan terms appear anywhere on the page or in the file. Other bookers' events are carried in the data solely so the company total can be computed, and they are shown as totals by venue, never by booker. The original dashboard had a "By booker" table on the Company tab that named the other reps; it was replaced with a "By venue" table and the owner list was reduced to Courtney versus everyone else. Do not reintroduce it.

**Not a statement of amounts owed.** Every version says so in the footer. The letter has conditions the export cannot test (profitability, CRM recording, lead salesperson), so figures are working estimates.

## 2. Plan terms by year

The page holds terms in a year-keyed `TERMS` table so a new letter is a data change, not a rebuild. The header label, payout text, team commission note, company rail scale and KPI subtitles all read from it. The header label follows whichever tab and year is on screen.

### 2026 (compensation letter of June 26, 2026, on verbal confirmation)

- Base salary $72,000
- Individual commission 2% on qualified revenue above a $2,000,000 quota
- Team commission 0.5% on company qualified venue revenue above $6,500,000, paid whether or not she meets her own quota
- New client bonus 2% one-time on a first event with a new client, subject to proof of origination. No origination data exists, so it is modelled as $0 and labelled "Needs an origination list". Never estimate it.
- Service charge 18%
- Paid in Q1 2027, only to employees still active at payout. Cancelled, refunded or discounted events may be deducted from a later payment.
- Catering: for 2026 she is credited for venue-only events and venue-plus-catering events alike. Catering stays in.

### 2027 (signed letter of October 30, 2026, filed in the project as `claude/courtney-2027-compensation-letter.md`; the signed PDF is the governing copy)

- Quota $2,000,000, 2% above it. Unchanged.
- Team commission 0.5% on company qualified revenue above $10,500,000, venue plus catering, across The Astorian, Le Tesserae and Jackson & Company venue catering, and **only if her own quota is met**. Jackson & Company catering is not in the Tripleseat venue exports, so the company figure on the page runs low for 2027 and the note says so.
- Paid twice: last regular payday in July 2027 for revenue above quota as at June 30 (only if quota is already met by then), and January 2028 for the rest. Only to employees still active on the payout date.
- Service charge 20%. The rate changed between years. The page never quotes a percentage, so this needs no change on the page.
- No new client bonus in the 2027 letter. The ledger line still shows $0 with the origination note; it was left in place rather than removed. Raise with Sébastien if Courtney expected it.
- Catering: credited in full. A 2027 event booked before January 1, 2027 carries catering credit only where catering was on her proposal or contract (letter wording, reproduced in the notes bar).
- Discounts are listed in the letter as not qualified revenue. This is consistent with the method below: discounts are already off the grand total, so nothing further is deducted.

### 2028

No letter. 2027 terms carried forward as a placeholder. The header reads "2028, no letter yet. 2027 terms shown as a placeholder" and the Company tab says the same. Replace when a letter is issued.

## 3. Qualified revenue: the method

This is the method Sébastien uses for actual payouts, rebuilt from his 2025 sheets. Use it exactly. Do not change it without a documented reason.

```
Qualified revenue per event =
    Event Grand Total
  − Sales Tax
  − Credit card fee
  − Event planner fee            (not in the export; carried as 0)
  − 5.36% × Beverage             (mixed beverage tax: 6.7% on an assumed 80% liquor share)
Floored at 0.
```

Rules that follow from it:

- **Discounts are not deducted.** They are already reflected in Event Grand Total. The Discounts column is a memo of what came off rack rate. Subtracting it was the single largest error in the first version of the tracker. The events table shows the discount as "already in the total" so nobody re-deducts it.
- **Staffing, third party rentals and consulting packages stay in.** They are part of the event package and inside the grand total. The original dashboard excluded third party rentals, consulting packages and AV and added categories up individually; that was replaced with the grand-total method on the September 2 build.
- **Service charge (production fee) stays in**, both years. It is inside the grand total.
- **Catering stays in**, both years. It is inside the grand total. The "Catering credit" card does not add anything on top; it shows how much of the already-counted number is catering.
- **Planner fee is not deducted** because it is not in the export. It ran about 0.7% of the book in 2025. The page notes that figures run slightly high. `PLANNER_FEE = 0` in the code.
- **Mixed beverage tax**: `LIQUOR_SHARE = 0.80`, `LIQUOR_TAX = 0.067`, product 0.0536, applied to the Beverage column. Confirmed by Sébastien August 2026. The deduction is shown per event in the table and as a total under both rails.
- Aperitivo's own food (the Catering column on Aperitivo-room events) was always credited and is in the grand total. It is excluded from the Catering credit card only, because the card is about the new venue-plus-catering packages.

The same method applies to the company total. The Company tab says so.

## 4. When an event qualifies

Three stages. Only qualified revenue pays commission.

| Stage | Rule in Tripleseat terms | Meaning in the letter's terms |
|---|---|---|
| Qualified | Status = CLOSED **and** Amount Due ≤ 0 | Contract signed, deposit received, event executed, paid in full |
| Contracted | Status = DEFINITE or CLOSED, not qualified | Signed and deposited, not yet run or collected |
| Tentative | Status = TENTATIVE | No signed contract or deposit |

Decisions that matter:

- **Paid but still DEFINITE does not qualify.** Status must be CLOSED. This is why Fawn & Greg Wedding sat as contracted for seven weeks after it ran: paid in full on July 25, not closed in Tripleseat until September 15. The events table shows "paid but not closed out in Tripleseat" against any event in this state so it can be chased.
- **Executed with a balance** shows "balance outstanding".
- **Events dated in the past** are those with event date before the snapshot date.
- **PROSPECT and LOST** rows are dropped entirely (they appeared once the exports widened in November).
- **Cancellation rows** (name contains cancel, postpone, resched, refund or void) are dropped only when Event Grand Total ≤ 0. If revenue was retained they stay in with a note, because the letter counts retained cancellation revenue as qualified.
- **Negative Amount Due** is treated as paid and noted as a credit balance on the account.

Status flags are stored as a bitmask per event: 1 contract, 2 deposit, 4 executed, 8 paid (Amount Due ≤ 0 and status DEFINITE or CLOSED), 16 closed in Tripleseat. Qualified = all five bits set. Contracted = bits 1 and 2. Status DEFINITE or CLOSED sets bits 1 and 2 together because Tripleseat does not record contract and deposit separately.

## 5. Projection and pace

- **Projected at year end** = qualified + contracted at 100% + tentative at 90%. The 90% weighting matches the executive dashboard. Labelled on the page as an estimate.
- **Commission on a figure** = 2% of the amount above $2,000,000, floored at 0.
- **Earned to date** uses qualified revenue only. Nothing is earned until qualified revenue crosses quota, which is why it reads $0 for most of the year and why the page explains the lag.
- **Pace** is quota prorated by the fraction of the year elapsed at the snapshot date. Future years show 0, past years show 1.
- **Team commission** on the Commission tab is 0.5% of company qualified revenue above the year's threshold; for 2027 and 2028 it is zero unless her own qualified (or projected) revenue meets quota, and the ledger says "Needs her own quota met first".

## 6. The lag

Qualified revenue trails activity by about two months because an event only counts once it has run and been collected. The venue book runs about half its revenue September through December. The page always shows booked alongside qualified, with a rail that draws qualified solid and booked pale, and the notes bar explains why the qualified number lags. Without this the tracker tells her she is far behind when she is not.

## 7. Data sources and parsing

Two Tripleseat exports each month: The Astorian and Le Tesserae. All statuses, event dates covering the current year and the next. Since November 2026 the report is wider: 2024 onward, includes LOST and PROSPECT, source column is `Campaign Source`, and the Le Tesserae file has no `Event Id` column.

Parsing rules:

- Read as `utf-8-sig`. Currency arrives as strings with dollar signs and commas; strip and float.
- Parse by header name, except for the credit card fee (next point).
- **Credit card fee**: the export has two columns both headed `Other`. The first is empty; the second (the last column, which pandas would call `Other.1`) holds the fee. Take the position of the **last** `Other` header. Verify on every refresh by checking the ratio of that column to Event Grand Total; it should sit in a narrow band around 3 to 4% on Courtney's rows. Other bookers' rows sometimes carry round-number or negative entries in that column (cancellation credits, non-card items); they only affect the company total and are not corrected.
- **Drop the "Grand Total" footer row** (Name = "Grand Total"). Left in, it reads as a phantom event worth tens of millions.
- **Drop rows with no date.**
- **Keep only CLOSED, DEFINITE, TENTATIVE.**
- **Keep only event years 2026, 2027, 2028.**
- **Venue**: Aperitivo when `Rooms` is exactly "Aperitivo"; otherwise by `Location` (The Astorian or Le Tesserae). Combined rooms such as "Le Tesserae, Aperitivo" count as Le Tesserae.
- **Owner**: Courtney when `Owner` (trimmed) is exactly "Courtney McCormack"; everyone else is "other". Owner name variants for other reps (hyphenated and unhyphenated spellings, a leading asterisk) all fold into "other" and need no handling.
- **Event key**: `Event Id` where present; for Le Tesserae, name plus date. The key is used only for month-to-month diffing; the page does not display it.
- **Attribution is by booking owner.** There is no documented rule for how a Le Tesserae or Aperitivo event is assigned between the two venue salespeople; the page states the assumption.

Per-event data row stored in the page, in order:
`[id, name, contact, owner (0 = Courtney, 1 = other), venue (0 Astorian, 1 Le Tesserae, 2 Aperitivo), date ISO, beverage, event grand total, sales tax, credit card fee, discount memo, status flags, campaign source, note, catering]`

## 8. Page layout (do not change)

Three tabs, each with 2026 / 2027 / 2028 year buttons.

**Commission.** KPI row (qualified, contracted, tentative, pace). Rail to the $2,000,000 quota. Notes bar in Marwah's exact wording (section 10). Amber "since the last refresh" note. Revenue by event month chart with cumulative qualified and projected lines. Earnings ledger (individual commission, new client bonus, team commission; earned to date and projected). Revenue by venue. **Catering credit, 2026 and 2027** card with three KPIs: qualified revenue from catering, contracted and tentative catering, and commission lift (projected commission minus what it would be without the catering dollars). Payout text under the ledger reads from the year's terms.

**Company revenue.** Team commission note from the year's terms. KPIs (qualified company revenue, gap to threshold, everything on the books, team commission per rep). Rail to the year's threshold with the scale labels computed from it ($0, half, threshold). All bookers by event month and venue chart. By venue table (events, qualified, contracted, tentative, total booked). No booker breakdown.

**Events.** Every event of Courtney's for the selected year: date, event, venue, source, qualified revenue with its deductions shown underneath (total, less tax and card fee, less beverage tax, discount already in the total, includes catering), status pill with blockers and any note. No booker column.

The page was originally built with a booker column, a "By booker" table and the old category method; those were patched out on September 2, 2026 and everything else was kept byte-for-byte. Refreshes are targeted patches on the previous month's file, never rebuilds.

## 9. Monthly refresh procedure

1. Inputs: the previous month's `courtneyscommissiontracker.zip` and the two new exports.
2. Sanity-check the exports: expected headers present, two `Other` columns, card-fee ratio band on Courtney's rows, Rooms and Owner values as expected.
3. Build the event array with the rules in section 7.
4. **Diff against the previous month, event by event**, on name plus date (names change: a PO number was appended to one event, another was renamed). Report every event that is new, gone, changed stage or moved by more than $1. Flag anything that moved for a reason the data does not explain rather than silently accepting it. Check the past-dated events that have not qualified and say why (balance due, or paid but not closed).
5. Patch the previous month's HTML with Python string replacement, asserting each target string occurs exactly once before replacing. Replace: the snapshot date in the header, the `SNAPSHOT` constant, the "Built from" footer line, the `EV` array, and the amber note.
6. Verify: run the page's own calculation functions in Node and confirm the totals match the Python build; parse the whole script to catch syntax errors; render in headless Chromium with a stub for Chart.js (the CDN is unreachable from the sandbox; it loads fine in a browser) and screenshot each tab and year.
7. Deliver as `courtneyscommissiontracker.zip` containing `courtneyscommissiontracker.html`. Always a zip, never the bare HTML.
8. Update the project memory with the refresh date, anything flagged, and any decision made.

## 10. Copy rules

User-facing notes use Marwah's exact wording. The Commission tab notes bar reads:

> **Qualified revenue:** the event grand total, less sales tax, less the credit card fee, less any event planner fee, less 5.36% of beverage for the mixed beverage tax. Discounts are already reflected in the grand total and are not deducted again. Staffing, third party rentals and consulting packages are part of the event package and stay in. For 2026 and 2027 she is credited for venue only events and for venue plus catering events alike, so catering stays in as well. Per the 2027 letter, a 2027 event booked before January 1, 2027 carries catering credit only where catering was on her proposal or contract.
> **Status:** Qualified: contract signed, deposit received, event executed, paid in full · Contracted: signed and deposited, not yet run or collected · Tentative: no signed contract or deposit. Only qualified revenue pays commission.
> **Projection:** an estimate. Qualified and contracted count at 100%, tentative at 90%.

The amber note is rewritten each month: what qualified, what was added, what moved and why, what to chase. The footer reads: "Built from the Tripleseat exports of [date]. 2026 terms per the compensation letter of June 26, 2026, on verbal confirmation. 2027 terms per her signed letter of October 30, 2026, on file in the project. No 2028 letter yet." followed by the not-a-statement-of-amounts-owed line.

Plain, direct writing. No hedging, no corporate phrasing, no em dashes. Numbers must be verifiable. If something is an estimate or a proxy, label it.

## 11. Decision log

| Date | Decision |
|---|---|
| Sep 2, 2026 | Replaced the original category-sum method (which excluded rentals, consulting and AV and deducted discounts) with the grand-total method. Qualified now requires CLOSED, not merely paid. Removed all other reps' names. Replaced "By booker" with "By venue". |
| Sep 2, 2026 | Notes bar simplified to Marwah's wording. File renamed to `courtneyscommissiontracker.html`. |
| Oct 1, 2026 | Confirmed the card fee is in the second of two `Other` columns; project notes corrected. |
| Nov 1, 2026 | Catering credited for 2026 and 2027; Catering credit card added, matching the layout used on the other venue tracker. Exports widened; filters added for status and year. |
| Nov 1, 2026 | 2027 signed letter filed. Terms made year-aware (`TERMS` table). 2028 added as a labelled placeholder. Team threshold $10.5M with own-quota condition for 2027. Header label follows the active tab. |
| Nov 3, 2026 | Service charge confirmed as 18% in 2026, 20% in 2027. Included both years; no page change needed. |
| Dec 1, 2026 | Delivery switched to zip. Sydney and Robert entry error (flagged Nov 1) confirmed corrected in Tripleseat. |

## 12. Standing open items

- No documented rule for splitting Le Tesserae and Aperitivo events between the two venue salespeople. Attributing by booking owner until one exists.
- Event planner fees are not in the export. Figures run slightly high.
- Jackson & Company venue catering is not in the exports, so the 2027 company figure for the team threshold is understated.
- New client bonus has no origination data and is absent from the 2027 letter.
- The signed 2027 PDF should be uploaded to the project's files panel; only its text could be filed from the session.
