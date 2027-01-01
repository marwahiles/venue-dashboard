# Commission Tracker — Rebekah Wesley, Jackson & Company
## Complete build and rules specification

**Last updated:** January 1, 2027
**Current snapshot:** December 1, 2026
**Maintained by:** Marwah Iles, Director of Sales

This document is the single source of truth for rebuilding the dashboard from
scratch. It records every rule, every ruling and the reason behind it, and every
change made since the first build in August 2026. Where a rule rests on an
assumption rather than a document, that is stated explicitly.

---

## 1. PURPOSE AND SCOPE

A single-file HTML commission dashboard for one salesperson, rebuilt on the
first of each month from a Tripleseat export. It is read by the salesperson and
by leadership.

**Scoped to Rebekah Wesley only.** Do not carry figures, rulings or plan terms
between this dashboard and any other salesperson's. Compensation terms differ
between salespeople and are not to be compared. The only permitted cross-reference
is confirming that a *plan clause* is standard across letters; never carry another
person's numbers.

**What it answers:** how much qualified revenue has she booked, how much
commission has that earned, and what is still outstanding.

**What it does not answer:** total department revenue, pipeline forecasting, or
anything that would let a reader derive a colleague's number by subtraction.

---

## 2. PLAN TERMS

Plan terms live in a `PLANS` table at the top of the dashboard script, one entry
per calendar year, one property per rule. A ruling reverses in a single line.

### 2026 — settled, but never signed

| Term | Value |
|---|---|
| Threshold | $1,000,000 per calendar year, resets each January |
| Rate | 3% of qualified sales above the threshold, flat |
| Payout | Quarterly, first payroll of the following quarter |
| Production fee | Excluded, as the service charge |
| Staff services | Included at gross |
| Rentals | Included at gross |
| Liquor tax | 5.36% of the beverage line (80% liquor share × 6.7%) |
| Profitability | Pre-screened; confirmed satisfied; no margin test applied |

**Provenance.** No countersigned compensation letter exists for 2026. The
threshold and rate were confirmed verbally by the COO on August 21, 2026, and the
exclusion list was taken from the standard sales department plan language of the
period, which named four exclusions: tax, service charges, credit card fees and
gratuities. The dashboard footer states that no countersigned letter is on file.
This is a real exposure and is tracked in Open Items.

### 2027 — signed letter, several rulings still open

From the compensation letter dated October 30, 2026, signed by the COO, effective
January 1, 2027. Rebekah countersigned on December 15, 2026, with a handwritten
note on page 2 (below). Marwah confirmed on January 1, 2027 that Seb agreed to it.

| Term | Value |
|---|---|
| Base salary | $84,000 per year |
| Focus | Offsite catering |
| Threshold | $1,000,000 in Qualified Revenue |
| Rate | 3% from $1,000,000 to $1,300,000, then 4% above $1,300,000 |
| Payout | Twice yearly: last regular payday July 2027 and January 2028 |
| Reports to | Director of Sales and Chief Operating Officer |

**Qualified Revenue includes:** food and catering revenue; beverage revenue
including bar packages; venue rental fees on venue catering events she books; the
standard 20% service charge, also called the production fee, retained by the
Company; revenue retained by the Company from cancelled events.

**Qualified Revenue excludes:** sales tax; mixed beverage tax, calculated as
5.36% of the beverage line; credit card and convenience fees; planner fees;
discounts; any portion of consulting fees paid directly to the salesperson;
refunded revenue; unpaid balances; write-offs or bad debt; complimentary
services; internal company events.

**All seven conditions must be met:** contract signed; deposit received; event
has taken place; client has paid in full; event meets profitability requirements;
event properly recorded in CRM; she is listed as lead salesperson in CRM.

**Attribution:** revenue is credited to the calendar year in which the event
takes place, or for a cancelled event, the year in which it was scheduled.

**Venue catering (Section 5):** events at The Astorian and Le Tesserae that she
books count toward her total under the same two-tier structure. Events booked by
another salesperson are not credited to her, and no other salesperson is credited
on venue catering events she books.

**Payment timing (Section 6):** the July payment happens only if she has exceeded
$1,000,000 by June 30. If not, nothing is paid in July and the whole year is paid
in January 2028. Commission is not earned and no right accrues until the payout
date, and continued active employment through that date is a condition. The
Company may recover commission already paid if an event later cancels, refunds or
is discounted.

### 2027: the page 2 note and the remaining rulings

**Page 2 note (countersigned December 15, 2026, agreed by Seb):** "additional items
booked under the contract, including but not limited to décor, valet, entertainment,
ice sculptures, and security officers, will be considered qualified revenue. However,
only the markup charged to the client will be applied toward qualified revenue,
rather than the full amount currently being counted." Because Section 9 requires
written, signed changes, the note is what puts markup-only treatment on paper.

**Rentals and add-ons at markup.** Both count at the markup only in 2027. Add-ons are
the Tripleseat item columns `Additional Items`, `Security` and `Valet` (payload field
17, `F.ADD`, also still inside field 8 so older pages read the same). `Venue Rental`
and the item-level `Other` stay at full value: the letter includes venue rental on
venue catering she books, and `Other` is not named in the note. 2026 counts rentals
and add-ons at gross and is unchanged.

**Markup rate: placeholder.** 0.67 of the charge, from the worked example of a linen
costing $10 and charged at $30. Tripleseat has no cost field. Rebekah keeps a
spreadsheet backed by receipts; once it arrives, per-event costs replace the flat
rate for both rentals and add-ons. The page says the figure is a placeholder.

**Staff services.** Not named on either list in the letter and not excluded, so
they count at gross, matching 2026. No longer flagged as open on the page.

---

## 3. CALCULATION RULES

### Qualified sales

Qualified sales are the Tripleseat **menu item categories**, which sum exactly to
the `Event Actual` column on every row that has line detail. Build the figure
from the categories, not from `Event Actual`, so the composition is visible.

```
qualified = Menu
          + Beverages × (1 − liqShare × liqTax)
          + Rentals + "Rentals   Astorian"          [at gross, or × rentMargin]
          + Staff Services                           [if plan includes them]
          + Additional Items + Security + Valet     [at gross, or × rentMargin: 2027]
          + Venue Rental + Other(item category)
          + Production Fee                           [2027 only]
```

`Rentals` and `Rentals   Astorian` are summed into one rentals figure. Note the
three spaces in `Rentals   Astorian` — match the header exactly.

`Additional Items`, `Security`, `Valet`, `Venue Rental` and the item-level `Other`
are summed into a single "other categories" bucket in the payload (field 8). The
add-on part of it (`Additional Items` + `Security` + `Valet`) is also carried on its
own as field 17, so the 2027 plan can count it at the markup.

### Liquor tax adjustment

Deduct 5.36% of the `Beverages` column: an assumed 80% liquor share taxed at 6.7%.

For 2026 the 80% was a working assumption carried over from prior-year practice,
and the dashboard disclosed it as such. The 2027 letter states 5.36% of the
beverage line directly, which retroactively validates the arithmetic. Keep both
factors as separate constants so either can be revised.

### Exclusions

| Line | 2026 | 2027 |
|---|---|---|
| Production fee | Excluded | **Included** |
| Convenience fee | Excluded | Excluded |
| Sales tax | Excluded | Excluded |
| Liquor tax | Excluded | Excluded |
| Rental pass-through cost | n/a (gross) | Excluded (margin only) |

There is no service-charge column and no gratuity column in Tripleseat. The
production fee **is** the service charge on this book. Jackson does not bill a
separate gratuity.

### Discounts

Already netted out of the line items. **Do not subtract the `Discounts` column.**
Doing so double counts.

This was an inference until November 2026, when the `Discounts` column reappeared
in the export and it could be tested directly. The grand total reconciles on
nearly every row with discounts left alone, and breaks on four times as many rows
if discounts are subtracted. Re-run that comparison whenever the column is present.

### Qualification

An event counts once it **has taken place and been paid in full**. Implemented as:

```
isQual = Status === CLOSED && Amount Due <= 0
```

Events that have happened but still carry a balance stay in projected, not
qualified.

The 2027 letter adds a "deposit is received" condition. The ruling (November 2026)
is that paid-in-full subsumes it: if the client has paid the full balance, the
deposit question is moot, and payment is made only on completed events that are
paid for. This is deliberate and documented rather than an oversight — 98 of 121
qualified 2026 events showed a $0 deposit field, which reflects the field not
being populated rather than deposits not being taken. The residual risk is that
the condition is in writing and a literal audit against the letter would fail most
of the book.

### Stage classification

```
qualified (3) = CLOSED and no balance
definite  (2) = DEFINITE, or CLOSED with a balance outstanding
tentative (1) = TENTATIVE
prospect  (0) = PROSPECT
```

### Attribution

By **event date**, never payment date.

### Projection

Definite at 100%, tentative at 100%, prospect at 0%. Projected figures therefore
show a ceiling rather than a likely landing point, and the dashboard says so.

These weights are a reporting convention, not a plan term, and live as top-level
constants outside the `PLANS` table.

### Commission

Tiered, computed from the plan's `tiers` array of `[from, rate]` pairs. Each tier
runs from its own floor to the next tier's floor, the last to infinity.

```js
function commP(v, p){
  let c = 0;
  for (let i = 0; i < p.tiers.length; i++){
    const from = p.tiers[i][0], rate = p.tiers[i][1];
    const to = (i+1 < p.tiers.length) ? p.tiers[i+1][0] : Infinity;
    c += Math.max(0, Math.min(v, to) - from) * rate;
  }
  return c;
}
```

2026 is `[[1000000, 0.03]]`, which reduces exactly to the old flat formula.
2027 is `[[1000000, 0.03], [1300000, 0.04]]`.

**Commission accrues on cumulative sales, not per period.** A quarter's accrual is
the difference between commission on cumulative sales at the end of that quarter
and at the end of the previous one. A consequence worth knowing: because events
close late, a quarter's accrual keeps moving after the quarter ends. Q3 2026 read
$7,098.87 in November and $8,533.55 in December. This is structural, not an error,
and it matters at reconciliation time.

### Prospect

Excluded from the dashboard entirely by ruling (September 2026). Prospect is
weighted at zero in every projection, so excluding it moves no commission figure.
The reasoning was that this is a commission dashboard and pipeline is a sales
dashboard question, answered elsewhere on a different basis.

Revisit before the 2027 build: 35 of her 38 forward 2027 events are prospect, so
the 2027 view reads near-empty without it. The Events tab states the omission is
deliberate rather than a gap in the data.

---

## 4. SOURCE DATA: EXPORT AND PARSING

### The export

Tripleseat → Event Details Report → Custom → Customize → Columns.

| Group | Columns |
|---|---|
| Identity | Name, Owner, Date, Status, Type, Offsite Venue, Offsite Address |
| Financials | Event Actual, Event Grand Total, Amount Due, Deposit, Discounts, Sales Tax |
| Item categories | Menu, Beverages, Rentals, Rentals   Astorian, Venue Rental, Staff Services, Additional Items, Security, Valet, Other |
| Fees | Production Fee, Convenience Fee |

Pull the full calendar year plus all forward bookings, **with all statuses
including Prospect and Lost**.

Deselect every `* Forecast` column. They have been empty on every pull.

### Parsing rules

**Parse by header name, never by position.** The column count has been 54, 58 and
61 across pulls, and `Sales Tax` has moved position. A positional parser returns
wrong numbers without erroring.

**The export contains two columns both headed `Other`.** The first is a menu item
category and belongs in qualified sales. The second sits at grand-total level and
does not. Disambiguate by index of first and second occurrence, and **verify
empirically every month**: sum the item categories using the first `Other` and
compare to `Event Actual`. The correct choice produces near-zero mismatches; the
wrong one produces many. Print both counts in the build log.

**Encoding:** `utf-8-sig`.

**Currency:** arrives as strings with dollar signs, commas, and parentheses or a
leading minus for negatives. Strip and convert before any arithmetic.

### Reconciliation check

```
Event Grand Total  ==  Event Actual + Production Fee + Convenience Fee
                       + Other(grand total) + Sales Tax
```

with discounts **not** subtracted.

**Slice the result before judging it.** A raw count across all rows is
misleading. In the December 2026 pull, 37 of 670 live rows broke, which looks
alarming until sliced: the breaks concentrate in 2024 and 2025 rows that the
dashboard filters out anyway, and within the 2026 qualified set it was 3 of 148,
which is normal. Report breaks by year and by status, and judge on the qualified
slice only. If the qualified slice breaks heavily, the export configuration has
changed.

### Production fee is not a fixed percentage

Observed at 20%, 15%, 10%, 18%, 9% and zero across her events. That is not an
error. It did not affect 2026 qualified sales, since the fee was excluded either
way, but it **does** affect 2027, where the fee counts.

### Venue classification

`Offsite Venue` is blank on roughly 62% of her closed events. Her book is heavily
offsite and pantry work, so blank is not an error.

`Offsite Address` is the reliable classifier — blank on about 6%. Use it when
splitting in-house venue catering from offsite work. Match on venue name first,
then street number, with guards against ZIP-code false matches:

- The Astorian → 2500 Summer Street
- Le Tesserae → 2940 Riverby Road Suite 500 or F-500
- Aperitivo → 2940 Riverby Road Suite 500B or F-500B
- Jackson & Company → 707 Hawthorne Street

---

## 5. DATA QUALITY PASS — RUN EVERY MONTH

Surface findings before rebuilding. Do not silently correct anything at the
source-data level that belongs in Tripleseat.

**Confirm which statuses are present.** Prospect and Lost have been missing from
several pulls. Missing Prospect understates pipeline; the dashboard detects it and
adjusts its own wording.

**Past-dated events not yet CLOSED.** An event whose date has passed with a zero
balance has happened and been paid, but stale status keeps it out of qualified
sales. Flag these in a dedicated panel; never reclassify them. The fix belongs on
the source record. Counts have run between 3 and 11 per month.

**Cancelled events flagged only in the event name.** Search names for
`cancel|postpone|refund|resched|void`, case-insensitive. Remove any found.

**Zero-revenue tastings.** Drop them; they inflate event counts. Keep tastings
that carry real charges, which do occur.

**Test records.** Drop rows with zero value in every category, zero `Event Actual`
and zero `Event Grand Total` whose name matches `\btest\b`. A 2029-dated
"TS TEST" prospect row appeared in the December pull and would otherwise have
added an empty 2029 year button.

**Closed events with no deposit recorded.** Harmless under 2026 rules, since
qualification keys off paid-in-full. Relevant to the 2027 deposit condition.

**Discounts exceeding Event Actual.** Not an error given discounts are pre-netted,
but worth eyeballing.

**Negative balances and credits.** Around 10 per pull. Treated as paid.

**Rows with a total but no line detail.** These render as $0 qualified. Almost
always prospect rows. Count and report them.

**Offsite Venue blank rate.** Expect roughly two thirds. Do not treat as an error.

**Out-of-range dates.** Report anything before the scope floor or more than one
year beyond the current plan year.

---

## 6. DASHBOARD BUILD AND CONVENTIONS

### Technical

Single-file HTML with Chart.js from CDN. No build step. Must open locally and
deploy to Netlify unchanged. Markup, styles and script in one file.

Browser storage APIs are not available where this may be hosted; keep all state in
variables.

### Scope

Current plan year forward. Prior years are settled and come off, because the
threshold resets each January. The December 2026 export reached back to 2024 and
was trimmed to 2026+ at the payload stage.

### Structure

Two tabs: **Commission** and **Events**. No department or company-wide tab — a
company total plus an individual's number lets a reader derive everyone else's by
subtraction.

**Commission tab, in order:**
1. Unsettled-plan banner (only when `PLANS[year].settled` is false)
2. Held-events banner (only when held value exceeds the gap to threshold)
3. Year selector
4. Plan-year note
5. Four KPIs: qualified sales, commission earned, projected year end, pace
6. Progress-to-threshold rail with a today marker
7. Held-out events panel
8. Monthly revenue chart with cumulative qualified and projected lines
9. Earnings ledger with a grain toggle
10. Qualified revenue by category (doughnut)
11. Treatment of add-on charges (exclusions table)

**Events tab:** stage filter, year filter, and a table of every event with its
stage, blockers, qualified sales and excluded amount.

### Ledger

Grain follows the **payout cadence** of the selected year: quarterly for 2026,
half-year (H1/H2) for 2027. The monthly toggle shows revenue only — commission
does not accrue by month, so no commission columns appear in the monthly view.

The "Commission earned" column renders only when there is something in it, and
appears automatically once the threshold is crossed.

### Held-out events panel

Itemise only events with qualified value above zero. Zero-value ones are counted
in a sentence beneath rather than listed, because they carry no commission impact
and clutter the row leadership is meant to act on. They remain visible on the
Events tab with a "held" badge.

The filter is on value, not a hardcoded list, so new ones are picked up
automatically. The whole panel self-hides when empty.

If a trivially small stale event ever reads as noise, change the test from
`> 0` to a materiality floor around $100 rather than hardcoding exclusions.

### Prospect filter

The Prospect button on the Events tab renders only when prospect rows are present
in the payload. Otherwise it would return an empty table.

### Rules as constants

Plan rules are hardcoded as named properties in the `PLANS` table. **No
user-facing toggles for revenue rules.** A toggle invites people to produce
numbers that do not match the plan. Rules do reverse, so one property per rule
keeps a reversal to a one-line change.

### Numbers and their basis

Every number pairs with its own basis. Never place an actual figure beside a
projected figure derived from a different base.

The dashboard must state that figures will not match the Jackson sales dashboard,
which measures revenue as `Event Grand Total` and reads substantially higher for
the same book. Both are correct; they answer different questions.

### Tone of the page

Footnotes are plain. The exclusions table reads "Excluded." and "Excluded as tax."
and nothing more — this was an explicit request from the COO in September 2026,
on the basis that the audience already knows the terms. Detailed explanatory
paragraphs were removed from the footer at the same time.

The footer retains only: snapshot date, the letter-status line, the
mismatch-with-sales-dashboard note, and a working-estimates disclaimer.

**Do not name individuals in rulings recorded on the dashboard.** It goes to
leadership. Attribution belongs in email and in this document, not on the page.

---

## 7. DATA PAYLOAD FORMAT

One array per event, fixed field order. Keep this stable — the rendering code
indexes into it by a named constant map.

```
0  name                 8  other categories (incl. Venue Rental)
1  date (ISO)           9  production fee
2  venue index         10  convenience fee
3  type                11  sales tax
4  menu                12  status  0 tentative, 1 definite, 2 closed, 3 prospect
5  beverages           13  amount due
6  rentals (+Astorian) 14  held flag: past-dated, paid, not closed
7  staff services      15  event grand total
```

Venues are a separate deduplicated array; events carry the index.

Store beverages **gross**. The liquor adjustment is applied at render time, so the
plan controls it rather than the payload.

Store the production fee **always**, whether or not the plan counts it. The 2026
plan excludes it but the exclusions table still displays it, and the 2027 plan
counts it. Keeping it in the payload lets one payload serve both.

---

## 8. CONFIDENTIALITY

**One salesperson per file.** Filter to `Owner = Rebekah Wesley` **before**
generating the payload.

**Strip other employees at the data level, not the display level.** Anyone can
view source; hiding data behind a display filter is not hiding it.

**Never include** the `Owner`, `Contact` or `Managers` fields in the payload. They
are not needed for any calculation and they carry colleague and client names.

**Grep the finished file** against every owner name present in the export, not
just a remembered list. The December 2026 export carried 14 distinct owners.
Also grep contact names and check that any hit traces back to one of her own
event titles.

**Known false positives**, both verified harmless:
- "Tom Ford Beverages" — a client event, collides with a colleague surname.
- Her own name appears in the page `<h1>`. Expected.

A third, "Mallory's Shower," was a 2024 client event that collided with a
colleague's first name. It left scope when the dashboard was trimmed to 2026
forward. If the scope floor is ever lowered, it returns.

**Publishing.** Every version has been delivered as a file. Nothing has been given
a hosted URL. A link travels further than a file does, and this is one person's
compensation detail. If a link is ever wanted, that is a deliberate decision, not
a convenience.

---

## 9. MONTHLY REFRESH PROCEDURE

1. **Pull the export** with the columns in Section 4, all statuses, full year plus
   forward bookings.

2. **Verify the parse.** Confirm both `Other` columns are present and test the
   disambiguation empirically. Confirm no expected column is missing.

3. **Confirm which statuses are present** and report any missing.

4. **Run the data quality pass** (Section 5) and surface findings before
   rebuilding.

5. **Update the config block**: source path and snapshot date. The snapshot date
   propagates to the header, the footer, the `SNAPSHOT` constant, the quota rail's
   today marker and the pace KPI. Derive the previous date from the template's own
   `SNAPSHOT` constant and swap every prose instance of it — do **not** pattern-match
   on "a date", or the terms-confirmation date gets overwritten too.

6. **Rebuild** from the previous month's shipped file as template, replacing the
   payload and the dates.

7. **Verify** (Section 10).

8. **Confidentiality grep** (Section 8).

9. **Ship** as a file, with the headline figures in the caption.

---

## 10. VERIFICATION PROTOCOL

Three independent calculations must agree to the cent before shipping:

1. **The payload generator's own figures**, printed in the build log.
2. **A clean recalculation straight from the CSV**, written separately, not
   sharing code paths with the generator.
3. **A replay of the shipped file's own JavaScript logic against its own embedded
   payload**, parsed back out of the HTML.

For **structural changes** — anything touching the calculation functions, the
plan table or the rendering — also execute the page in a headless DOM (jsdom with
a stubbed `Chart` class defined before the page scripts run) and confirm zero
JavaScript errors, both year views rendering, and the ledger columns correct.
Reading the code is not sufficient; a refactor in November 2026 silently removed
the projection-weight constants and left a dangling reference that only execution
caught.

**Tier arithmetic is unit-tested** against the worked table printed in her own
2027 letter: $1.3M → $9,000; $1.5M → $17,000; $1.75M → $27,000; $2.0M → $37,000;
$2.35M → $51,000; $2.65M → $63,000. All six must match exactly, and the 2026
single-tier case must equal the old flat formula to within floating-point noise.

**After any refactor**, confirm the current year's qualified total and commission
are unchanged against the previously shipped file.

---

## 11. DECISION LOG

Every ruling and change, with its reason.

### August 2026 — first build
- Built to match an existing dashboard's layout and conventions as a design
  template. Formatting only; no figures or rulings carried across.
- Terms taken from the standard department plan language, since no letter for this
  book existed. Flagged prominently on the page.
- Staff services and rentals ruled **in**, on the reasoning that the exclusion list
  is closed at four items and neither appears on it. Noted that these run near 46%
  of qualified sales on this book, far higher than elsewhere, so the ruling moves
  this dashboard more than any other.
- Production fee ruled **out** as the service charge.
- Held-events panel created rather than reclassifying stale records, because the
  fix belongs on the source record.

### September 2026
- **Terms confirmed** by the COO on August 21: $1,000,000, 3%, quarterly, and
  profitability satisfied by pre-screening. Page updated from "unconfirmed" to
  confirmed-with-date, while still stating no countersigned letter exists.
- **Scope trimmed to 2026 forward.** Prior years are settled and the threshold
  resets each January. File dropped from 97KB to 53KB. Side effect: a name
  collision in a 2024 client event left scope.
- **Footnotes simplified** at the COO's request. Exclusions table reduced to
  "Excluded." and "Excluded as tax."; explanatory footer paragraphs removed.
  Three footer lines retained as non-terms: snapshot date, sales-dashboard
  mismatch, working-estimates disclaimer.
- **Held panel filtered to material events.** Zero-value stale records are counted
  in a sentence rather than listed. Filter is on value, not a fixed list.
- **Prospect ruled out of the dashboard.** Weighted zero in every projection
  anyway. Reasoning: this is a commission dashboard; pipeline is a sales dashboard
  question answered on a different basis. At the time the prospect data was also
  unreliable — 13 of 67 rows carried a total with no line detail.

### October 2026
- **Prospect filter button made conditional** on prospect rows being present,
  rather than always rendered. Previously it returned an empty table.
- **"Booked business only" note added** to the Events tab so an empty Q4 reads as
  a reporting scope rather than a collapsed book.
- **Fixed a string concatenation bug** in the Events tab note that rendered as
  "NaNLost business is excluded."

### November 2026 — the 2027 letter
- Letter dated October 30 arrives, signed by the COO, not yet countersigned.
- **Confirmed for 2026:** rentals and staff services both at gross. No change.
- **`PLANS` table refactor.** Flat constants replaced with one entry per plan year
  and one property per rule. Calculation functions became plan-aware. Verified
  2026 figures unchanged to the dollar.
- **Tiered commission function** replaces the flat formula, unit-tested against the
  letter's own worked table.
- **Ledger cadence follows the plan**: quarterly for 2026, half-year for 2027.
- **Unsettled-plan banner** renders from the plan's own `open` array.
- **Rentals at margin** agreed verbally for 2027: the upcharge counts, not the
  gross. Placeholder margin of 0.67 from the worked example.
- **Spreadsheet-plus-receipts accepted** as the rental cost mechanism. An earlier
  objection that a self-reported basis was a control weakness was withdrawn:
  third-party receipts are exactly the backing that answers it. The remaining
  issue is mechanical — the export cannot produce the number, so the figures must
  come from her each month.
- **Deposit condition ruled subsumed** by paid-in-full. Payment is made only on
  completed events that are paid for.
- **Production fee question resolved** for 2027: included, and the wording is
  identical across letters, so it is a template clause rather than a one-off. Also
  revised the read on 2026 — the older language plainly excluded service charges,
  so 2026 was most likely applied correctly and 2027 is a deliberate improvement,
  not a correction of an error.

### January 2027
- **Letter countersigned** by Rebekah on December 15, 2026, with the page 2 note
  putting add-ons (décor, valet, entertainment, ice sculptures, security) at markup
  only. Seb agreed (Marwah, Jan 1 2027).
- **Add-ons at markup in 2027**, same placeholder rate as rentals. 2026 unchanged
  (restore check against the Dec 27 page: 0 differences). On the Dec 31 data the
  2027 projection falls $2,525, from $129,593 to $127,069.
- **Staff services** at gross for 2027, no longer shown as open.
- **Known gap to check:** a separately built tracker in the sales competition
  project reads 2026 qualified $2,710,996 against this tracker's $2,704,967 at
  Dec 31 ($181 of commission). Tie it out before the Q4 statement.

### December 2026
- **Test-record filter added** after a 2029-dated "TS TEST" row appeared.
- **Reconciliation reporting sliced** by year and status, after a raw count of 37
  breaks proved to be 3 within the qualified set.
- **Prospect returned to the export** and the data is much cleaner — 2 of 67 rows
  lacking detail, against 13 of 67 in August. Kept out per the standing ruling;
  the Events tab now states the omission is deliberate.

---

## 12. REFERENCE FIGURES

For cross-checking a rebuild. All on the 2026 basis unless stated.

### 2026 progression

| Snapshot | Qualified | Commission | Held (material) |
|---|---|---|---|
| Aug 21 | $986,986 | $0 | $59,093 across 3 |
| Sep 1 | $1,046,549 | $1,396.46 | $24,577 across 2 |
| Oct 1 | $1,238,353 | $7,150.59 | $23,241 across 3 |
| Nov 1 | $1,348,049 | $10,441.48 | $50,665 across 2 |
| Dec 1 | $1,706,723 | $21,201.69 | $53,788 across 3 |

Sep through Dec rows were re-verified against the shipped files for those
months. The August row comes from the build log; that file was not retained.

### December 1, 2026 detail

- Qualified: **$1,706,722.98** across 136 events
- Definite $796,578.79 · Tentative $65,461.37
- Projected year end **$2,568,763.13** → $47,062.89 if everything closes and pays
- Quarterly accrual: Q1 $0 · Q2 $923.69 · Q3 $8,533.55 · Q4 $11,744.45
- Composition: staff services and rentals together about 44% of qualified sales

### Prior years (2026 basis, for the threshold conversation)

| Year | Qualified | Events | Status |
|---|---|---|---|
| 2024 | $2,195,635 | 147 | fully settled |
| 2025 | $3,085,513 | 215 | fully settled, no open balances |
| 2026 | $1,706,723 to date | 136 | ~$2.57M if all outstanding closes |

2025 at $1,000,000 and 3% would be $62,565. **This has not been verified against
payroll and there is no 2025 compensation letter**, so the basis is assumed, not
confirmed. Checking what she was actually paid in 2025 would also validate or
challenge the 2026 basis.

Do not compare 2025 final against 2026 to-date. The honest comparison is 2025
final against 2026 projected: $3,085,513 against $2,568,763, down about 17%.

### Venue versus offsite split

Classified on `Offsite Address`, which is blank on about 6% of closed rows
(`Offsite Venue` is blank on 62% and should not be used for this).

| Year | In-house venue catering | Offsite / pantry |
|---|---|---|
| 2025 | $1,774,727 (57.5%) | $1,310,786 (42.5%) |
| 2026 | $901,982 (52.8%) | $804,741 (47.2%) |

**This is the material fact for the 2027 threshold.** Her 2027 letter makes her
focus offsite catering, with venue catering credited only where she books it
herself. Strip in-house venue catering from her 2026 book and the comparable
figure is $804,741 — below the $1,000,000 threshold, earning nothing. The
threshold is reachable on the book she has now and probably is not on the book she
will have in January. Nobody has yet estimated what share of venue catering she
sources herself, which is the missing number.

---

## 13. OPEN ITEMS

**No countersigned 2026 compensation letter.** Her 2026 commission rests on a
verbal confirmation from August. The signed 2027 letter states it supersedes all
prior compensation discussions. That language is aimed at 2027, and the letter
credits revenue to the year the event takes place, so January should pay out on
2026 terms — but the asymmetry between a signed document and a remembered
conversation is worth closing with a written confirmation.

**Rental and add-on cost data.** Needed to replace the 0.67 placeholder with
per-event actuals, for rentals and add-ons both. Rebekah keeps the spreadsheet;
it must exist from January 1, and the build needs its format to read it.

**No January 2027 payout date in the 2027 plan.** Her Q4 2026 commission is
payable in January 2027 under the 2026 quarterly cadence. The 2027 letter replaces
that with twice-yearly payments starting July 2027, so the January payment she is
owed is not described anywhere in the document that governs from January 1.

**Q2 2026 commission of $923.69** was payable in July 2026 and no confirmation it
was paid has surfaced across five refreshes. Q3's $8,533.55 was payable in October.

**Quarterly accruals move after the quarter closes.** Q3 2026 read $7,098.87 in
November and $8,533.55 in December. Expect the same on Q4 and reconcile
accordingly.

**December 2026 close is the year's largest single risk.** As of December 1,
fifteen events remained open in December carrying $616,484 of qualified sales,
worth about $18,494 in commission, with a further $191,768 sitting on twelve
earlier events still carrying balances. Anything not closed and paid before the
books shut is worth nothing — the threshold resets January 1 and a 2026 event
cannot be credited to 2027.

**Prospect inclusion for 2027.** 35 of 38 forward 2027 events are prospect. The
2027 view reads near-empty without them.

**2027 threshold recalibration.** See Section 12.

---

## 14. REBUILD CHECKLIST

Someone starting from nothing, with an export and this document:

1. Parse by header name; handle the duplicate `Other`; verify empirically.
2. Filter to `Owner = Rebekah Wesley`.
3. Drop LOST, prospect (per ruling), cancel-keyword names, zero-revenue tastings,
   test records, and anything before the scope floor.
4. Build the payload in the Section 7 field order, beverages gross, production
   fee always included.
5. Set the `PLANS` table from Section 2.
6. Implement `qualP`, `exclP` and `commP` as in Section 3.
7. Render the eleven Commission-tab blocks and the Events tab from Section 6.
8. Run the three-way verification and the tier unit test from Section 10.
9. Run the confidentiality grep from Section 8.
10. Compare against the reference figures in Section 12.
