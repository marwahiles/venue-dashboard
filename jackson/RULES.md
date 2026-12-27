# Jackson & Company Sales Dashboard: Complete Build & Rules Document

**Last updated: December 6, 2026. Last dashboard build: November 29, 2026 snapshot.**

> **Decisions Dec 6, 2026 (Marwah), these override anything below:**
> 1. **Venue catering cutoff is August 1, 2026**, the same as the venue dashboard: quoted date (Prospect Date, falling back to Date Created) on or after 2026-08-01 and rooms not Aperitivo-only. The "mid-August / earliest Aug 6" cutoff in Section 3 is retired, so the two dashboards always agree on which catering is Jackson's.
> 2. **The Event-Level Change Detail document is retired.** The week-over-week diff still runs every week (it feeds the highlights and catches renames and stacked proposals), but its findings go into the highlights doc and the email headline instead of a separate document.
> 3. **Venue catering is refreshed every Sunday** from the venue events exports in the automated run, so it no longer carries forward.

This is the source of truth for how the Jackson & Company dashboard and its weekly deliverables are built. It is written so someone new could rebuild everything from scratch and match the current output exactly.

---

## 1. What this is

A single self-contained HTML dashboard for Jackson & Company, the in-house caterer for The Astorian, Le Tesserae, and Aperitivo. Jackson also caters offsite events and operates out of its own space at 707 Hawthorne. The dashboard is styled to match the venue executive dashboard.

Jackson & Company is a d/b/a of White Glove Productions, LLC. Its parent group, Lexington Union, also runs Parlor at Hawthorne and Tapestry, but those are not on this dashboard.

**Four tabs:**
- **Sales summary** — monthly counts and revenue by location, year over year
- **Forecast** — 2026 actuals plus a full-year projection
- **Closing ratios** — per-salesperson, from the Owner field
- **Revenue mix** — confirmed revenue by line-item category, year by year

One `.html` file, Chart.js from CDN, no build step. The file is dragged into Netlify to deploy.

**Produced every week (all four, every Monday):**
1. The dashboard (`jackson_sales_dashboard.html`)
2. Two Word documents: Highlights and Event-Level Change Detail (Section 7)
3. The COO catering billing workbook (Section 8)
4. A fresh email headline (Section 9)

The billing workbook used to be "produced when asked." It is now a standing weekly deliverable, produced every week without needing to be requested.

---

## 2. Data sources

**Jackson portal export (CSV).** The weekly TripleSeat report. Must include: Name; Status; Date; Owner; Contact; Event Grand Total; Event F&B Min; Offsite Address; Offsite Venue; the line-item columns (Menu, Beverages, Rentals, Staff Services, Production Fee, Convenience Fee, Sales Tax); and the status-change stamps (Prospect Date, Tentative Date, Definite Date, Lost Date, Closed Date). Date range must reach into 2028. Save each export under a dated name; TripleSeat's file numbering has reset more than once, so dated names stop a new week from overwriting the prior baseline. The change-detail doc needs both this week's and last week's CSV.

**Validating the export before building (important, learned the hard way).** TripleSeat can hand back a filtered or templated export that looks right by its filename but is not the full report. Before processing, confirm the file has:
- Roughly 2,000-plus rows (recent full reports run about 2,190 to 2,215 rows)
- All five statuses present: CLOSED, LOST, DEFINITE, PROSPECT, TENTATIVE
- All tracked years present: 2024, 2025, 2026, 2027, 2028
- The columns Offsite Address, Lost Date, and Event F&B Min

If the file is missing Prospect/Lost rows, has no Offsite Address column, carries extra Event Actual/Forecast columns, or holds only a few hundred rows, it is the wrong export. Stop and ask for the standard full report rather than building from it. A real example: a file named `Jackson_Event_11.1.csv` came in with 383 rows, only CLOSED/DEFINITE/TENTATIVE, only 2026 to 2027, and no Offsite Address. It was unusable and the correct file had to be re-pulled.

**Venue catering extract (CSV).** A pull from the two venue events exports (Astorian and Le Tesserae), covering catering that now rides on combined venue-plus-catering proposals. See Section 3 "Venue catering category" for how it is produced. Columns: Venue, Event, Event Date, Status, Contact, Catering (raw), Catering incl svc+tax, Event Grand Total, Quoted, Cash moves. When no new venue export is sent in a given week, the catering category carries forward unchanged from the most recent pull, and the build notes say so explicitly in that week's docs.

---

## 3. Rules baked into the dashboard

### Revenue figure
Revenue = **Event Grand Total** (includes tax, production fee, convenience fee). Not Event Actual. Jackson's back-office sometimes uses Event Actual (pre-tax, pre-fee, and therefore lower); that is the usual reason a Jackson-quoted number does not match the dashboard.

### Pipeline weighting (Jackson portal data)
- Confirmed = Closed + Definite, weighted 100%
- Tentative, weighted 100% (the venue dashboard uses 90%; Jackson asked for 100%, because a Jackson tentative means a deposit was received)
- Repeat business, weighted 100%, held separate from Prospect
- Uncollected (2025 theft), weighted 100%, a 2025-only category
- Prospect, weighted 12.5%
- Lost, excluded

### Repeat business (annual rebookings)
Flagged in TripleSeat by setting **Event F&B Min = $1.00** while the event is still in Prospect status. Rule: Prospect AND F&B Min = $1.00 AND dated in the current year or later. Carry-forward is **contact-based**: when a flagged repeat has a blank or $0 Grand Total, pull the most recent prior-year Closed event from the same Contact (event names change yearly, but the contact is stable). A real Grand Total on the event overrides the carried figure. A repeat-flagged event dated in a past year is a mis-dated clone and is excluded. The Closing ratios tab leaves repeats as prospects.

### Uncollected revenue (2025 credit card theft), 2025 only
In 2025, events whose card payments were lost to a breach were set to Prospect to flag earned-but-uncollected revenue. 2025 Prospects that are not $1.00 repeat flags route to an **Uncollected (theft)** category at 100%, shown in a red column and KPI only when 2025 is selected. The total comes down as events are recovered (moved to Closed) or corrected (re-dated out of 2025). Controlled by the `THEFT_YEAR` constant.

**Outward framing of the theft category.** This category stays out of the email headline and out of the per-venue narrative in the weekly docs. It is a 2025 internal-recovery figure, not current booked business, and it does not belong in anything framed as a win or sent outward. The dashboard still shows it on the 2025 view; the docs and headline simply do not lead with it or fold it into weekly-gain language.

### Venue catering category
Since September 2026, the Astorian and Le Tesserae write **one combined proposal** covering both venue and catering, and the catering cash is transferred to Jackson the day before the event. These proposals live in the venue portal, so they never create a Jackson portal record and were previously counted in neither dashboard. This category captures them.

- **Source.** Pull from the two venue events exports, applying both conditions: (1) quoted date (Prospect Date, falling back to Date Created) on or after the cutoff; (2) rooms NOT Aperitivo-only. Aperitivo's own F&B stays with Aperitivo and never moves to Jackson.
- **Amount.** Use the **Catering** column, grossed up for the pro-rata service charge and tax that follow it: `share = Catering / sum(revenue_categories)`, then `jackson_amount = Grand_Total * share`. This is the "Catering incl svc+tax" column in the extract. Do not use the raw Catering column alone; it understates by about 18%.
- **Weighting is the VENUE convention: Tentative 90%** (not Jackson's 100%), Prospect 12.5%, Definite/Closed 100%, Lost excluded. Reason: these carry venue-portal statuses, where a tentative means "proposal accepted," a weaker signal than a Jackson tentative ("deposit received"). So the dashboard deliberately runs two tentative weightings at once: 100% for Jackson-portal records, 90% for venue catering.
- **Attribution** by event date (when the cash moves) and by originating venue (Astorian or Le Tesserae).
- **Cutoff.** Mid-August 2026 (earliest included Aug 6). The combined-proposal attach rate on non-Aperitivo quotes ran 0 to 5% through July, 15% in August, and 78% in September, so the boundary sits in mid-August. Revisiting it needs the raw venue exports.
- **Double-count guard (critical, run every week).** Any catering event that also has a Jackson portal record is an old-style separate proposal already billed by Jackson; loading it from the venue side double-counts. Each refresh, check the catering events against the Jackson portal by name-plus-date, and spot-check by contact. On the first load, the **Alira Foundation 14th Annual Gala (9/18/2026)** matched a Jackson definite and was excluded. It remains excluded every week, and no new overlaps have appeared since.
- **On the dashboard.** Its own **Venue catering** column and KPI on the Sales summary (teal), shown for the Astorian, Le Tesserae, and All only. It is kept **separate from the Jackson "Total (confirmed + weighted)"** so year-over-year comparisons stay clean (prior years have no catering). The KPI shows an all-in figure. Not on the Forecast or Revenue mix tabs yet.
- **Current carried-forward values (from the October 26 pull, venue-weighted, Alira excluded):** 2026 $130,280 (Astorian $99,734 / LT $30,547); 2027 $440,464 (Astorian $280,863 / LT $159,601); 2028 $96,562 (Astorian $61,469 / LT $35,093).

### Location bucketing (Offsite Address first, Offsite Venue as tiebreaker)
2500 Summer or venue Astorian maps to The Astorian. 707 Hawthorne maps to Jackson & Co. HQ. 2940 Riverby or venue LT/Aperitivo is split by name, else by suite (500B maps to Aperitivo; 500 or F-500 maps to Le Tesserae). Any other address maps to Other Locations. None maps to Unassigned. All equals everything. 707 Hawthorne is mostly $0 tastings and internal events, which is expected. The suite tiebreaker is an inference worth confirming.

The processing code uses these location keys internally: `astorian`, `lt`, `aperitivo`, `jackson`, `other`, `unassigned`.

### Time and config constants
Years tracked: **2024, 2025, 2026, 2027, 2028** (2028 is on Sales summary and Closing ratios, not yet on Revenue mix until it has confirmed business).

- `ACTUAL_MONTHS_2026` — the count of fully closed 2026 months shown as actuals; the rest of the year is forecast. **Currently 10** (January through October are actuals; November and December are forecast). It advances only when a month fully closes. It stayed at 10 through the November 29 build because November had not finished; it moves to **11** at the first update after November closes, which is the December 6 update. When it advances, also update the Forecast note text that reads "Jan-Oct 2026 are actuals; Nov-Dec are forecast."
- `SNAPSHOT_DATE` — drives the 90-day forecast window; advance it every Monday. **Currently `new Date(2026,10,29)`** (November 29; the month is 0-indexed in JavaScript, so month 10 is November).
- `LIVE_YEAR` = 2026 (the in-progress year; years before it show actual Closed + Definite, not weighted).
- `THEFT_YEAR` = 2025.

The header carries the snapshot date text (currently "Data snapshot November 29, 2026") and the weighting note.

### Forecast logic (90-day horizon)
Actual months show realized Closed + Definite. Forecast months within 90 days of the snapshot use the live weighted pipeline. Months beyond 90 days use prior-year (2025) Closed + Definite scaled by this year's year-over-year pace (clamped to 0.5 to 2.0), taking the greater of the live pipeline and the scaled prior-year figure, which avoids double-counting repeat business. The window is whole months measured from `SNAPSHOT_DATE` and slides weekly.

**Projection-drop handling.** The projected full-year number can fall week to week for two different reasons, and the weekly docs should say which one applies when it happens:
- A **month-crossing transition**: when a forecast month first enters the 90-day window, the method flips from last year's finished total to this year's partly-booked pipeline, which can drop the number. This is a method change, not a decline.
- A **pipeline-weighting artifact**: the projection can also dip even as booked business rises, because prospects convert to definite (good) while the remaining prospect pool, weighted at only 12.5%, shrinks. When this happens, call it out as what it is. For example, in the November 29 build the full-year projection ticked down about $30K while December's locked definite revenue jumped from $482K to $777K. That is a stronger December, not a weaker one.

Columns: Projected rev. and Cumul. projected (December equals the full year). Goal columns were removed; the goals were unused placeholders. Venue catering is not in the forecast yet.

### Closing ratios, Revenue mix, Average-event strip
- **Closing ratios:** per Owner, rate = (Closed + Definite) / all assigned that year, all locations pooled. Rebekah Wesley is pinned first, then Mallory McNeill.
- **Revenue mix:** confirmed revenue split into 8 categories (Menu, Beverages, Rentals, Staff Services, Production Fee, Convenience Fee, Sales Tax, and Other = Grand Total minus those seven), shown as within-year percentages, for 2024 through 2027.
- **Average-event strip:** Avg. event value and events per month, following the current selection.

---

## 4. Layout and defaults to preserve

- **Sales summary** default: All, 2026 vs 2025. Year buttons run 2025 vs 2024 through 2028 vs 2027. The 2025 view shows the red theft column. The Astorian, Le Tesserae, and All show the teal Venue catering column.
- **Forecast** default: All, Projected rev. plus Cumul. projected, no goal columns.
- **Closing ratios** default: 2026 (buttons 2024 through 2028).
- **Revenue mix** default: All (2024 through 2027).
- The header carries the snapshot date and the weighting note.

---

## 5. Delivery

The Jackson dashboard is delivered as a **raw `.html` file** sent into the chat, which the user downloads and drags into Netlify. It is not zipped. (There is a separate, different "venue dashboard" that is delivered as a ZIP; that preference does not apply to this Jackson dashboard.)

---

## 6. Weekly Monday update workflow

1. Pull the Jackson portal report, confirm the columns and date range in Section 2, and validate it is the full export (Section 2, "Validating the export"). Save it with a dated name.
2. Re-run the venue catering extract from the two venue events exports (same cutoff and conditions as Section 3), or send the raw venue exports and have Claude run it. If no venue export is sent, the catering category carries forward unchanged and the docs note it.
3. Provide: this week's Jackson CSV, last week's Jackson CSV (for the diff), the venue catering extract or raw venue exports, and the current dashboard HTML.
4. Claude will: reprocess the Jackson export with all Section 3 rules across every tracked year; rebuild the venue catering category and re-run the double-count guard; advance the snapshot date and `SNAPSHOT_DATE`; advance `ACTUAL_MONTHS_2026` and the Forecast note if a month has closed; rebuild the HTML; validate it (Section 10); produce the two Word docs; rebuild the COO billing workbook; and give a fresh email headline.
5. Download the HTML and drag it into Netlify. File the docs and workbook.

Keep the current HTML each week so Claude swaps fresh numbers into it and preserves the layout rather than rebuilding from scratch. Before delivering, Claude reconciles against the prior week so that bucketing, weighting, repeat, theft, catering, and the category split all stay consistent.

**The week-over-week diff and its fallback.** The Event-Level Change Detail doc is normally built by matching the two Jackson exports on event name plus event date. Once, a bulk rename in TripleSeat (several hundred events renamed in one week, such as "CFP - University of Washington" becoming "College Football Playoffs Event") broke that match and produced a diff full of false new-and-lost events. When that happens, build the change detail from the status-change date stamps (Prospect/Tentative/Definite/Lost/Closed Date) within the week window instead, and flag the rename in the doc. The dashboard aggregates are computed from statuses and amounts, not names, so a rename does not affect them. Every week, sanity-check the diff: a healthy week shows roughly 10 to 25 movements and a small number of truly new and lost events. If the key overlap between the two exports is very low, suspect a rename and switch to the status-date method.

---

## 7. Weekly deliverable documents

Both are US Letter, built with python-docx. Shared styling: body font Calibri 10.5pt in near-black ink (#1A1A18); title 15pt bold ink; subtitle 9.5pt grey (#6B6A63); section headings 13pt bold ink; body bullets in the List Bullet style with the leading "YEAR:" label bolded. (These docs were originally built with docx-js and were rebuilt with python-docx; the look is matched.)

**Highlights** (`jackson_highlights_YYYY-MM-DD.docx`): per-venue summary in the order The Astorian, Le Tesserae, Aperitivo, Other/Offsite; a Venue Catering note when it moves; Numbers to Know; Needs Action; Bottom Line. Keep the theft category out of the per-venue narrative and the headline numbers (Section 3).

**Event-Level Change Detail** (`jackson_event_changes_YYYY-MM-DD.docx`): What Moved at a Glance; Prospects Gained (by year); Contracts Sent / Moved to Tentative; Signed (moved to Definite); Completed and Paid (moved to Closed); Lost; Returned to Pipeline; Grand Total Edits; Date/Name Edits; Records That Do Not Reconcile; a Venue Catering Load section (per-year by venue, plus the double-count exclusion); Data Hygiene; How This Was Built.

Built by matching the two Jackson exports on name plus event date, cross-checked against the status-date stamps and against the dashboard aggregates. Jackson weighting applies. Test, sample, and tasting records (names containing SAMPLE, MOCK, TEST, popup, promo, and $0 tastings, plus throwaway $0 items like pie-delivery placeholders) are separated out of the movement counts. The doc needs both weeks' Jackson CSVs; if last week's is missing, movements can be rebuilt from the status-date stamps, but Grand Total edits and non-reconciling records cannot.

---

## 8. COO catering billing report

**Produced every week.** File: `jackson_catering_billing.xlsx`. Purpose: tells the COO how much catering cash to bill each venue and transfer to Jackson. Same project, same data pull as the catering category, but a different cut: the dashboard is the weighted pipeline view, this is the billing view.

- **Built from the venue catering extract**, same cutoff, conditions, and Alira exclusion as the dashboard category.
- **Amounts are gross** (Catering plus the proposal's pro-rata service charge and tax, the "Total to Jackson" column), attributed by event, with the cash-moves date (the day before the event). **Not weighted** — this is billing, not pipeline.
- **Signed = definite or tentative** (bill as events approach). **Pipeline = prospect** (forecast only, do not bill). Font Arial throughout; formulas must recalculate with zero errors.
- **Sheets:** Billing Schedule (every non-lost event, chronological by cash-moves date, Signed vs Pipeline marked, with a grand total and a signed-only total); Monthly Summary (month by venue, signed vs pipeline); Notes & Method.
- **Current state (carried forward from the October 26 pull):** 9 signed events, $180,252 total to bill ($150,935 catering plus $29,317 service and tax). First meaningful transfer is December 2026.
- **Important caveat on carry-forward.** When no fresh venue export comes in, the billing number is only as current as the last pull. Jackson-portal signings do not touch it, but a new combined venue-plus-catering signing will not appear until the venue side is re-pulled. Flag this each week the extract carries forward.
- **OPEN ITEM, service fee basis.** The proposals' service charge plus tax averages about 21% combined on the catering. A flat 20% service charge plus 8.25% tax would be about 30%. The report uses the actual proposal amounts (what the client pays, about $1.878M non-lost); a flat 20%-plus-tax basis would be about $2.010M. If the venue-to-Jackson agreement is really 20% service plus tax, Jackson is being short-sent, so confirm the intended basis with finance before billing on it. The swing is about $132K across the pipeline.

---

## 9. Weekly email headline

A short headline for the email, provided every week, written fresh. It must not reuse the prior week's structure or lead. Keep the theft/stolen-payment category out of it entirely. Lead with whatever genuinely characterizes the week (a milestone, a venue's wave, a notable single booking), and vary the angle week to week. Recent examples, for reference on tone and variety: gala signings at The Astorian; a Le Tesserae completion wave; holiday corporate parties booking in force; and crossing $5M in confirmed revenue.

---

## 10. Validation harness

Before delivering the dashboard, validate it headlessly. Extract the largest `<script>` block from the HTML and eval it in Node with a mocked `document` and `Chart`, confirming it loads without a runtime error. Then parse the embedded `SALES`, `CATER`, `MIX`, and `TEAM` constants back out and re-check the key figures (2026 confirmed total, the catering carry-forward, October's actual, the month ranking, and the full-year projection) against what the processing step computed. A clean load plus matching KPIs is the gate for sending.

---

## 11. Build scripts (how the pipeline is actually run)

These live in the working directory and are recreated when the container resets. The Jackson export itself is the input; the dashboard HTML is edited in place by swapping constants.

- **`build.py`** — reads the Jackson CSV (set `SRC` to the path) and writes `SALES.json`, `MIX.json`, `TEAM.json`. Applies all Section 3 rules: money and date parsing, location bucketing, contact-based repeat carry-forward, status routing into per-location per-year per-month buckets (closed, definite, tentative, prospect, repeat, theft, lost, each with a revenue field), the 8-category revenue mix, and the per-Owner closing ratios with Rebekah Wesley then Mallory McNeill pinned. Years 2024 through 2028; location keys as in Section 3.
- **`detect.py`** — the name-plus-date week-over-week diff (set `PREV` and `CUR`). Reports real new events, status transitions, real losses, Grand Total edits, and new-event detail, with sample/test records filtered out of the "real" counts.
- **`detect_sd.py`** — the status-date-stamp fallback diff for the week window, used when a bulk rename breaks the name match.
- **`build_docs.py`** — builds both Word docs (python-docx) with the styling in Section 7.
- **`build_coo.py`** — builds the billing workbook from the venue catering extract (openpyxl), definite and tentative as signed, prospect as pipeline, Alira excluded, gross amounts.

To rebuild the dashboard: run `build.py` on the new export, then swap the `SALES`, `MIX`, and `TEAM` constants into the current HTML (one `const NAME = {...};` line each), keep `CATER` and `TARGETS` as they are unless a fresh venue pull changed catering, update the snapshot date text and `SNAPSHOT_DATE`, advance `ACTUAL_MONTHS_2026` and the Forecast note if a month closed, then validate (Section 10).

---

## 12. Open decisions and watch items

- **Service fee basis** (Section 8) — confirm with finance; swings Jackson's take by about $132K across the pipeline.
- **Venue catering is a manual weekly pull** and will drift. The real fix is either a Jackson-side record whenever a combined proposal is written, or the dashboard pulling from both portals directly.
- **Double-count guard must run every week.** Any combined-proposal event that also gets a Jackson portal record would double count (Alira was the first and so far only instance).
- **Offsite losses have been heavy and persistent.** Even in strong booking weeks, offsite keeps losing sizable events (recent examples: Sydenham Panel $69K, Moores in Motion $49K, and earlier Orange Show $117K, Emily Young $118K, SLB Well Construction $84K). Worth understanding what drives the fallout at that size.
- **Large offsite prospects are proposals, not bookings** (for example Pin Oak at roughly $716K). Frame these as proposals or inquiries, never as booked revenue.
- **December and the year-end finish.** As of the November 29 build, 2026 confirmed had crossed $5M ($5,284,211), running about 5.7% behind 2025's Jan-to-October pace. Matching 2025's full year ($6,207,958) needs roughly $1.70M in December, which is above last December's $1.49M; it is a stretch rather than a base case. December's locked revenue was $777K and climbing. Treat about $6.0M as the aggressive target and anything above it as genuine outperformance.
- **Test/sample/tasting data** keeps churning; best cleaned at the source.
- **Repeat flag** ($1.00 F&B Min) — confirm it stays the convention and that new repeat clients get flagged.
- **707 Hawthorne $0 events** still count as booked on Closing ratios; decide whether to exclude $0 events there.
- **Owner roster** shifts over time; confirm changes are intentional before they move closing ratios.
- **Suite tiebreaker**, **closing-rate definition** (booked over all assigned vs booked over decided), and the **year-over-year pace clamp** remain as documented, open to revisiting.

---

## 13. Quick reference

- Dashboard: one file, `jackson_sales_dashboard.html`, delivered as raw HTML, dragged into Netlify.
- Weekly docs: `jackson_highlights_YYYY-MM-DD.docx`, `jackson_event_changes_YYYY-MM-DD.docx`.
- COO billing (weekly): `jackson_catering_billing.xlsx`.
- Weekly email headline, fresh each week, no theft framing.
- Each week provide: this week's Jackson CSV, last week's Jackson CSV, the venue catering extract (or the raw venue exports), and the current dashboard HTML.
- Current config: snapshot November 29, 2026; `ACTUAL_MONTHS_2026` = 10 (moves to 11 once November closes, at the December 6 update); `SNAPSHOT_DATE` = `new Date(2026,10,29)`; `LIVE_YEAR` = 2026; `THEFT_YEAR` = 2025.


## 14. Scripts in the repository (Dec 6 2026)
`jackson/pipeline/build.py`, `cater.py`, `update.py`, `diff.py`, `compare.py` replace the per-session scripts in section 11.
build.py was rebuilt from this document and reproduces the Nov 29 2026 published SALES, MIX and TEAM with zero differences.
Facts the rebuild had to recover, now written down:
- **Duplicate columns:** the export repeats Name, Status, Lost Reason and Other at the booking level. The LAST occurrence is used
  (booking status). Example: CNS President's Reception is LOST as an event, its booking CNS 2024 Annual Meeting is CLOSED, so it counts as Closed.
- **Location:** the place name written in the Offsite Address wins, checked in the order Aperitivo, Astorian (or 2500 Summer), Le Tesserae,
  707 Hawthorne; a bare 2940 Riverby address splits by suite (500B = Aperitivo, else Le Tesserae); Offsite Venue is used only when the address
  is blank. "TBD Astorian or Le Tesserae" goes to the Astorian; Le Tesserae's old 3100 Clinton address is Le Tesserae.
- **Closing ratios order:** Rebekah Wesley, Mallory McNeill, then everyone else by booked revenue (closed + definite Grand Total), ties in export order.
- **Venue catering (cater.py):** taken from the venue dashboard's own catering split (Aug 1 2026 cutoff, Aperitivo-only exempt, stacked-proposal
  holds applied), weighted Definite/Closed 100%, Tentative 90%, Prospect 12.5%; Alira Foundation 14th Annual Gala and any name+date match in the
  Jackson export are excluded.


## 15. Records counted at $0 until Triple Seat catches up (Dec 20, 2026)
`jackson/pipeline/exclusions.py` (`JACKSON_EXCLUDE`) works like the venue dashboard's `PENDING_EDITS`: a Jackson export
record matched on Name + event Date has every money column set to $0 when the export is read (`build.read`), so it
counts at $0 in SALES, MIX and TEAM, in `combined_total.py`, in the company-progress figure (`commissions/company.py`)
and in Mallory's tracker (`extract.py`, `check_independent.py`). Status and dates are kept, so it still counts as an event.
Each run prints `JACKSON EXCLUSION CAUGHT UP ... REMOVE` once the export shows the record Lost or at $0, and
`NOT FOUND` if it left the export; remove the entry then. `JACKSON_NO_EXCLUDE=1` switches it off for restore checks
against pages published before the entry existed.

Active:
- **Shayan and Devon Wedding C&R** (The Astorian, 11/28/2026, owner Mallory McNeill). Marwah, Dec 20 2026: refunded in
  full ($20,198.15); the client received the refund check the week of Dec 13. The Dec 20 export still shows it CLOSED at
  $20,198.15 with the full amount due. Counted at $0, which takes $20,198 out of 2026 confirmed (Jackson $6,091,297 ->
  $6,071,098; combined with venue-contract catering $6,194,199 -> $6,174,001). The venue-side Astorian record
  (Shayan & Devon Wedding Ceremony & Reception, $36,020.48) is separate and unaffected.

## 16. Venue-contract catering in the Sales Summary totals (Marwah, Dec 27 2026)
Catering on combined venue contracts (`CATER`) now counts in the Sales Summary **Confirmed revenue** (CATER `signed`) and **Total** (CATER `wtd`) KPIs, for the current and prior year alike, with a note under each. The teal Venue catering card stays as the breakdown. Applied every week by `JS_PATCHES` in `pipeline/update.py` (idempotent). Aperitivo food billed on the Le Tesserae venue invoice is not in `CATER` and is not added.
