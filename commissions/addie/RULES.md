# Addie's Commission Tracker: Rules Document

Last updated December 6, 2026. Covers every rule, decision and tweak made while building the tracker from September through December 2026. Written so someone new can rebuild it from the Tripleseat exports and get the same numbers.

---

## 1. What the tracker is

A single self-contained HTML file named `addiescommissiontracker.html`, built monthly from two Tripleseat CSV exports (one for The Astorian, one for Le Tesserae, which also covers Aperitivo). It shows Addie Ford's qualified revenue, progress to quota, projected commission, and the company-wide picture that drives the team commission.

The layout and styling come from an earlier dashboard (`index.html`). Every monthly update keeps that layout and swaps in new data, new snapshot date, and whatever rule changes landed that month.

Three tabs:

- **Commission**: Addie's year. KPIs, quota rail, revenue by month chart and table, catering credit card, earnings ledger, revenue by venue donut.
- **Company revenue**: all bookers across all three venues, progress to the team commission threshold, by-booker table.
- **Events**: every event in the year with filters for venue and status.

Each tab has year buttons for 2026, 2027 and 2028.

---

## 2. Source data

### 2.1 Which exports

Two Tripleseat event report CSVs, pulled on the first of the month:

- Astorian export (all rows have Location = The Astorian)
- Le Tesserae export (Location = Le Tesserae; the Rooms column distinguishes Le Tesserae from Aperitivo)

The export format changed on November 1, 2026. Before that, the exports contained only Closed, Definite and Tentative events for 2026 forward (about 90 and 130 rows). From November on, they are the full pipeline: every status including Lost and Prospect, and history back to 2024 (about 1,300 and 1,100 rows). Either format works. The full export is preferred because it shows when a booking is reclassified or lost rather than just disappearing.

### 2.2 Row filters

Keep a row only if all of these hold:

- Row has the same number of columns as the header (drops the trailing "Grand Total" summary row and any malformed rows)
- Date is non-empty
- Status is CLOSED, DEFINITE or TENTATIVE
- Event year is 2026 or later

Dropped: LOST, PROSPECT, anything dated before 2026. Prospects are never counted anywhere, including as tentative, because they have no contract or deposit.

### 2.3 Columns used

| Field | Column | Notes |
|---|---|---|
| Name | Name | First occurrence; the header repeats "Name" later |
| Status | Status | First occurrence |
| Date | Date | M/D/YYYY |
| Rooms | Rooms | Venue detection for the LT export |
| Owner | Owner | Attribution |
| Source | Campaign Source | Shown in the events table; was "Source" in the old format |
| Event Id | Event Id | Astorian export only. LT export has none, so name + date is used as the key |
| Contact | Contact | Shown under the event name |
| Deposit | Deposit | Status logic |
| Grand total | Event Grand Total | Base for qualified revenue |
| Amount due | Amount Due | Status logic |
| Sales tax | Sales Tax | Deducted |
| Beverage | Beverage | Mixed beverage tax base |
| Discounts | Discounts | Display only; never deducted |
| Card fee | The **second** column named "Other" | See 2.4 |
| Catering | Catering + Food | Summed. "Food" appears only in the LT export and only on a handful of rows |

Money fields arrive as strings like `"$1,234.56"` or `-$458.29`. Strip `$` and commas, parse as float, treat blank as zero.

### 2.4 The credit card fee column

The Astorian export has a column named "Processing Fee". It is empty on every row. The actual credit card fee lives in the **last** column, which is the second column named "Other" (there are two). This was established by matching every event in the September build against the previous hand-built tracker; all 70 matched to the dollar once the second "Other" column was used.

Use the highest-indexed column named "Other" in whichever export you are reading. Do not use the first "Other" column (it is a line item category, always zero so far).

Negative values in the fee column are treated as zero and the row gets a note. The only case seen so far was a cancelled event (see 4.5).

### 2.5 Owner names

Normalise before matching:

- Strip a leading `*` or `NO - `
- Collapse repeated spaces (`Rebecca  Marek` → `Rebecca Marek`)
- `Deborah Walker Rizzo` → `Deborah Walker-Rizzo`

Known owners: Addie Ford, Courtney McCormack, Deborah Walker-Rizzo, Emily McDonald, Dani Collins, Rebecca Marek, Mallory McNeill, Sebastien Laval, Erick Ramirez, Rebekah Wesley. Addie is always index 0 in the owners list because the page hard-codes `REP_IDX = 0`.

### 2.6 Venue

- Astorian export: always The Astorian (index 0)
- LT export: if Rooms contains "Le Tesserae" → Le Tesserae (index 1), otherwise Aperitivo (index 2). Rooms like "Le Tesserae, Aperitivo" count as Le Tesserae.

---

## 3. Qualified revenue

This is the method used to calculate the payout, confirmed with the company.

```
qualified = grand total
          − sales tax
          − credit card fee
          − 5.36% × beverage      (mixed beverage tax)
floored at zero
```

### 3.1 What stays in

Everything else in the grand total stays in: venue rental, beverage, catering, the service charge (18% in 2026, 20% in 2027, also called the production fee), staffing, third party rentals, consulting packages, audio/visual, HPD officers. These are all part of the event package.

The production fee is never touched directly. It is inside the grand total and stays there.

### 3.2 What is not deducted and why

- **Discounts** are already netted out of the grand total. Deducting them again would double count. The events table shows the discount as an informational sub-line ("$X discount already in the total").
- **Planner fees** are not in the export, so they cannot be deducted. The figures therefore run slightly high on events with a planner. This is stated on the page.
- **Consulting fees paid to the salesperson** are listed as excluded in the 2027 letter but do not appear as a column, so nothing is done.

### 3.3 Mixed beverage tax

80% of the beverage line is treated as liquor and carries the 6.7% Texas mixed beverage gross receipts tax, which the company pays. Net effect 0.80 × 0.067 = 5.36% of the beverage column. Confirmed August 2026. The events table shows "less $X liquor tax" under qualified revenue.

### 3.4 Catering

Catering is inside the grand total and is never carved out. The November 1 decision was that for 2026 and 2027 the salespeople are credited for venue-only events and venue plus catering events alike. The 2027 letter formalises this: Addie owns venue and catering on every event she books. For 2027 events booked before January 1, 2027, catering counts only if it was on her proposal or contract, which is exactly what a non-zero Catering column means.

Nothing in the math changed when this rule was adopted; it was already in. The catering credit card (section 7.3) exists to make the catering share visible.

---

## 4. Status

Each event gets four flags, combined into a bitmask:

| Bit | Meaning | Set when |
|---|---|---|
| 1 | Contract signed | Status is DEFINITE or CLOSED |
| 2 | Deposit received | Deposit > 0, or Status is CLOSED |
| 4 | Event executed | Event date ≤ snapshot date |
| 8 | Paid in full | Status is CLOSED and Amount Due ≤ 0 |

Status is derived from the flags:

- **Qualified** (all four bits set): contract signed, deposit received, event executed, paid in full. Only qualified revenue pays commission.
- **Contracted** (bits 1 and 2 set, not all four): signed and deposited, not yet run or collected.
- **Tentative** (anything else): no signed contract or deposit.

The events table lists the missing conditions under the status pill ("not yet executed", "balance outstanding or not closed out", "no deposit recorded", "contract unsigned").

### 4.1 Snapshot date

The snapshot date is the export date, set as a constant in the page (`SNAPSHOT`). It drives the "executed" flag, the "today" marker on the quota rail, and the even-pace comparison. Update it every month along with the header and footer text.

### 4.2 Why a Closed event with a date in the past can still be Contracted

Tripleseat marks an event CLOSED when it is closed out, which can lag the event date by days or weeks. Until then the event is DEFINITE with a past date and an open balance, so it shows as Contracted with "balance outstanding or not closed out". This is correct: the letter requires the client to have paid in full.

### 4.3 Credit balances

A CLOSED event with a negative Amount Due has a credit balance on the account. It still qualifies. The events table shows "Credit balance of $X on the account".

### 4.4 Cancelled events

An event whose name starts with "CANCEL" (covers "CANCELLED-" and "CANCELLING") is treated as retained cancellation revenue:

- Qualified revenue = the grand total as exported, with no deductions (sales tax, fee, beverage and catering are all set to zero for that row)
- Status follows the normal flags (the two seen so far, Jennifer Viana 2026 and Nicole & Alec 2027, are CLOSED/DEFINITE with a retained $15,000)
- A note on the row says it is cancelled, the amount forfeited, and that the 2027 letter provides for retained cancellation revenue to count

Background: the Jennifer Viana row in the export showed a $15,000 grand total with a −$21,872.85 "Other" line. The old hand-built tracker had subtracted that negative and inflated the event to $34,853. The tracker counts it at $15,000. The 2027 letter later confirmed that "revenue retained by the Company from cancelled events" is qualified revenue, so this treatment stands. Whether the 2026 plan treats it the same way was never confirmed in writing; the page notes it as the 2027 letter's rule.

### 4.5 Negative fee lines

If the fee column is negative on a non-cancelled event, treat the fee as zero and note it on the row. No such case has appeared yet.

---

## 5. Attribution

An event is Addie's if she is the booking Owner in Tripleseat, whichever venue it is at and whether the booking is venue only or venue plus catering.

There is no documented rule for how Le Tesserae and Aperitivo events are split between the two venue salespeople, so owner-based attribution is an assumption. The page says so.

Company revenue is every owner across all three venues. Jackson & Company venue catering, which the 2027 letter includes in company revenue, is not in these exports, so the 2027 company figures run low. The page says so.

---

## 6. Plan terms

Terms are stored per year in the page (`PLAN` object) and the page switches wording and thresholds when the year buttons change.

### 6.1 Constant across years

- Individual quota: $2,000,000 qualified revenue
- Individual commission: 2% of qualified revenue above quota
- Team commission rate: 0.5% of qualified company revenue above the threshold
- New client bonus: in the ledger as a placeholder at $0. No origination data exists, so it has never been calculated.

### 6.2 2026 (compensation letter of June 26, 2026, plus the August 2026 liquor tax ruling)

- Team threshold: $6,500,000
- Team commission paid to each rep even if they miss their own quota
- Payout: Q1 of the following year, only to employees still active at payout
- Service charge was 18%

### 6.3 2027 (compensation letter of October 30, 2026, effective January 1, 2027)

- Team threshold: $10,500,000
- Team commission is gated: paid only if the rep has also met their own $2M quota. On the page, the team row shows "Needs your own quota met first" until qualified (for earned) or projected (for year end) revenue clears $2M.
- Company revenue includes Jackson & Company venue catering (not in the exports)
- Payout twice a year: last payday of July 2027 for revenue above quota qualified by June 30 (nothing in July if quota is not yet met), and last payday of January 2028 for the rest. Only to employees active on the payout date.
- Service charge is 20%
- Venue and catering sales are combined; Addie owns both on everything she books
- Retained cancellation revenue is qualified revenue

### 6.4 2028

No letter exists. The page runs 2028 on 2027 terms and labels it "2027 plan terms assumed (no 2028 letter yet)". Added December 2026 because bookings for 2028 already existed.

### 6.5 Wording issue to raise with Sébastien

The 2027 letter lists "Discounts" alongside sales tax and card fees as excluded from qualified revenue. In practice discounts are already netted from the grand total, so there is nothing to subtract. The tracker is correct; the letter reads as if a discount is removed twice.

### 6.6 Other salespeople

Unverified as of December 6, 2026 and pending confirmation with Sébastien: whether Rebekah's and Mallory's 2026 plans exclude the production fee (Addie's 2026 includes it), and whether Courtney's and Mallory's 2027 letters match Addie's. None of those letters have been seen.

---

## 7. Projection and commission math

### 7.1 Projection

```
projected revenue = qualified + contracted + 0.90 × tentative
projected commission = max(0, projected revenue − 2,000,000) × 2%
```

Qualified and contracted count at 100%, tentative at 90%. Stated on the page as an estimate.

### 7.2 Earned to date

```
earned = max(0, qualified − 2,000,000) × 2% + team commission (if eligible)
```

Earned is $0 until qualified revenue alone crosses $2M.

### 7.3 Catering credit card

Three tiles on the Commission tab:

- **Qualified revenue from catering**: sum of the Catering column on qualified events, with the count of events
- **Contracted catering**: sum on contracted plus tentative events
- **Commission lift from catering**: projected commission minus what projected commission would be with catering stripped from the projection (qualified + contracted + 0.9 × tentative catering removed). This is the true marginal effect, so if she sat near the $2M line it would show less than 2% of the catering dollars.

For 2026 the card is titled "Catering credit, September 2026 onward" and only counts events dated September 1, 2026 or later (`CATERING_FROM = '2026-09-01'`), because that is when venue plus catering packages began. For 2027 and later it is titled "Catering credit" and the September filter has no effect. Catering dollars are shown as booked (gross); the explanation line says they sit inside the grand total and go through the same deductions as everything else.

The card was originally a full table with catering share per event; it was cut back to three tiles on request. The events-tab "incl. $X catering" sub-line that came with it was also removed.

### 7.4 Even pace

Pace = quota × fraction of the year elapsed at the snapshot date. The first KPI says how far ahead or under even pace qualified revenue is. For a year that has not started it says "Nothing qualifies until events run"; for a finished year, "Year complete".

---

## 8. Monthly update procedure

1. Get the two exports, named however they come (file names have varied every month).
2. Parse per section 2. Confirm the column headers match the known layout; if Tripleseat changes column order, the reconciliation in step 4 will catch it.
3. Compute status and qualified revenue per sections 3 and 4.
4. **Reconcile against last month's build.** Pull last month's event array out of the previous HTML (`const EV=[...]`) and diff by Event Id (Astorian) or name + date (LT). List every event whose status or qualified revenue changed, every new event, and every event that disappeared. Every change should have an explanation (event ran, balance collected, menu finalised, guest count changed, booking lost). An unexplained change usually means a column shifted.
5. Write the new event array into a copy of last month's HTML. Update three strings: the header snapshot date, the `SNAPSHOT` constant, and the footer export date.
6. Update row notes for anything notable (e.g. the PCL guest-count revision).
7. Smoke test by evaluating the page's script in Node with a stubbed `document` and `Chart`, rendering each year, and reading the KPI, ledger and catering card text. Check the numbers against step 4.
8. Deliver the HTML file as `addiescommissiontracker.html` and summarise what moved: qualified, contracted, tentative, projection, projected commission, and the events that drove the change.

The event row layout in the page is:

```
[id, name, contact, ownerIdx, venueIdx, date (YYYY-MM-DD), grandTotal,
 salesTax, cardFee, beverage, discounts, statusFlags, source, note, catering]
```

Index 14 (catering) was added November 1, 2026. Rows sort by date then name.

---

## 9. Decisions log

| Date | Decision |
|---|---|
| Sept 2, 2026 | Tracker rebuilt in the `index.html` layout on the payout method (grand total less sales tax, card fee, 5.36% of beverage). Card fee found in the second "Other" column. Jennifer Viana cancellation counted at the $15,000 retained, not the inflated $34,853. |
| Oct 1, 2026 | Routine update. PCL grand total doubled to $167K when a $72K catering line appeared; flagged. |
| Nov 1, 2026 | Full-pipeline exports adopted; Lost, Prospect and pre-2026 rows filtered out. Rule adopted: salespeople credited for venue-only and venue plus catering alike in 2026 and 2027. Catering credit card added, then simplified to three tiles. PCL flagged as a possible duplicate proposal (450 guests, $161 a head on food). 2027 compensation letter received: team threshold $10.5M with quota gate, twice-yearly payout, catering and retained cancellations confirmed as qualified. Plan terms made year-dependent. 2028 tab added on 2027 terms. |
| Nov 3, 2026 | Confirmed the production fee is inside the grand total and never deducted. Rebekah/Mallory production fee treatment left open pending Sébastien. |
| Dec 1, 2026 | Routine update. PCL resolved: guest count revised 450 → 229, catering $72K → $39K, grand total $104K. It was a proposal revision, not a duplicate; note updated. Nicole & Alec 2027 wedding now "CANCELLING" with $15K retained, treated per 4.4. |

---

## 10. Snapshot history (Addie, 2026)

| Snapshot | Qualified | Contracted | Tentative | Projected revenue | Projected commission |
|---|---|---|---|---|---|
| Sept 2 | $1,036,051 | $1,368,417 | $78,031 | $2,474,696 | $9,494 |
| Oct 1 | $1,159,937 | $1,351,691 | $83,726 | $2,586,981 | $11,740 |
| Nov 1 | $1,469,004 | $1,223,462 | $7,846 | $2,699,527 | $13,991 |
| Dec 1 | $1,859,552 | $822,347 | $0 | $2,681,899 | $13,638 |

Earned to date has been $0 at every snapshot because qualified revenue had not yet crossed $2M.
