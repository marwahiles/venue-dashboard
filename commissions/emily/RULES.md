# Emily McDonald Commission Tracker: Rules and Rebuild Guide

Last updated: December 6, 2026 (reflects the December 1, 2026 Tripleseat export)
Owner: Marwah Fawcett Iles, Fractional Director of Sales, Lexington Union

This document records every rule, decision and adjustment made while building Emily's commission tracker, so someone new can rebuild it exactly and update it each month.

---

## 1. Purpose and audience

1. The dashboard is for Emily. It shows her own progress toward commission under her compensation letter.
2. Analysis of whether the plan is fair or reachable does not go on the dashboard. That goes to the leadership team separately, by email.
3. Tone on the dashboard stays positive and factual. It shows progress and what is still to go, never what she is "short."
4. Emily is scored exactly the same way as the rest of the sales team (Courtney's tracker is the reference model).

---

## 2. Plan terms (from the signed compensation letter)

Source: Emily McDonald compensation letter, effective August 9, 2026, signed August 10, 2026.

| Term | Rule |
|---|---|
| Venues covered | Aperitivo and Parlor at Hawthorne |
| Commission rate | 2% of combined qualified revenue above $850,000 |
| Condition 1 | Combined Aperitivo + Parlor qualified revenue of at least $850,000 |
| Condition 2 | At least $500,000 from Aperitivo |
| Condition 3 | At least $350,000 from Parlor |
| All-or-nothing | All three conditions must be met for anything to pay. Miss one and commission is $0 for the year. |
| Plan year | "2026 calendar year" |
| Payout | Q1 of the following year, only to employees still active at payout |
| Clawbacks | Cancelled, refunded or discounted events may be deducted from a later payment |
| Threshold adjustment | Management may reduce either venue minimum at its discretion, especially while Parlor is getting established. This clause does not cover the $850,000 combined threshold. |
| New client bonus | 2% on first events from clients Emily originates, paid even if quota is missed. Shows $0 until an origination list exists. |
| Team commission | None. Emily's letter has no team or company-wide commission (unlike Courtney's 0.5% over $6.5M). Do not include a team section or Company tab. |
| Event requirements | Each event must meet profitability requirements, be properly recorded in the CRM, and not be an internal company event (including anything created directly by Aperitivo). These cannot be fully checked from the export and are noted in the footer. |
| 2027 | Leadership is issuing a 2027 letter with the same terms. The tracker applies identical terms to 2027, labeled "pending the 2027 letter." |

---

## 3. Data sources

1. **Tripleseat event export for the Le Tesserae location** (file names used so far: `events_21.csv`, `LT_Events_11.1.csv`, `LT_Event_Report_12.1.csv`). Aperitivo rooms live under the Le Tesserae location, so this is the main file.
2. **Tripleseat event export for The Astorian location** (`Astorian_Event_Report_12.1.csv`). Check it for Emily's events each month, but Astorian events are excluded (see Section 4).
3. **Parlor at Hawthorne:** no Parlor events have appeared in any export yet. If Parlor is set up as its own Tripleseat location, that export is needed too.
4. Remove the "Grand Total" summary row before processing.
5. Money columns are text like `$1,234.56`. Strip `$` and commas and convert to numbers. Blank means 0.
6. Guest counts can contain commas. Strip them before converting.

### Columns used

| Purpose | Column in current export | Older export name |
|---|---|---|
| Event name | Name | Name |
| Lead salesperson | Owner | Owner |
| Status | Status | Status |
| Event date | Date | Date |
| Room(s) | Rooms | Rooms |
| Guest count | Guests | Guests |
| Client contact | Contact | Contact |
| Lead source | Campaign Source | Source |
| Event grand total | Event Grand Total | Event Grand Total |
| Sales tax | Sales Tax | Sales Tax |
| Credit card fee | Other.1 (the second "Other" column, after Service Charge) | Other.1 |
| Beverage total | Beverage | Beverage |
| Discount memo | Discounts | Discounts |
| Balance due | Amount Due | Amount Due |
| Booking created | Date Created | Booking.Date Created |
| Closed out | Closed Date | Booking.Closed Date |
| Contract signed | Definite Date | (not used originally) |

Note: there are two columns named "Other." The credit card fee is the last one (pandas reads it as `Other.1`). Verified against known events, e.g. Cerris Systems card fee $625.47.

---

## 4. Which events count

An event is included when all of these are true:

1. **Owner is exactly "Emily McDonald."** Owner variants such as "*Emily McDonald" and "NO - Emily McDonald" are excluded (so far these have only been on lost events; flag them for cleanup in Tripleseat).
2. **Status is CLOSED, DEFINITE or TENTATIVE.** LOST and PROSPECT are excluded. This matches the team dashboards, which never count prospects.
3. **Event date is in 2026 or 2027.** Each event counts in the year of its event date.
4. **Room:**
   - "Aperitivo" counts as Aperitivo.
   - Any Le Tesserae room, or a combination such as "Aperitivo, Le Tesserae," also counts as Aperitivo. Decision: Le Tesserae and Aperitivo are in the same building, so they count toward both the Aperitivo $500K minimum and the $850K combined total.
   - Any room containing "Parlor" counts as Parlor.
   - The Astorian is excluded (different building, not in her plan). Example: Prometheus Studios Filming, March 23, 2026, $3,000 at the Astorian, not counted.

### Counting period decision

- **Count by event date, for the full calendar year.** All 2026 events count, including events held before the August 9 letter date. Counting restarts January 1, 2027.
- This was raised with leadership as an open question. The difference: including pre-letter events adds about $91,000 to her 2026 qualified revenue. Other readings considered and not used: only events held on or after August 9, or only events booked on or after August 9.
- Events held before August 9 are tagged "held before Aug 9" on the Events tab so the split is visible.
- If leadership decides otherwise, change the counting rule and re-run.

### Internal events

Internal company events do not count. The export cannot identify them. Events previously flagged for leadership to confirm: Candace Metz Photo Session ($500) and Basil Hayden Cognac Launch. The Chirados Tasting (December 15, 2026, DEFINITE at $0) should also be confirmed. Until confirmed, they stay in.

---

## 5. Qualified revenue formula

For each event:

```
qualified revenue = max(0, Event Grand Total − Sales Tax − Credit Card Fee − (Beverage × 0.0536))
```

- 0.0536 is the mixed beverage tax: 80% of beverage treated as liquor × 6.7% tax rate (confirmed in August, same as the team).
- Discounts are already reflected in the grand total. Do not deduct them again. The discount amount is shown on the Events tab for information only.

---

## 6. Status logic

Each event gets five flags, stored as a bitmask:

| Bit | Value | Meaning | Rule |
|---|---|---|---|
| 1 | 1 | Contract signed | Status is DEFINITE or CLOSED |
| 2 | 2 | Deposit received | Status is DEFINITE or CLOSED |
| 3 | 4 | Event executed | Event date is before the snapshot date |
| 4 | 8 | Paid in full | Executed and Amount Due ≤ $0.01 |
| 5 | 16 | Closed out | Status is CLOSED and paid in full |

Status shown:

| Status | Rule | Pill color |
|---|---|---|
| Qualified | All five flags set (value 31) | Green |
| Contracted | Flags 1 and 2 set, not all five | Blue |
| Tentative | Anything else | Amber |

Only qualified revenue pays commission.

Blocker text shown under the status pill on the Events tab, first applicable:
- "contract unsigned" (flag 1 missing)
- "no deposit recorded" (flag 2 missing)
- "not yet executed" (flag 3 missing)
- "balance outstanding" (executed but not paid), with the amount due in parentheses
- "paid but not closed out in Tripleseat" (paid but status not CLOSED)

---

## 7. Projection rule

Scored the same as every other team dashboard (and the executive dashboard):

```
projected = qualified × 100% + contracted × 100% + tentative × 90%
```

Projected commission runs the plan test on projected Aperitivo and projected Parlor figures. Earned commission runs it on qualified figures only.

---

## 8. Year-end close-out flag

- A contracted event dated within 28 days of December 31 is flagged "close-out may fall in January."
- 28 days is the 90th percentile of (Closed Date − event date) for 2026 CLOSED events. Recalculate it on each update; keep it if it doesn't change meaningfully.
- These events still count in the year of their event date. The yellow note box states how many there are and their total.

---

## 9. Dashboard layout (current, approved version)

Single self-contained HTML file. Chart.js 4.4.1 loaded from `https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js`. Styling copied from Courtney's tracker, plus small additions for the three progress bars (`.rail-row`, `.rail-head`, `.chk.ok`, `.chk.no`). `<meta name="robots" content="noindex, nofollow">` in the head.

Colors: Qualified #185FA5, Contracted #378ADD, Tentative #EF9F27, pace line #D3D1C7, cumulative line #1a1a18, earned money #0f6e56. Green credit box background #e8f3ee with text #14532d. Yellow note box uses the `note-bar warn` style.

### Header
- Title: "Emily McDonald"
- Subtitle: "Commission tracker · Aperitivo & Parlor at Hawthorne · Tripleseat snapshot [Month D, YYYY] · 2026 plan terms"
- Two tabs: **Commission** and **Events**

### Commission tab, top to bottom

1. **Year buttons:** 2026 and 2027. No counting-period buttons.

2. **Grey intro box** (exact text):
   > **How you earn:** 2% on combined Aperitivo and Parlor qualified revenue above $850,000, once Aperitivo reaches $500,000 and Parlor reaches $350,000.
   > **What counts:** events you lead that have run and been paid in full, net of sales tax, card fees and beverage tax. Projections count signed events at 100% and tentatives at 90%. [Qualified] [Contracted] [Tentative] pills

3. **Green credit box** (2026 view only, hidden in 2027), two lines:
   > **You started selling Aperitivo full time in September.** Since then you've signed [N] events worth $[X], including [monthly detail].
   > **Your 2026 so far:** [A] of Aperitivo's [B] events this year, [C]% of the venue's event revenue across all bookers.

   - Line 1 is hand-updated each month. Count Emily's CLOSED and DEFINITE events with a Definite Date on or after September 1, 2026, and sum their qualified revenue. Monthly detail is by Definite Date month. Current text (Dec 1): "Since then you've signed 18 events worth $132,877, including 8 in October and 6 in November." If a month becomes her best, it can say "your strongest month yet."
   - Line 2 compares like for like: A = Emily's 2026 events in the "Aperitivo" room only (Le Tesserae rooms excluded here). B and the revenue base = all bookers' 2026 events in the "Aperitivo" room only, status CLOSED, DEFINITE or TENTATIVE (the AP_ALL constant). C = Emily's Aperitivo-room qualified revenue ÷ AP_ALL revenue.

4. **Yellow note box:**
   - 2026: "**2026 plan year:** all events dated in 2026 at Aperitivo and Parlor where you are lead salesperson." Plus, when any exist: "**Close-out timing:** [n] December events ($[x]) run close enough to year end that payment and close-out could land in January. They are counted here by event date."
   - 2027: "**2027 assumes the same terms as 2026**, pending the 2027 letter. [n] events on the books so far. Your events typically book about six weeks out, so 2027 will fill in from late this year." (Says "No 2027 events on the books yet." when there are none.)

5. **Four KPI cards:**
   | Card | Value | Subtext |
   |---|---|---|
   | Qualified to date | qualified total | "[n] events run, paid in full and closed out" |
   | Projected for the year | projected total | "$[contracted] contracted at 100% · $[tentative] tentative at 90%" (tentative part only if any) |
   | Progress to $850K goal | projected ÷ 850,000 as % | "Aperitivo at [x]% of $500K · Parlor at [y]% of $350K" |
   | Projected commission | projected commission | "$[earned] earned so far · assumes contracted collects in full and tentative converts at 90%" |

6. **Progress card** titled "Progress to the three thresholds": three stacked bars (Aperitivo minimum $500K, Parlor minimum $350K, Combined threshold $850K). Each bar shows qualified, contracted and tentative segments. Label: "[name] · $[qualified] qualified · $[projected] projected, of $[target]". Chip on the right: "Met" (green) once qualified reaches the target, otherwise "[projected ÷ target]% of goal" (grey). A thin black "Today" marker sits at the fraction of the year elapsed. Legend underneath.

7. **Chart card** titled "Revenue by event month, Aperitivo and Parlor combined": stacked monthly bars (qualified, contracted, tentative) on the left axis; on the right axis (fixed 0 to $850K) a solid cumulative projected line (tentative at 90%) and a grey even-pace line rising to $850K by December. No monthly table under the chart.

8. **Earnings ledger** (full width) with columns "Earned to date" and "Projected at year end":
   - Individual commission row, with notes such as "$[x] to go to $850K combined," "Aperitivo: $[x] to go," "Parlor: $[x] to go," or "$[x] above $850K × 2%" once met.
   - New client bonus row: $0, "No events flagged as originations yet" / "Needs an origination list."
   - Total row.
   - Note under the table: "Paid in Q1 of the following year, and only to employees still active at payout. Cancelled, refunded or discounted events may be deducted from a later payment. Management may, at its discretion, reduce either venue minimum, particularly while Parlor is getting established."

### Events tab
- Year buttons (2026, 2027), venue buttons (All venues, Aperitivo, Parlor), status buttons (All, Qualified, Contracted, Tentative).
- Le Tesserae events display as "Aperitivo" and appear under the Aperitivo filter. There is no Le Tesserae button.
- Columns: Event date; Event (with contact and guest count underneath); Venue (with lead source underneath); Booked (created date, with "closed [date]" underneath when closed); Qualified revenue (with "$[total] total, less $[tax + fee] tax and card fee, less $[x] beverage tax" and any discount "already in the total" underneath); Status (pill, blockers, and flags "held before Aug 9" or "close-out may fall in January").
- Sorted by event date. Totals row with event count and qualified revenue.
- Empty states: "No 2027 events on the books yet." / "No Parlor events on the books yet." / "No events match these filters."

### Footer
"Built from the Tripleseat export of [Month D, YYYY]. 2026 terms per the compensation letter of August 9, 2026, signed August 10, 2026. 2027 assumes the same terms, pending the 2027 letter." Then: "Working estimates from event records, not a statement of amounts owed. The letter also requires that each event meets profitability requirements, is properly recorded in CRM and is not an internal company event, none of which can be fully checked from the export. Final commission is determined by the Company after events are closed out and reconciled."

---

## 10. Things deliberately removed (do not add back)

These were built at some point and removed on purpose:

1. "What the thresholds require" section (events needed at average size). Moved to the leadership email.
2. Threshold check panel. Removed.
3. Counting-period buttons (all 2026 / held from Aug 9 / booked from Aug 9) and the "counting period is not defined" note. Leadership material only.
4. Liquor tax summary line under the progress bars.
5. Monthly table under the chart (the chart covers it).
6. The phrase "scored the same as the other sales dashboards."
7. The words "short" and "gap" anywhere. Use "% of goal" and "to go."
8. Le Tesserae as a separate venue label or filter, and any "outside plan / not counted" notes for Le Tesserae.
9. Company tab and team commission section (not in her plan).
10. "Verbal confirmation" note from Courtney's file (Emily's letter is signed).
11. An early version that excluded tentatives from the projection. Tentatives are always 90%, like the team.

---

## 11. Data structure inside the HTML

Events are embedded as a JavaScript array `EV`. Each row has 16 fields:

```
[id, name, contact, venue, event date (YYYY-MM-DD), beverage, grand total,
 sales tax, credit card fee, discount memo, status flags, source,
 amount due, booked date, closed date, guests]
```

Venue codes: 0 = Aperitivo, 1 = Parlor at Hawthorne, 2 = Le Tesserae room (displayed and counted as Aperitivo).

Key constants to update each month:

| Constant | Meaning | Dec 1, 2026 value |
|---|---|---|
| `SNAPSHOT` | Export date | 2026-12-01 |
| `AP_ALL` | All-booker 2026 Aperitivo-room events: count, qualified revenue, average, median, average guests | 37, $344,299, $9,305, $7,642, 58 |
| `CLOSE_P90` | Close-out flag window in days | 28 |
| `EFFECTIVE` | Letter effective date (for the "held before Aug 9" tag) | 2026-08-09 |
| `COMBINED`, `MIN_AP`, `MIN_PA`, `RATE` | Plan terms | 850000, 500000, 350000, 0.02 |
| `W_TENT` | Tentative weight | 0.90 |
| `BEV_TAX` | Beverage tax factor | 0.80 × 0.067 |

The Aperitivo figure is the sum of venue codes 0 and 2. Parlor is venue code 1. Combined is all included events.

---

## 12. Monthly update procedure

1. Get the new Tripleseat exports (Le Tesserae location, Astorian location, and Parlor if it exists).
2. Filter Emily's events using Section 4 and rebuild the `EV` array.
3. Set `SNAPSHOT` to the export date and update the header and footer dates.
4. Recalculate `AP_ALL` and `CLOSE_P90`.
5. Recount the "since September" signings for the green box (Section 9, item 3) and adjust the monthly wording.
6. Compare against last month's file and note: new events, lost events, status changes, total changes.
7. Flag for Marwah:
   - Executed events still showing a balance due (e.g. Random Acts of Kindness: total dropped from $9,225 to $4,951 with $1,951 still due after the November 4 event)
   - DEFINITE events at $0 or possible internal events
   - Any Emily events at the Astorian
   - Owner name variants on Emily's records
   - Whether Parlor events exist yet
8. Render and check: no console errors, totals reconcile between the Commission and Events tabs.
9. Deliver as a ZIP containing `index.html` (drag into Netlify to redeploy), plus the HTML file.

Hosting: https://emilyscommissiondashboard.netlify.app/ . The link is public to anyone who has it. Netlify can add a password if needed.

---

## 13. Reference figures by snapshot

| | Oct 1, 2026 | Nov 1, 2026 | Dec 1, 2026 |
|---|---|---|---|
| Qualified to date | $110,999 (14 events) | $117,913 (15 events) | $175,364 (20 events) |
| Projected for 2026 | $189,817 | $215,328 | $234,576 |
| Aperitivo progress | 38% | 43% | 47% |
| Combined progress | 22% | 25% | 28% |
| Parlor | $0 | $0 | $0 |
| Commission (earned and projected) | $0 | $0 | $0 |
| 2027 events on the books | 0 | 3 | 5 |

Emily's signings by contract month (Definite Date): August 5, September 4, October 8, November 6.

Oct 1 figures shown include the two Le Tesserae events (Jason Iype Proposal, Carolina Fernandez Wedding Ceremony, $6,499 combined) after the decision to count them.

---

## 14. Related leadership communication

Sent to leadership separately (not on the dashboard). Points raised:

1. Counting period: does all of 2026 count, including events before the August 9 letter, with a restart January 1, 2027? Including pre-letter events adds about $91,000.
2. Le Tesserae events are counted toward Aperitivo; confirm that's the rule for events booked across both spaces.
3. Thresholds appear out of reach for 2026. At her average Aperitivo event ($9,263), the $500,000 Aperitivo minimum takes about 54 events (about one a week). Parlor has no sales yet, and marketing Parlor should be a priority once MJ starts.
4. Concern that the thresholds may be out of reach in 2027 too, and that the dashboard could discourage rather than encourage her.

Supporting figures used (2026, Aperitivo room, as of Oct 1):

| Measure | All bookers | Emily only |
|---|---|---|
| Average qualified revenue per event | $9,571 | $9,263 |
| Median qualified revenue per event | $7,621 | $7,631 |
| Average invoice (grand total) | $10,421 | $9,931 |
| Average guests | 59 | 52 |
| Median guests | 50 | 50 |
| Total for the year | $296,689 | $185,257 |

Pace analysis (Nov 1): at her October signing pace (8 events, about $66K a month) she would clear the $500K Aperitivo minimum in 2027 but still miss the $850K combined threshold without Parlor revenue. If she held that pace and Parlor hit $350K, commission would be roughly $6,000.

### Open items awaiting leadership decisions
- Counting period confirmation
- Le Tesserae rule confirmation
- 2027 threshold levels before the 2027 letter is issued
- Whether Candace Metz Photo Session, Basil Hayden Cognac Launch and The Chirados Tasting are internal events
- An origination list for the new client bonus
