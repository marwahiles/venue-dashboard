# Mallory McNeill — Commission Tracker Rules

**Complete specification and decision record.**
Current as of the December 1, 2026 refresh. Supersedes the August 2026 project instructions.

This document exists so that someone who has never seen the tracker can rebuild it exactly, and so that
settled questions are not re-litigated. Several rules below took a full round of discussion to resolve and
one of them reversed twice. Where that happened, the history is recorded, because a fresh read of the
compensation letters will not reach the same answer on its own.

---

## 1. What this is

A single-file HTML commission dashboard for one salesperson, rebuilt on the first of each month from
Tripleseat exports. It goes to the salesperson and to company leadership.

It is a working estimate from event records. It is not a statement of amounts owed, and the dashboard says
so in its footer. Final commission is determined by the Company at reconciliation.

**One salesperson per file.** See §11.

---

## 2. People

| Person | Role | Relevance |
|---|---|---|
| Mallory McNeill | Subject of this tracker. 2026: catering sales, Jackson & Company. From 2027: Sales & Events Manager, The Astorian and Le Tesserae | The only person whose data belongs in this file |
| Sébastien Laval | COO, Lexington Union | Signs the 2027 letter; rules on ambiguities |
| Marwah Iles | Director of Sales (fractional) | Mallory reports to her and to Sébastien from 2027; owns this tracker |
| Dylan Flosi | Signed the July 3, 2024 letter | No longer with the company. Do not route questions to him |
| Rebekah Wesley | Offsite catering sales | Separate person, separate plan, **no tracker built**. Never seen her letter |
| Addie Ford, Courtney McCormack | Venue sales team | Mallory joins their plan structure in 2027 |
| Hamza Shaikh | HR Director | Appears as Tripleseat event owner on staffing placements. See §7 |

Corporate: Lexington Union is the parent (The Astorian, Le Tesserae, Aperitivo, Jackson & Company,
Parlor at Hawthorne, Tapestry). Jackson & Company is a d/b/a of White Glove Productions, LLC.

---

## 3. Plan terms

### 3.1 — 2026 plan year

**Source: compensation letter dated July 3, 2024.** Confirmed still current for 2026 in August 2026.

| Term | Value |
|---|---|
| Threshold | $1,000,000 per calendar year, resets each January |
| Rate | 3% of qualified sales above the threshold |
| Payout | Quarterly, first payroll of the following quarter |
| Scope | Catering only |
| Profitability gate | All events are pre-screened. Confirmed by the client — no margin test to apply in the dashboard |

The letter states that minimums and percentages are subject to revision at the start of each calendar year.

The letter's exclusion list names four items: **tax, service charges, credit card fees, gratuities.**
Only two of those four map to anything in the data. There is no "service charge" column and no gratuity
column anywhere in Tripleseat. See §5.3.

### 3.2 — 2027 plan year

**Source: compensation letter dated November 25, 2026. Countersigned by Mallory McNeill, December 2026.**
This is the executed plan for 2027. It supersedes an October 30, 2026 draft of the same letter, which was
never signed. The two differ in exactly two substantive ways; everything else is reformatting:

1. The guaranteed minimum moved from **50% to 75%** of final 2026 individual commission.
2. New language was added making clear the minimum is a floor, not an advance (quoted in §3.2.4).

| Term | Value |
|---|---|
| Base salary | $72,000 per year |
| Annual quota | $2,000,000 in Qualified Revenue |
| Rate | 2% of Qualified Revenue above quota |
| Payout | Twice yearly — July 2027 and January 2028 |
| Reports to | Marwah Iles, Director of Sales; Sébastien Laval, COO |

#### 3.2.1 — Qualified Revenue INCLUDES

- Venue rental fees
- Food and catering revenue for the events she books
- Beverage revenue, including bar packages
- **The standard 20% service charge, also referred to as the production fee, retained by the Company**
- Revenue retained by the Company from cancelled events

The production fee is named explicitly. This resolves, for 2027 only, the question that consumed most of
the 2026 build. See §5.3.

#### 3.2.2 — Qualified Revenue EXCLUDES

- Sales tax
- **Mixed beverage tax, calculated as 5.36% of the beverage line**
- Credit card and convenience fees
- Planner fees
- Discounts
- Any portion of consulting fees paid directly to the salesperson or consultant
- Refunded revenue
- Unpaid balances
- Write-offs or bad debt
- Complimentary services
- Internal company events

The 5.36% figure is stated as a rate in the letter. It was previously a working assumption we derived
(80% liquor share × 6.7% Texas mixed beverage gross receipts tax). The letter codifies it. See §5.2.

#### 3.2.3 — Conditions to qualify

All of:

- Contract is signed
- **Deposit is received**
- Event has taken place
- Client has paid in full
- Event meets Company profitability requirements as determined by management
- Event is properly recorded in CRM
- She is listed as lead salesperson in CRM

The deposit condition is new in 2027. It was not a condition in 2026, where 114 closed events had no
deposit recorded and it was harmless.

#### 3.2.4 — Guaranteed minimum

If 2027 Qualified Revenue reaches $1,000,000, the Company guarantees minimum 2027 commission equal to
**75% of final 2026 individual commission**, determined at the close of the 2026 commission reconciliation.
The dollar figure is confirmed in writing once 2026 closes.

Letter language, verbatim and important:

> This minimum is not an advance. It is not earned or paid on January 1, 2027, or at any time before the
> January 2028 payout date. It is measured against the individual commission you actually earn for 2027,
> and only any shortfall is paid. Commission earned in the July 2027 payment counts toward the minimum.

**The dashboard must present this as a floor, not as an addition.** A guaranteed-minimum figure sitting next
to $0 earned reads like money owed. It is not. The KPI sub-label says: "A floor, not an addition: only a
shortfall is topped up, in January 2028."

Team commission and the 2026 New Client Bonus are excluded from both sides of the guarantee comparison.

**Outstanding obligation.** The letter commits the Company to confirming the dollar figure to her in writing
once the 2026 reconciliation closes. That is a deliverable someone owes her in January, not something the
dashboard produces. The dashboard's figure is an estimate that moves with her 2026 total until 2026 closes.

#### 3.2.5 — Team commission

0.5% of Qualified Company Revenue above $10,500,000. Payable only if **both** the company exceeds the
threshold **and** she achieved her individual quota. If the company exceeds it and she has not met quota,
nothing is payable.

Not computed in the dashboard — it needs company-wide revenue, which would undercut §11. The dashboard
states that it exists and is additional.

#### 3.2.6 — Payment timing

- The quota is **annual, not half-yearly.**
- The July 2027 payment happens **only if the full $2,000,000 quota is reached by June 30.** It does not
  prorate to $1,000,000 for the half.
- If quota is not reached by June 30, nothing pays in July and the whole year pays in January 2028.
- Commission is not earned until the payout date. Active employment through that date is required.
- Clawback: if an event cancels, is refunded or is discounted after commission is paid, the Company may
  recover it from a later payment.

Most readers assume "paid twice a year" means two half-year bites. It does not. The ledger note says so.

#### 3.2.7 — 2027 transition rule

Verbatim intent from the letter:

- Revenue is credited to the calendar year in which the event **takes place**. For a cancelled event, the
  year in which it was **scheduled**.
- Events taking place in 2027 that she booked **before** January 1, 2027 are credited according to what she
  sold: catering revenue is credited to her; venue revenue is credited to her **only if venue was on her
  contract.** No other salesperson is credited on that revenue.
- That revenue counts toward her 2027 quota under the same structure as all other 2027 Qualified Revenue.

In practice, as of December 2026, none of her pre-2027 catering bookings carry venue on her contract, so
they are catering-credit only. Her venue-side bookings are all hers in full. Verified — see §7.2.

### 3.3 — 2028

No letter exists. 2027 terms are carried forward as a placeholder because she has events on the books for
2028. Replace when a letter is issued.

---

## 4. Revenue basis

### 4.1 — The formula

```
qualified revenue = max(0,
      Event Grand Total
    − Sales Tax
    − credit card / convenience fee
    − planner fee
    − (0.0536 × beverage line)
    − production fee        [2026 only, where the plan excludes it]
)
```

- **Discounts are already reflected in the Grand Total and are NOT deducted again.** See §5.4.
- `PLANNER_FEE = 0`. Planner fees are excluded by the plan but are not in any export, so figures run
  slightly high. Courtney's tracker estimates the effect at about 0.7% of the book. The dashboard discloses
  this.
- Clamp at zero so a credit-heavy row cannot go negative.

### 4.2 — Why this basis, and what it replaced

Through November 2026 the tracker summed line-item components instead:
`Event Actual + production fee − mixed beverage tax`, where Event Actual is the sum of the Tripleseat menu
item categories.

In December 2026 it switched to the subtractive Grand Total basis above, to match Courtney McCormack's
tracker, which is the method used for the actual payout (rebuilt from the 2025 payroll sheets).

The two agree closely, so no figures moved meaningfully:

| Book | Component basis | Grand Total basis | Difference |
|---|---|---|---|
| 2027 catering | $1,898,763 | $1,898,763 | $0 |
| 2026 catering | $2,056,610 | $2,059,158 | $2,548 |
| 2027 venue | $1,243,006 | $1,245,566 | $2,560 |

The Grand Total basis is preferred because it is the payout method, it is self-reconciling, and it
automatically includes anything in the grand total rather than requiring a judgment call on each new column
(see §5.5).

### 4.3 — Menu item categories

For reconciliation purposes, Event Actual on the Jackson export equals the sum of exactly these eight
columns, on every row, with no exceptions:

`Menu, Beverages, Rentals, Staff Services, Additional Items, Security, Valet, Other`

Assert this on her rows during every build. It has never failed on her data.

---

## 5. Settled line-item rulings

### 5.1 — Summary table

| Line | 2026 | 2027 | Notes |
|---|---|---|---|
| Production fee (20% service charge) | **Excluded** | **Included** | Reversed twice in 2026. See §5.3 |
| Convenience fee | Excluded | Excluded | 4% card surcharge |
| Sales tax | Excluded | Excluded | |
| Mixed beverage tax | Excluded | Excluded | 5.36% of beverage |
| Staff services | Included | Included | |
| Rentals (third party) | Included | Included | |
| Audio/visual | n/a | Included | In the grand total |
| Consulting packages | n/a | Included | $0 on her book; letter excludes only the portion paid to a consultant |
| Venue rental | n/a | Included | 2027+ only |
| Planner fee | Excluded | Excluded | Not in any export; `PLANNER_FEE = 0` |
| Gratuity | n/a | n/a | No such column exists in Tripleseat |

### 5.2 — Mixed beverage tax (5.36%)

80% of the beverage column is treated as liquor and carries the 6.7% Texas mixed beverage gross receipts
tax. Net effect: **5.36% of the beverage line.**

History: the 80% share was a working assumption, confirmed verbally by Sébastien Laval in August 2026. There
was a live question about whether to disclose the 80% on the dashboard — the argument for disclosing being
that Mallory can add up her own Tripleseat categories, find a gap, and have no way to explain it. The 2027
letter settled the question by stating 5.36% as a rate in the document, so the assumption no longer needs
defending. **Disclose it anyway.** It is the one deduction that does not tie to a Tripleseat column.

### 5.3 — Production fee: the full history

This is the single most contested rule in the tracker. Record of what happened, so it is not reopened:

1. **Initially excluded.** The 2026 letter excludes "service charges." The Production Fee column runs at
   exactly 20.00% of the menu item categories on 46 of her 48 revenue-bearing 2026 closed events, sits
   outside Event Actual, and lands in Grand Total alongside sales tax. That is a service charge in all but
   name.
2. **Briefly included**, on Sébastien's recollection that it had been included the prior year. This moved her
   2026 qualified revenue by $198,629 at the time and took her from $0 earned to $5,942.
3. **Removed again** when Sébastien confirmed it is in fact a service fee. **Excluded is correct for 2026.**
4. **Included from 2027**, named explicitly in the November 25, 2026 letter as "the standard 20% service
   charge, also referred to as the production fee, retained by the Company."

Two things worth knowing if this comes up again:

- There is **no column in Tripleseat named "service charge."** The Production Fee column is the only line
  that could be read as one. The 2026 letter's exclusion of "service charges" therefore excludes nothing
  else, and its exclusion of "gratuities" excludes nothing at all.
- The venue team's 2026 plan **included** a service charge, at **18%**, not 20%. Mallory's data computes at
  exactly 20.00%. One of those documents is stale. Unresolved — see §13.

### 5.4 — Discounts are pre-netted

Do **not** subtract the Discounts column. Doing so double counts. Verified three independent ways:

1. The 20% production fee computes to exactly 20.00% of Event Actual on discounted rows. If the discount
   were still pending it would read 17.4%.
2. On 29 of 31 closed, discounted, zero-balance events, Grand Total equals Event Actual plus fees plus tax
   with nothing subtracted. If the discount were outstanding, every one of those customers overpaid.
3. Five rows carry discounts larger than the entire Event Actual, which only makes sense if the discount is
   already applied.

### 5.5 — Items not named in an exclusion list are included

Applied consistently. The 2026 letter's exclusion list is closed at four items, so staff services and
rentals are in — no interpretation required. Same logic put A/V in for 2027 before the basis switch made it
automatic.

This matters because the venue team's 2026 plan excluded third-party rentals, consulting packages and A/V.
Mallory's letters do not. If her basis is ever reconciled to theirs, these three lines are where they differ.

---

## 6. Stages and projection weights

### 6.1 — Four stages

| Stage | Index | Definition |
|---|---|---|
| Prospect | 0 | Tripleseat status PROSPECT |
| Tentative | 1 | Tripleseat status TENTATIVE |
| Definite | 2 | Tripleseat status DEFINITE, **or** CLOSED while still carrying a balance |
| Qualified | 3 | CLOSED **and** Amount Due ≤ 0 **and** (from 2027) Deposit > 0 |

A closed event with an outstanding balance has happened, so it sits with the definites rather than falling
back to the bottom of the pile.

### 6.2 — Projection weights

| Stage | Weight | Source |
|---|---|---|
| Qualified | 100% | |
| Definite | 100% | |
| Tentative, catering-only booking | **100%** | Catering convention |
| Tentative, venue + catering on one contract | **90%** | Venue convention; matches Courtney's tracker |
| Prospect | **12.5%** | House convention, both sides |

**The tentative weight is per-booking, not per-year.** A 2027 book containing both kinds shows "90% / 100%"
in the Pipeline by stage table. This is correct, not a bug.

### 6.3 — Weight history

- Originally 90% for tentatives, copied from the venue dashboard.
- Moved to 100% at the client's request, on the stated basis that the Jackson sales dashboard used 100%.
  (The venue dashboard was the one at 90%; this was checked before changing anything.)
- December 2026: split by booking type as above, once Mallory began carrying both kinds.

### 6.4 — Prospects were invisible until December 2026

Every export before December 2026 **omitted PROSPECT status entirely.** This was a standing open item. Her
November 2027 projection of $1,679,465 was tentative and definite only.

When prospects appeared, counting them at 100% would have jumped her 2027 projection from $1.68M to $3.14M
in one month with no change in her selling. The 12.5% weight makes the step explainable and matches the
other dashboards. If anyone asks why her projection moved, this is the answer.

---

## 7. Scope: whose revenue counts

### 7.1 — By year

| Year | Scope |
|---|---|
| 2026 | Her catering book only. Combined venue + catering bookings are credited to the venue team |
| 2027+ | Venue and catering combined. Includes venue-side bookings where she is lead salesperson |

### 7.2 — The 2026 catering-only rule was verified, not assumed

98 of her 172 catering events sit at The Astorian or Le Tesserae, which looks like venue + catering. It is
not. Checked both directions:

- **Forward:** every venue-side row matching one of her catering events shows **$0 in the Catering column**,
  meaning the venue was contracted separately.
- **Backward:** of 91 genuine venue + catering deals across both venues for 2026–27, matching each one into
  her catering book produced four hits, all false positives — different couples sharing a date. **Zero real
  overlap.**

So the rule changed nothing in her numbers, and there is no double-counting risk. Re-verify if the venue
exports ever start showing catering dollars against events in her catering book.

### 7.3 — Attribution

**By event date, not payment date.** Revenue is credited to the calendar year the event takes place in. For
a cancelled event, the year it was scheduled.

### 7.4 — Revenue deliberately left out

- **Hamza Shaikh's staffing revenue** (~$44,000, 15 events, mostly a recurring Hotel Granduca weekly
  arrangement). Labor placement billed out, not sold catering. Left where it is. Moving it would change what
  Mallory is paid, so it must not happen as a data-cleanup decision.
- **Sébastien Laval's Tripleseat events** (23, only one with revenue, 14 at The Ismaili Center at $0). The
  pattern reads as operational or venue coordination ownership, not a sales book.
- **2024 and 2025.** The export now reaches back to 2024, adding 160 closed events. Plan terms for those
  years were never provided, and applying 2026 rules would produce commission figures that are not real.
  Client confirmed these are not needed.

---

## 8. Source exports

### 8.1 — The three reports

Pulled on the first of each month. These are the standard reports the client pulls for the whole team —
Mallory's tracker uses the same ones so her figures are comparable.

| Report | Covers | Has Event Id |
|---|---|---|
| Jackson Event Report | Catering (Jackson & Company) | **No** — removed Dec 2026 |
| Astorian Event Report | The Astorian venue | Yes |
| LT Event Report | Le Tesserae venue | No |

Pull the full history the report offers plus all forward bookings. Statuses arriving as of December 2026:
CLOSED, DEFINITE, TENTATIVE, PROSPECT, LOST.

### 8.2 — Columns required

**Jackson (catering):** Name, Status, Date, Owner, Type, Offsite Venue, Event Actual, Event Grand Total,
Amount Due, Deposit, Discounts, Sales Tax, Production Fee, Convenience Fee, and the eight menu item
categories (Menu, Beverages, Rentals, Staff Services, Additional Items, Security, Valet, Other).

**Astorian / LT (venue):** Name, Status, Date, Owner, Event Grand Total, Sales Tax, the second "Other"
column, Beverage, Service Charge, Amount Due, Deposit. Also useful: Venue Rental, Catering, Food, Staffing,
Misc/Rentals/Third Party, Hpd Officers, Audio/Visual, Consulting Packages.

### 8.3 — Parsing rules

These are not optional. Each one has caused or nearly caused a wrong number.

1. **Parse by header name, never by column position.** If anyone edits the saved report template, column
   order shifts silently and a positional parser returns wrong numbers without erroring. This has happened.
2. **Handle duplicate headers.** The Jackson export duplicates **Name, Status, Lost Reason and Other** — the
   second set belongs to a nested Lead block. Dedupe by appending `__1` to later occurrences. **The first
   occurrence is the event; the second is the lead.** Using the lead's Status would be catastrophic and
   silent.
3. **The second "Other" column.** In the venue exports it is the credit card fee. In the Jackson export it
   sits at grand-total level and is **empty across Mallory's entire book** — assert this, because the basis
   formula assumes it.
4. **Event Id is gone** from the Jackson and LT reports as of December 2026. Key on **Name + Date.** Verified
   unique across all 771 of her rows. **Assert no collisions on every build.** This is more fragile than an
   ID: if an event is renamed between pulls it reads as a different event.
5. **Encoding: `utf-8-sig`.** Currency arrives as strings with dollar signs and commas.
6. **Row filter:** keep rows where Name and Date are both present. (Previously `Event Id` notna.)

### 8.4 — Reconciliation checks

Run both on every build.

| Check | Expectation |
|---|---|
| Event Actual == sum of the eight menu item categories | **Zero failures on her rows.** Has never failed. Assert it |
| Event Grand Total == Event Actual + Production Fee + Convenience Fee + Sales Tax + second Other | A handful of failures across the full export is normal. In Dec 2026: 104 of 2,216, concentrated in LOST rows and 2024–25. **Her rows were clean.** If many of *her* rows fail, the export config changed |

---

## 9. Monthly data quality pass

Run before rebuilding. Surface findings to the client rather than silently correcting them.

| Check | Action | Seen in Dec 2026 |
|---|---|---|
| **LOST status** | Exclude | 245 of her 771 rows. 173 carry outstanding balances totalling six figures — if LOST ever stops being filtered, the numbers break badly |
| **Cancelled events flagged only in the event name** | Search names for `cancel\|postpon\|refund\|resched\|void`. Remove | 6. Three sat live in Tripleseat with TENTATIVE status for months. They reappear in every export until someone marks them lost |
| **Past-dated, paid in full, not CLOSED** | Flag to the client. **Do not reclassify silently** | Recurs monthly. Chasing these down is the single highest-value thing the client does with this report — it moved $52,491 into qualified revenue in one month |
| **Zero-revenue tastings** | Drop. Keep tastings that carry real charges — they exist | 213 dropped |
| **Closed events with no deposit** | Harmless in 2026. From 2027 it is a qualification condition and shows as a blocker | 4 of her 2027 events, all prospects |
| **Discounts exceeding Event Actual** | Not an error, given §5.4. Eyeball it | 6 |
| **Negative balances / credits** | Note them | 9 |
| **Empty columns** | Deselect from the saved report if possible | ~12, including all Forecast columns |
| **Offsite Venue blank** | Not an error. Her book is partly offsite | Common |
| **Confirm which statuses are present** | A missing status silently understates the pipeline | PROSPECT was missing for four months |

---

## 10. Dashboard conventions

### 10.1 — Build

- Single self-contained HTML file. Chart.js from CDN. No build step. Must open locally and deploy to Netlify
  unchanged.
- Plan rules live as **named constants at the top of the script**, one per rule. No user-facing toggles for
  revenue rules — a toggle invites people to produce numbers that do not match the plan. Rules do reverse, so
  one constant per rule keeps a reversal to a one-line change.
- Year selection switches the **rule set**, not just the data. `planFor(year)` returns the plan; years past
  the last defined plan fall forward, not back.

### 10.2 — Layout

Two tabs: **Commission** and **Events**. No department or company-wide tab — a company total plus her own
number lets a reader derive everyone else's by subtraction.

Commission tab, in order:

1. Note bar stating the year's terms in plain language
2. Four KPIs: Qualified revenue, Commission earned, Projected year end, and either Pace (2026) or Guaranteed
   minimum (2027)
3. Quota rail, segmented by stage at **weighted** value, with a pace marker for the current year
4. Monthly chart: stacked bars by stage at face value, plus cumulative qualified and cumulative projected
   lines
5. Earnings ledger, with a period/monthly toggle
6. **Pipeline by stage** table: face value, weight, counted in projection
7. Treatment of add-on charges

### 10.3 — Ledger

- Periods follow the **payout cadence**: quarters in 2026, half-year payment periods in 2027.
- A **Monthly** toggle shows revenue only. Commission does not accrue by month, so no commission columns
  appear in the monthly view.
- The **Commission earned** column renders only when there is something in it, and appears automatically
  once the quota is crossed.
- **Every number pairs with its own basis.** Never place an actual figure beside a projected figure derived
  from a different base. An early version put $0 qualified sales next to $12,020 of projected commission and
  it read as nonsense.

### 10.4 — Required disclosures

The footer carries, in this order:

1. Snapshot date and which exports it came from
2. Both letter dates (July 3, 2024 for 2026; November 25, 2026 for 2027)
3. What changes between the years — catering only with the service charge out, versus combined with it in
4. The revenue basis, including that discounts are already in the grand total
5. "Working estimates from event records, not a statement of amounts owed"

Elsewhere on the page:

- **It will not match the Jackson sales dashboard.** That report measures revenue as Event Grand Total and
  includes definite business, reading roughly 40% higher for the same book. Both are correct; they answer
  different questions. Say so, because someone will put the two side by side.
- **Planner fees are excluded by the plan but absent from the export**, so figures run slightly high.
- **Team commission exists and is additional**, and is not shown here.
- The guaranteed minimum is **a floor, not an addition**.

### 10.5 — Tone

- **Do not name individuals in rulings recorded on the page.** It goes to leadership. Attribution belongs in
  email, not on the dashboard. An earlier version named the COO and the date of his ruling on the production
  fee; this was removed at the client's request, including from the code comments, because view-source is
  trivial.
- Keep treatment notes to one word where one word does the job. "Excluded." not "Excluded as a service fee
  per the ruling of…".

---

## 11. Confidentiality

1. **One salesperson per file.** Filter to `Owner == 'Mallory McNeill'` before generating the payload.
2. **Strip other employees at the data level, not the display level.** Anyone can view source. Hiding data
   behind a UI filter is not hiding it.
3. **No company-wide totals**, for the same reason.
4. **Grep the finished file for colleague names before sending**, including code comments and unused fields
   such as Contact. Note that client first names collide with colleague names — Courtney, Emily, Morgan,
   Vanessa, Rebecca, Dani and Addie have all appeared in event titles. Check the context of every hit rather
   than counting them.
5. **Compensation terms differ between salespeople and are not to be compared.** The client has stated that
   Mallory and Rebekah should not see each other's status.

---

## 12. Verification before shipping

Every build, all three:

1. **Independent recompute from the raw CSV.** Recalculate qualified revenue, earned and projected in a
   separate script that does not share code with the dashboard, and match the figures to the dollar.
2. **Headless render of every year tab.** Evaluate the script blocks with a stubbed DOM and confirm each
   year's KPIs, ledger and tables render without error. A year tab silently throwing is otherwise invisible.
3. **Leak check.** Grep for every colleague name. Inspect the context of each hit.

---

## 13. Open items

| Item | Status |
|---|---|
| **Rebekah Wesley's letters** | Never seen, 2026 or 2027. Her 2026 terms were reported as matching Mallory's, after an earlier report that they were more favourable. No tracker built. She runs offsite catering, so the 2027 venue/catering merge may not reach her at all |
| **Addie and Courtney's 2027 letters** | Never seen. Their 2026 basis included an **18%** service charge and excluded third-party rentals, consulting packages and A/V — none of which matches Mallory's 2027 letter. The three may not be on the same basis despite being on the same team |
| **18% vs 20% service charge** | Unresolved. Venue 2026 plan says 18%, Mallory's 2027 letter says 20%, her data computes at exactly 20.00%. Either the charge rose or one document is stale |
| **2026 New Client Bonus** | The 2027 letter references it as excluded from the guarantee comparison. Mallory's 2026 letter never mentioned one and the tracker has never calculated one. If she is owed it, her 2026 total is understated. It does not affect the guarantee either way |
| **Cancellation revenue** | Counts as Qualified Revenue from 2027, credited to the year the event was scheduled. Retained amounts are not in the export. Her two cancelling 2027 events show $39,407 of balance due between them; whatever the company actually retains is revenue she should be credited for. Needs a figure from accounting |
| **Planner fees** | Excluded by the plan, absent from every export. Courtney's tracker estimates the effect at ~0.7% of the book |
| **Cancelled events live in Tripleseat** | Three have sat with TENTATIVE status, flagged only by a word in the event name. They are stripped by name match, which works but is fragile — if a name is edited to drop the word, the revenue silently flows back into her projection |
| **Stale DEFINITE statuses** | Recur every month. Worth a standing ask to the sales team rather than a monthly catch |

---

## 14. Decision log

Chronological, so a reader can see which way a question was settled and why.

| When | Decision |
|---|---|
| Aug 2026 | Qualified sales = Tripleseat menu item categories. Confirmed Event Actual equals their sum on every row |
| Aug 2026 | Discounts are already netted out. Do not subtract again — verified three ways |
| Aug 2026 | Staff services and rentals count. The exclusion list is closed at four items |
| Aug 2026 | Qualification = event has taken place **and** client paid in full |
| Aug 2026 | Liquor tax deduction: 80% of beverage at 6.7%, net 5.36%. Confirmed verbally by the COO |
| Aug 2026 | Tentatives moved from 90% to 100%, to match the Jackson sales dashboard |
| Aug 2026 | Production fee **included**, on the COO's recollection of prior-year practice |
| Aug 2026 | Production fee **excluded** again, on the COO's confirmation that it is a service fee. Final for 2026 |
| Aug 2026 | Liquor tax applied at 5.36% and disclosed |
| Aug 2026 | Footnotes simplified to one word per line; individual names removed from the page and from code comments |
| Oct 2026 | Monthly ledger view added, revenue only — commission does not accrue monthly |
| Oct 2026 | Projected column ordered ahead of earned, then the earned column hidden until it has a value |
| Nov 2026 | 2026 scope confirmed catering-only. Verified zero overlap with venue + catering bookings, both directions |
| Nov 2026 | 2027 plan built from the signed letter: $2M at 2%, venue + catering, production fee in, paid twice yearly, deposit gate, guaranteed minimum |
| Nov 2026 | Our 5.36% assumption found codified as a stated rate in the 2027 letter |
| Dec 2026 | Export format changed — Event Id removed, LOST and PROSPECT now included, history back to 2024. Switched to Name + Date as key |
| Dec 2026 | Prospects weighted at **12.5%**. They had never appeared in an export before |
| Dec 2026 | Revenue basis switched to Courtney's subtractive Grand Total method. Agrees with the component method to within 0.2% |
| Dec 2026 | Tentative weight split by booking type: 100% catering-only, 90% venue + catering |
| Dec 2026 | 2024 and 2025 excluded. No plan terms for those years |
| Dec 2026 | Guarantee updated from 50% to 75% per the November 25 letter, and relabelled as a floor rather than an addition |
| Dec 2026 | Mallory countersigned the November 25, 2026 letter. 2027 terms are executed and settled |

---

## 15. Current figures

As of the December 1, 2026 snapshot, for reference when checking a rebuild.

| | 2026 | 2027 | 2028 |
|---|---|---|---|
| Qualified revenue | $1,520,880 | $0 | $0 |
| Commission earned | $15,626 | $0 | $0 |
| Projected year end | $1,668,096 | $1,068,392 | $116,602 |
| Projected commission | $20,043 | $0 | $0 |
| Guaranteed minimum | — | $15,032 | — |

Payload: 171 rows (143 catering, 28 venue). Removed from source: 245 lost, 6 cancelled, 213 zero-revenue
tastings, 164 pre-2026 catering events.

Constants: `MBT = 0.0536`, `PLANNER_FEE = 0`, `W_PROSPECT = 0.125`, `W_TENT_CATERING = 1.00`,
`W_TENT_VENUE = 0.90`, `SNAPSHOT = 2026-12-01`.

---

## 16. The January refresh

Three things make January different from any other month:

1. **2026 closes.** The final 2026 commission figure sets her 2027 guaranteed minimum at 75%, so every
   stale-status event cleaned up before year end is worth 75 cents on the dollar to her 2027 floor. Chase
   the open items in §9 before the final pull.
2. **The threshold resets.** Her 2027 qualified revenue starts at zero and the quota doubles to $2,000,000.
3. **The 2027 letter is executed**, so the terms are settled — but it had already been reissued once before
   signature, so confirm nothing supersedes it before rebuilding, and keep the date in the footer.
4. **Someone owes her the guarantee figure in writing** once the 2026 reconciliation closes. See §3.2.4.
