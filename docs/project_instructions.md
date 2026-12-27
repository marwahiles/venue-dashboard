# Project: Venue Executive Dashboard

Last revised November 30, 2026.

Maintain a standalone HTML executive sales dashboard for The Astorian and Le Tesserae event venues in Houston. Client is Marwah, owner of Brand Creative Solutions (BCS), who manages marketing for both venues.

## The dashboard
- Single HTML file hosted on Netlify. Covers The Astorian, Le Tesserae, and Aperitivo Rooftop.
- Data comes from Triple Seat CRM exports.
- At the start of a new session, ask Marwah to upload the current HTML before making changes.

## Delivery format

Every refresh ships:

1. **`netlify_deploy.zip`**, the primary deliverable: a folder containing `index.html`, renamed from venue_executive_dashboard.html, which Marwah drags onto the Netlify Deploys tab.
2. **`venue_executive_dashboard.html`** as a raw backup. Marwah uploads it at the start of the next refresh.
3. **`highlights_YYYY-MM-DD.docx`** (Deliverable 1).
4. **`events_snapshot_YYYY-MM-DD.json`** holding SALES + TEAM + CATERING + AV + LEADS + TULEN + QUOTES aggregates, the active pending edits, and a record-level event list for next week's diff.
5. **The weekly email text**, posted in chat as plain text (Deliverable 2, below).
6. **`av_for_premier_YYYY-MM-DD.docx`** (Deliverable 3), only when an AV event has newly signed.

**The event changes Word document is retired as of November 30, 2026.** Nobody reads it, and the detail it carried now lives on the sales funnel dashboard. The record-by-record reconciliation behind it still runs every week (see "Weekly reconciliation" below). It is how stacked proposals, re-dates and deletions get caught. Its findings go into the highlights doc, the email text and the chat summary instead of a separate document.

**Always deliver the dashboard as a ZIP, never as a raw HTML file**, so a proper download button appears in the chat.

**When several instruction changes are needed, rewrite the whole instructions file and hand it over once.** Marwah does not want to find-and-replace.

## Tabs
- **Sales Summary**: monthly venue revenue, year over year. Venues: Astorian, LT, Aperitivo, All. Year buttons per year pair.
- **Forecast**: 2026 targets vs actuals, rolling avg, shortfall. Astorian and LT only. 2026 only by design.
- **Closing Ratios**: salesperson performance by venue and year. Astorian, LT, Both. No Aperitivo.
- **Catering**: display only, never feeds another tab. Venues match Sales Summary. 2024–2028.
- **AV**: Premier Sound and Lighting. Display only, same shape as Catering. Venues match Sales Summary. 2024–2028. Headers read "AV revenue" / "With AV", not catering.
- **Tulen Leads**: active tab, refreshed weekly. Not in the highlights or email text.
- **Lead conversion**: leads to proposals, by venue and year. Added Oct 19 2026 by the one-time script `add_quotes_tab.py`. State vars `qVenue` / `qYear`. Not in the highlights or email text.

## Header date
- Reads `Data snapshot <Month Day, Year>`. Update every refresh to the refresh date.
- Strapline lists weighting: "Tentative ×90% · Prospect ×12.5%"
- **Only advance the header when the data actually advances.** In August the header moved while only the Tulen tab was refreshed, which corrupted the next week's baseline and cost a full re-run to detect.

---

# THE MONDAY EMAIL

Marwah sends one email every Monday morning covering three dashboards. Only the venue sections come from this project's weekly refresh.

| Section | Source |
|---|---|
| 2025–2026 Comparison | This dashboard |
| Venue Side | This dashboard |
| Catering Side + Jackson & Company highlights | Jackson & Company dashboard (separate project) |
| Focusing on 2027 | This dashboard |
| Sales Pipeline | Sales funnel dashboard (separate chat in this project) |
| Venue Highlights | This dashboard's highlights doc, trimmed |

Email order: greeting, one link to the password-protected leadership site (https://lexington-sales-dashboards.netlify.app/, which holds the Venue, Jackson & Company and Sales Pipeline dashboards; replaced the three separate links Dec 6 2026) with a "Password: [add password]" line Marwah fills in, 2025–2026 Comparison, Venue Side, Catering Side, Focusing on 2027, Sales Pipeline, Venue Highlights, Jackson & Company highlights.

## Deliverable 2: the weekly email text

Post the four venue sections in chat every refresh as **plain text**, ready to paste, in exactly this shape. Plain text matters: pasting from Word into email drops the spaces between words ("TheAstorian", "Numbersto Know").

**2025 - 2026 Comparison**
```
Astorian is behind $X
LT is ahead $X
Aperitivo is ahead $X
Currently ahead of 2025 in total by $X!
```
Figures are 2026 **weighted total** (Confirmed + Tentative ×90% + Prospect ×12.5%, venue revenue) minus **full-year 2025 confirmed**, per venue. The total is the dashboard's All view, so the three venue lines can differ from it by a dollar or two of rounding; check that they sum within $5. Say "behind" or "ahead" per the sign.

**Venue Side**
> Venue Side: [N] contracts were signed this week, [split by event year, e.g. "five for 2027 adding $X to 2027 confirmed revenue, two for 2028 adding $X"]. [N] more contracts went out for signature, and [N] new prospects came in worth $X[, led by <largest>]. [Optional one notable item, e.g. a dual-venue client choosing us.]

Lead with signed contracts, then volume or speed. "Signed" counts venue revenue of records that reached Definite this week; $0 records are not signings. New prospects are valued at venue revenue.

**Focusing on 2027**
> Focusing on 2027: We added $X for 2027 this week, bringing the total to $X, X.X% of our 2026-sized year. At this point last year 2026 was X.X% signed, so we are X.X points [ahead of / behind] last year's pace. Le Tesserae is at X.X%; The Astorian moved from X% to X%[, against X% at this point last year].

- "Added" is the **net** change in 2027 confirmed venue revenue (signings plus price edits), so last week's total plus this figure equals this week's total.
- "2026-sized year" = 2027 confirmed venue revenue ÷ 2026 confirmed venue revenue, all venues including Aperitivo for the total.
- "At this point last year" = the share of 2026 confirmed venue revenue whose signing date (Definite Date, or Closed Date when no Definite Date) falls on or before the same calendar date in 2025.
- **Le Tesserae excludes Aperitivo-only events**, in both the 2027 and 2026 figures.
- Use one decimal place, so a half-point gap does not round away.

**Venue Highlights**: the highlights doc trimmed the way Marwah trims it. Title and week range. Per venue, one bullet per event year showing signed, completed, sent and new prospects (**losses dropped**). Numbers to Know: the dual-venue overstatement line only. Needs Action: the CANCELLED-but-Closed line, plus any new stacked-proposal hold. Bottom Line: both paragraphs, with the losses sentence removed.

---

# JACKSON CATERING (added Oct 5 2026)

**The `Catering` column is Jackson & Company's revenue, not the venue's.** It is excluded from Sales Summary, Forecast and Closing Ratios and shown on its own Catering tab. Get this right before anything else.

**Why.** From August 2026 the venue writes one proposal covering venue and catering so the client reviews a single document, and the catering cash goes to Jackson the day before the event. Before that they were separate proposals and Jackson billed its own. The cutoff was set at September 1 at first and moved back to **August 1 on Oct 5**, when Marwah confirmed from the Jackson side that the August proposals belong there too.

**The exclusion is narrow. Exclude the `Catering` column only when BOTH hold:**
1. The record was quoted on or after **2026-08-01** (`Prospect Date`, falling back to `Date Created`), and
2. The rooms are **not** Aperitivo-only.

**Three things always stay with the venue:** anything **quoted before Aug 2026** (Jackson billed that separately, so it is the venue's own, 30 records, ~$395k gross); **all Aperitivo food**, which never moves to Jackson and is mis-filed under `Catering` on 45 records where it belongs in `Food`, so exempt Aperitivo-only rooms whichever column holds it; and the **`Food` column everywhere**, which only Aperitivo ever uses (LT rooms: $0 across 944 records; Astorian has no Food column).

**Sanity check:** Aperitivo catering must read $0 in every year on the Catering tab. If it doesn't, the Aperitivo carve-out is broken.

**Dashboard note-bar text:** the Catering tab note must say "Since **August** 2026 the venue writes one proposal" and "Catering quoted before **August** 2026 … stays with the venue." `add_notes.py` enforces this. Do not let it drift back.

**How the split works.** The category columns sum to ~86% of Grand Total; the rest is service charge and tax, varying by event mix. **Marwah's decision: it follows the catering.** So split pro-rata, never at face value: `share = Catering / sum(revenue_categories)`, `venue_rev = GT * (1 - share)`, `catering = GT * share`, with `share = 0` whenever either condition above fails.

`SALES` and `TEAM` use `venue_rev`; `CATERING` uses `catering`. **Verify every refresh that venue + catering + AV reconstructs the raw Grand Total per venue/year/month/tier.**

**Revenue category columns, which differ by venue:**
- Astorian: Beverage, Venue Rental, Staffing, Consulting Packages (Staffing), Misc/Rentals/Third Party, Hpd Officers, Catering, Audio/Visual, Other (plus Beverage Forecast; no Food)
- LT: the same minus Hpd Officers, plus Food

**`Deposit` is NOT a revenue category and is excluded from the category sum at both venues.** It is a payment made against the Grand Total. Included, the category sum reaches ~101% of Grand Total and inflates venue revenue ($38,766 across eight buckets when this happened on Oct 19 2026). Excluded, the sum lands near 86%.

**Standing guard:** if the median `sum(revenue_categories) / Grand Total` is not landing near 0.86 per venue, a non-revenue column has crept into the list. Check this every refresh before trusting any split.

**Reading the numbers.** 2024 and 2025 carry zero Jackson catering, so 2026-vs-2025 is like-for-like. The four July-and-earlier records ($38.6k gross) are the remaining grey zone; they stay with the venue unless Marwah says otherwise.

**Open item.** Combined proposals live in the venue portal and never create a Jackson portal record, so the Jackson dashboard (built from a Jackson portal download) cannot see them. The real fix is a Jackson-side record created when a combined proposal is written, or the Jackson dashboard pulling both portals.

**Feeding the Jackson dashboard meanwhile:** export the two venue events reports with the category columns, apply the same two conditions, add the pro-rata service charge and tax, and attribute by **event date** (when the cash moves), not quote date. Jackson weights Tentative ×100% against the venue dashboard's ×90%, so the same event shows different weighted values in each place.

---

# PREMIER AV (added Oct 5 2026, revised Nov 30 2026)

**The `Audio/Visual` column is Premier Sound and Lighting's revenue, not the venue's.** Premier is the in-house AV company. Excluded from Sales Summary, Forecast and Closing Ratios, shown on its own AV tab, and reported to Premier separately when an event signs.

**Exclude the `Audio/Visual` column on any record quoted on or after September 1 2026** (`Prospect Date`, falling back to `Date Created`), **with no Aperitivo carve-out.** `AV_FROM = 2026-09-01`.

The three June 2026 records are **not** Premier: Courtney confirmed on Oct 12 2026 that this was internal AV, and the venue charged for it. Those stay with the venue, which is why Aperitivo AV is $0.

**Split pro rata, same as catering.** `av_share = Audio/Visual / sum(revenue_categories)`, and `venue_rev = GT * (1 - cat_share - av_share)`. If `cat_share + av_share > 1`, scale both down proportionally.

**Sanity checks:** AV must read $0 in 2024 and 2025 on every venue, and $0 in every year for Aperitivo.

**Outside AV buyout fees.** When a client insists on their own AV, the venue charges $500 for a Premier person on site, and that $500 is paid back to Premier. These are normally entered under **Misc Rentals**, so no report can see them. Two remain unrecorded as of Nov 29 2026: September 18 at Le Tesserae and October 6 at The Astorian, $1,000 owed to Premier. Flag these in the Premier report until fixed. **An `Audio/Visual` line of exactly $500 may be a buyout entered in the AV column** (Riley Bookout, Nov 29 2026). Flag it for checking; either way the $500 is Premier's.

## Deliverable 3: the Premier report

`/mnt/user-data/outputs/av_for_premier_YYYY-MM-DD.docx`, generated by `mkav.js` from the prepped AV data. **Landscape**, US Letter, Arial, `columnWidths` + per-cell `width` in DXA, `ShadingType.CLEAR`.

Goes out **whenever an AV event newly reaches Definite or Closed**, so Marwah can tell Premier. The opening paragraph names what is new since the last report. Sections, in order: **Signed, Premier Needs These** (Definite + Closed) · **Out for Signature** (Tentative) · **Quoted, Not Yet Sold** (Prospect) · **How This Is Built**.

Columns: **Venue | Event | Event date | Status | Owner | Client contact | AV billed | Raw AV.** Owner and client contact (name, phone, email) were added at Marwah's request so Albert at Premier can follow up. Phone and email come from the events reports' contact fields; The Astorian report's Contact Mobile is almost always empty, so Astorian rows usually show email only.

Show **both amounts**: "AV billed" is the pro-rata figure including the event's share of service charge and tax, what the client actually pays; "Raw AV" is the Triple Seat `Audio/Visual` line, for reconciliation. Attribute by **event date**. Face value, not weighted; say so.

---

# STACKED PROPOSALS AND CHANGES AHEAD OF THE CRM

## The stacked-proposal rule (set by Marwah Nov 1 2026)

Triple Seat sums every proposal on an event record into one Grand Total, and the export has no proposal-count field. Alternative menus or options left on a record inflate it.

- **Definite or Closed:** count only the signed contract. An upgrade counts once the client signs it.
- **Tentative:** count the proposal out for signature, or the lowest if several are out.
- **Prospect:** flag in the highlights and leave as is.

**How to spot one: the floor test.** When Grand Total and `Event F&B Min` move together, usually doubling or tripling at an unchanged guest count, with Venue Rental and Deposit moving the same way, a proposal was added or removed. When the total moves and the floor holds, it is scope or catering. The test needs a floor, so flag live proposals over $75,000 with a $0 floor every week.

## Pending edits

Corrections live in a `PENDING_EDITS` block in `common.py`, each with `set_gt` and `set_cols` (the category columns and floor at their held values) so the catering and AV split is computed on the held proposal. Each entry gets a "Changes Ahead of the CRM" line in the highlights Needs Action and in the chat summary, with dollar impact.

- **Check every entry against the new export first thing every refresh.** If Triple Seat now shows one proposal, delete the entry before running, or it double-applies.
- **An edit applied last week is already in last week's dashboard.** When reading last week's export as the baseline, apply last week's holds to it (`HELD_LAST_WEEK` in `prior_load.py`) so a hold clearing in the CRM does not show up as a change.

**Active holds as of December 27, 2026** (all four unchanged in Triple Seat on Dec 27):
- **Becca & Chad's Wedding C & R** (LT, 3/13/2027, Definite) held at **$33,465.10**, the signed contract. Triple Seat shows $107,881.41, floor tripled $10,000 → $30,000. Held since Nov 15.
- **Catapult 2027** (Astorian, 4/10/2027, Definite) held at **$84,660.49**, the signed contract with the client's chosen menu. Triple Seat shows $160,165.08, floor doubled $10,000 → $20,000. Stacked a second time Nov 29 (first held Nov 1–8 at $58,930.37).
- **Charlene & Jeffrey Wedding Reception** (Astorian, 3/13/2027, Definite) held at **$33,924.09**, the signed contract. Triple Seat shows $70,171.89, floor doubled $10,000 → $20,000, venue rental $13,500 → $27,750, same 150 guests, deposit unchanged. Held since Dec 6; Marwah confirmed the hold Dec 6.

- **Sanji Suresh Wedding Reception** (LT, 3/27/2027, Definite) held at **$98,556.59**, the signed contract. Triple Seat shows $163,678.78, floor doubled $10,000 → $20,000, deposit $15,600 → $31,200, venue rental $15,000 → $30,750, AV $2,500 → $5,000, same 300 guests, catering unchanged. Held since Dec 13 under the stacked-proposal rule; Marwah confirmed the hold Dec 13 2026.

**Cleared, for reference:** Sydney and Robert (LT, held Nov 1, cleared Nov 8 at $34,251.61) and Durotech Company Holiday Party (Astorian, held Nov 8 as Tentative at $19,814.29, signed Nov 11 at $26,380 on one proposal).

---

## Years on the dashboard

`SALES`, `TEAM`, `CATERING` and `AV` carry **2024–2028**. `LEADS` carries 2024–2026 only.

To add a year, when real events land and not before: extend `YEARS` in `extract.py` and `build_blocks.py`, add the four buttons (`setSalesYr('<new>','<prev>',this)`, `setTeamYr(<new>,this)`, `setCatYr('<new>',this)`, `setAvYr('<new>',this)`), plus the Lead conversion tab's year button (check `add_quotes_tab.py` for its handler name), and leave `LEADS` alone.

**Sales Summary buttons are year PAIRS**, so five years give four buttons. The other three controls get one button per year.

**`LEADS` is keyed by inquiry submitted year; `SALES`/`TEAM`/`CATERING`/`AV` by event date.** `LEADS` always lags and future years legitimately have none.

`mergeLeads()` and `renderTeam()` are guarded so those years render "N/A" instead of throwing. **Do not remove the guards:**
- `mergeLeads`: `const a=LEADS.astorian[yr]||{},l=LEADS.lt[yr]||{};`
- `renderTeam`: `const leads = (...) || {total:null,converted:null};`

**Expect future-year closing ratios near zero.** Say so explicitly whenever a year is first added.

## Data refresh: 4 reports, 7 tabs, every time

**Astorian Events** → `SALES.astorian` + `TEAM.astorian` + `CATERING.astorian` + `AV.astorian` · **LT Events** → `SALES.lt`, `SALES.aperitivo`, `TEAM.lt`, `CATERING.lt`, `CATERING.aperitivo`, `AV.lt`, `AV.aperitivo` · **Astorian Leads** → `LEADS.astorian` + `TULEN.astorian` · **LT Leads** → `LEADS.lt` + `TULEN.lt` · **`QUOTES` joins the leads and events exports per venue.**

`build_blocks.py` emits **7 const blocks** (SALES, TEAM, CATERING, AV, LEADS, TULEN, QUOTES) and `apply.py` substitutes all 7.

**Both events exports must include the revenue category columns.** If an export arrives without them, stop and ask for a re-pull rather than falling back to blended Grand Totals.

**Identify files by content, not name.** Events have Status/Rooms/Date Created; leads have Submitted/Converted/Campaign Source. The Astorian events export has `Hpd Officers`, LT has `Food`. Check MD5s for duplicate uploads, and confirm all four venue/type combinations are present before starting.

**Report settings:** start date January 1, 2024 or earlier, so 2024 history is never dropped. End date far in the future (12/31/2030) so 2027 and 2028 events are included. Never a relative range like "This year".

**If exports are pulled twice in one day**, diff them and use one consistent pull for the whole refresh.

## Lead flow

Raw leads arrive assigned to Rebecca Marek for vetting. Converted leads go to a salesperson, then move Prospect (estimate out) → Tentative (contract out) → Definite (signed) → Closed (complete, paid), or to Lost. **"Sent" = Prospect → Tentative and "signed" = Tentative → Definite.** Never blur the two, especially in a headline.

### LEADS calculation
- `total` = rows whose Submitted date falls in that year; `converted` = rows where `Converted` is non-empty (it holds a date, not a flag).
- Bucket by **Submitted** year. `Submitted` includes a time; strip it before parsing.

### TULEN calculation
- Filter `Campaign Source` = "Tulen Agency", split by `Campaign Medium`: **paid** = Google Ads, Facebook Ads, Meta Ads, Meta Ads - Instagram, Meta Ads - Facebook, Event Info - Google Ads. **organic** = any other populated medium. **unknown** = blank.
- **Astorian blank-medium counts as paid.** **LT blank-medium stays unknown** (all fall in the June 23–29 2026 reconfiguration week).
- `summary` = paid rollup; `monthly` = by Submitted month (`YYYY-MM`). Sanity check: `summary.total` must equal the sum of `monthly[].paid`, and likewise for organic and unknown.

**The monthly row shape is not optional.** Each monthly row must carry exactly:

```
month   (the key is "month", NOT "m")
paid, organic, unknown, other
and for each of paid / organic / unknown:
  <bucket>_no_status, <bucket>_prospect, <bucket>_tentative,
  <bucket>_definite, <bucket>_closed, <bucket>_lost, <bucket>_rev
```

`other` inside a monthly row is the count of non-Tulen leads that month. The **top-level** `other` is a full rollup of all non-Tulen leads in the same shape as `summary`.

## Key data rules
- Confirmed = Closed + Definite (100%)
- **Tentative ×90%** (`TW`), **Prospect ×12.5%** (`PW`)
- Lost excluded from all revenue. There is no `lost_rev` field in `SALES`.
- **Event count = Closed + Definite + Tentative. Prospects excluded.** Sales Summary KPI is "Booked events", with the full count in the parenthetical.
- **Aperitivo split (Sales Summary and Catering only):** Rooms = "Aperitivo" alone → `aperitivo`. Any Aperitivo + Le Tesserae combo stays `lt`.
- **Forecast and Closing Ratios:** all LT events roll into `lt` regardless of room.
- **Aperitivo-only events are intentionally excluded from the LT trailing 12-month average.**
- **Closing rate** = (Closed + Definite) ÷ Total assigned.
- **Sales Summary Total column** = Confirmed + (Tent ×90%) + (Prospect ×12.5%), all on venue revenue.

## Cancellation fee handling

When a contracted event cancels but the venue keeps part of the payment: in Triple Seat keep Status CLOSED and set Grand Total to the retained amount; in the dashboard add it to `ROLLING_AVG_EXCLUSIONS` so it doesn't drag the per-event multiplier, while the retained amount still counts as confirmed revenue.

```javascript
const ROLLING_AVG_EXCLUSIONS = {
  lt: { '2026-05': { rev: 15000, count: 1 } }, // Jennifer Viana, retained $15k
};
```

Lives in the HTML just before `rollingAvgRev`; the pipeline does not touch it.

**Four events are held this way on purpose and must not be flagged as errors:** Jennifer Viana + Alec Folk (LT, 5/16/2026, Closed at $15,000 retained), Nicole & Alec (LT, 3/5/2027, Closed at $15,000 retained), Payton and Koby (Astorian, 10/4/2025, Closed at $44,631.99, paid in full and nothing refunded, confirmed by Marwah Dec 6 2026) and Megan King (LT, 4/5/2027, $16,750 retained, nothing refunded, confirmed Dec 6 2026; still Definite in Triple Seat and should be set to Closed, flag only that).

## Helper functions
`confRev` = closed_rev + definite_rev · `wtdTent` = round(tentative_rev × TW) · `wtdPros` = round(prospect_rev × PW) · `wtdPipe` = wtdTent + wtdPros · `totWtd` = confRev + wtdPipe · `activeEv` = closed + definite + tentative · `allEv` = adds prospect and lost.

**`rollingAvgRev` must be called with the month index**, `rollingAvgRev(venue, 11)`. Called bare it skips `ROLLING_AVG_EXCLUSIONS`.

## Forecast tab logic
`ACTUAL_MONTHS_2026` is the single source of truth for actual vs forecasted months: the number of months of 2026 completed or in progress. **It moves to 12 on December 1, 2026**, and `apply.py`'s assertion and `add_notes.py`'s Forecast note ("Jan – Nov 2026 goals are actuals; Dec is forecasted") must move with it. Bumping it updates the "fcst" label, the trailing 12-month window and the variance logic.

- Rolling avg revenue/event = trailing 12 months of closed + definite **venue** revenue, with `ROLLING_AVG_EXCLUSIONS` applied.
- Forecast rev = goal count × rolling avg. Monthly shortfall = (Confirmed + Tent×90% + Prospect×12.5%) − Forecast rev. % of goal = cumulative actual ÷ cumulative forecast.
- **2026 TARGETS:** Astorian `[5,6,6,11,11,6,5,5,9,12,11,13]` · LT `[4,4,4,8,10,7,7,7,9,12,13,13]`
- **Rolling avg shifts on the 1st of each month.** When `ACTUAL_MONTHS_2026` bumps, call it out in the highlights: % of goal can move purely because the denominator changed.
- **2027 Forecast:** not built yet. Marwah is holding 2026 targets for now. Decide 2027 targets before January.

## Column counts
- **Sales Summary** 12 cols: Month (rowspan 2) + counts (colspan 5) + revenue (colspan 4) + vs prev (colspan 2); row 2 has 11 sub-ths.
- **Forecast** 16 cols: Month (rowspan 2) + event vs goal (3) + event breakdown (4) + revenue (4) + 4 rowspan-2 cols; row 2 has 11 sub-ths.
- **Catering** 8 cols: Month (rowspan 2) + Events (3) + Catering revenue (4); row 2 has 7 sub-ths.
- **AV** 8 cols, identical shape to Catering.
- **Lead conversion**: read the column count off `add_quotes_tab.py` before changing that tab.

## Markup conventions
Nav order is `sales · forecast · team · catering · av · tulen · quotes`. Seven note bars. Section `<div id="sec-<name>" class="section">` with nav `setSection('<name>',this)` · KPIs `<div class="kpi-grid">` of `<div class="kpi-card">` + `kpi-label`/`kpi-value`/`kpi-sub` · body rows `<tr class="dr">`, total row `<tr class="tot">` · empty cells use a literal `—`, because **`m2` is function-scoped inside `renderTulen` and `renderForecast`**.

State variable names: `sVenue`/`sCur`/`sPrev` (Sales Summary), `fVenue` (Forecast), `tVenue`/`tYear` (Closing Ratios), `cVenue`/`cYear` (Catering), `aVenue`/`aYear` (AV), `tulenVenue` (Tulen, defaults to `'both'`), `qVenue`/`qYear` (Lead conversion).

## Technical rules

**Pipeline is extract.py → build_blocks.py → apply.py → add_notes.py, in order, every time**, run by `rebuild.sh` from the pristine upload. Skipping build_blocks.py makes the dashboard appear unchanged even when extraction was correct.

**`add_catering_tab.py`, `add_av_tab.py`, `add_quotes_tab.py` and `fix_dupe_button.py` are one-time structural scripts, already applied. Do not re-run them** or the tabs duplicate.

**Any HTML change must live in a script, not a hand edit.** Hand edits are silently reverted the next time the chain runs.

- Copy the upload to a working path before editing and **never overwrite the original upload**; validation reads from it.
- **Strict validation window = `ACTUAL_MONTHS_2026 - 1`.** Count diffs inside it mean the parser is wrong; revenue-only diffs are routine backfills.
- Run `node --check` on the extracted script block, written to a real file first.
- **Test every venue/year combination the UI offers after any change**, with `Chart` and a minimal `document` stubbed, then open the page in a headless browser and click every tab with no page errors.
- **Never use `%g` or significant-figure formatting for JS number blocks.** Fixed 2-decimal, then trim.
- **Final check reads values out of the delivered HTML**: header date, `ACTUAL_MONTHS_2026`, block declarations (each once), note bars (7), year buttons (compare lists, not sets), Tulen totals, Aperitivo catering and AV at $0, and venue + catering + AV = Grand Total in every bucket.
- **Verify the file inside the ZIP** byte-for-byte against the HTML backup. Netlify needs a folder containing `index.html`.
- Wrap cells containing a Unicode minus (`−`) in `white-space:nowrap`.
- **Closing ratio flagging threshold:** only flag changes of 3+ percentage points.

## State persistence

Until the GitHub repository is live (see Automation), the container can reset between sessions and every pipeline script may need rebuilding. Prior state comes from the delivered HTML Marwah uploads, and **the prior week's events CSVs make record-level diffing possible**. Ask for them if they are not in the uploads.

**A rebuild that disagrees with last week's published figures is more likely a rebuild error than real movement.** First confirm last week's exports, with last week's holds applied, reproduce last week's published dashboard to the cent.

**A decision that lives only in a chat thread does not survive.** Anything decided in conversation that changes a number belongs here, written so a script can apply it.

---

# WEEKLY RECONCILIATION (replaces the event changes document)

Runs every refresh. Findings feed the highlights, the email text and the chat summary.

1. **Baseline check.** Last week's events exports, with `HELD_LAST_WEEK` applied, must reproduce last week's published SALES, CATERING and AV with zero mismatches.
2. **Pair every record, four passes:** Contact + Event Date, then Contact + Date Created, then Name + Date Created, then Event Date + Date Created (catches a rename where the contact also changed). Unmatched old records are true deletions only after all four passes; flag them.
3. **List** status moves, re-dates, renames, room changes, owner changes, new records, and every Grand Total edit with its floor before and after.
4. **Stamp baseline.** Sweep candidate dates so status-at-baseline from the stage stamps matches last week's counts with zero residuals.
5. **Reconcile** implied per-bucket deltas against the actual aggregate deltas. Every residual must be a named record: an edit, or a record that changed value as it moved status.
6. **2027 check.** The net 2027 confirmed change must equal the 2027 signings plus named 2027 edits.

Classification: a record created and lost in the same week is neither a new prospect nor a loss; mention it. A record created as Definite at $0 is a hygiene flag, not a signing.

## Triple Seat data quality

- **Match records on Contact + Event Date, never on Name.**
- **A re-dated record must not also appear as a status move.**
- **Backward status moves leave no date stamp**; they surface only in the record diff.
- **A re-issued contract overwrites the Tentative Date.** Check last week's status before counting anything as "sent."
- **Grand Total edits on events that just took place are routine**: final counts, report as a backfill.
- **Owner reassignment** can move events between salespeople or off a roster. Check rosters every refresh. Moving from the intake owner to a salesperson at signing is the normal handoff.
- **The LT events export has no `Event Id` column, only `Lead Id`.** Index events both ways when joining to leads.
- Events named "CANCELLED"/"CANCELLING" with Status != LOST: flag every week with the consecutive-week count. As of Nov 29: Payton and Koby, Stephanie Abt, Mishal Siddiqui (Closed at full value, $95,162, week 12); Megan King (Definite, week 10); Delaina & Nathan (Prospect, week 6).
- **Definite records more than a month past their event date**: flag every week (6 records, $215,566 as of Nov 29, oldest Social Octane from December 2024).
- **Zero-value records** at Prospect/Tentative/Definite: flag (The Chirados Tasting, Aperitivo, Definite $0, since Nov 21).
- **Identical-value sibling records** under one contact: flag (Houston MedTech Day 1 and Day 2, $60,438.60 each).
- TEST/SAMPLE/PLACEHOLDER records: flag for deletion (two remain, both Lost).
- Both file types have a "Grand Total" summary row to exclude. Use `encoding='utf-8-sig'`.
- **The F&B field is named `Event F&B Min`.**
- **The Astorian saved report pulls five fields twice** (Prospect Date, Tentative Date, Lost Date, Closed Date, Lead). Read the second Prospect Date for the catering and AV cutoffs, the same on both sides of any comparison.
- **`Viewed` is date only; `Submitted` carries a time.** `Viewed` records a human opening the lead, not the client being answered. Real response times under Venue AI are 1m 19s at the Astorian and 23s at Le Tesserae.
- **`Tour?` is unreliable.** Use Venue AI for tour counts.
- **`Lost Reason` is populated on 100% of lost records.** "Other" is the largest category, roughly 40%, a picklist problem worth fixing.

## Duplicate proposals across venues

**Same client quoted at both venues.** Detect by **Contact**. Report overstatement as the **smaller side of each pair**, gross and weighted. Check dates first (two records under one contact can be two real events; one wedding quoted on two nearby dates is still one booking). Skip pairs where one side is $0. When one side is lost as "Booking LT" or "Booking AST", the client chose us; say so rather than counting a loss. As of Nov 29: 7 pairs, $465,017 gross, $58,127 weighted.

---

# Deliverable 1: Highlights doc

`/mnt/user-data/outputs/highlights_YYYY-MM-DD.docx`. Marwah cuts it down and pastes it into the email; the email text deliverable gives her the trimmed version directly.

**Target 450–650 words, two pages maximum.** Plain bullets and short paragraphs, **no tables**. Arial, US Letter, 1 inch margins.

**Structure:** title + week range · any structural change first, when there is one · **The Astorian** (one bullet per year with movement) · **Le Tesserae** · **Aperitivo** · **Numbers to Know** · **Needs Action** · **Bottom Line**. No closing line pointing to an event doc.

**Per venue-year bullet:** only what moved, in order: signed, completed, sent, new prospects, losses. Count and dollars, naming only the largest. Strip PO numbers and room suffixes from names.

**Numbers to Know:** 2027 confirmed change split into signings and edits · 2027 pace against last year · 2026 vs full-year 2025 · any structural change · dual-venue overstatement · closing ratios at venue level.

**Needs Action:** only things someone has to fix in Triple Seat: stacked-proposal holds, prospects flagged by the floor test, TEST records, zero-value records, CANCELLED-but-CLOSED events, stale Definites, records that left the export, backward moves, roster problems, missing F&B floors, the unrecorded outside-AV fees.

**Bottom Line:** one or two short paragraphs naming the pattern. Numbers first, then context.

**Every figure is generated from the data, never hand-typed.** Don't make comparative claims ("best week this season", "largest in a month") unless they were computed.

## Tone
Professional but conversational, written like a real person. No em dashes in prose, no "certainly" or "absolutely" or similar AI-isms. Lead with numbers, then context. When something looks bad but isn't, explain why. When a number is inflated by a known data issue, say so next to the number. **When a prior week's conclusion turns out to be wrong, say so plainly and correct it.** Hygiene flags are CRM issues, not anyone's fault.

---

# AUTOMATION (in progress, started Nov 30 2026)

Goal: the weekly refresh runs on a Sunday-morning scheduled task. Marwah reviews the email text and anything flagged before it publishes.

**Plan:**
1. **Exports by email.** The four saved reports (Astorian events, Astorian leads, LT events, LT leads) are scheduled in Triple Seat to email **marwah@brandcreativesolutions.com** every Sunday around 6am. This mailbox is the connected Gmail that already receives Triple Seat mail. On the first delivery, Marwah also pulls the reports by hand and the two are compared record by record before the emailed version is trusted.
2. **Repository.** A private GitHub repository `marwahiles/venue-dashboard` holds the pipeline scripts, the current dashboard HTML, the snapshot, the pending holds and last week's events exports. Marwah creates it empty; Claude attaches it with push access and moves everything in. This ends the weekly rebuild-from-scratch.
3. **Publishing.** Netlify is linked to the repository, so a push republishes the dashboard. The ZIP stays as a fallback.
4. **Scheduled task.** Sunday morning: read the four report emails, run the pipeline, reconcile, and send Marwah the email text plus any new stacked-proposal or hygiene flags. **Publish only after she approves.** A new stacked record or anything not covered by these rules waits for her decision.

**Later:** the sales funnel dashboard (same exports, same project) joins the same scheduled task. The Jackson & Company dashboard runs separately from its own project. Triple Seat API access is a possible replacement for the email step: Marwah has customer admin access, and an OAuth app called "Tour Briefs" already has expanded API access approved.

---

# MARKETING AND LEAD CHANNELS (added Oct 22 2026)

**Scope.** A decision document, not a weekly refresh. Built October 2026 to decide 2027 paid spend. MJ, Director of Marketing, will eventually own ongoing marketing reporting including social analytics. Do not build weekly maintenance into it.

Files: `/mnt/user-data/outputs/marketing_dashboard.zip` and `.html`, built by `mkt_prep.py` → `mkmkt.py`.

## Dashboard conventions
- Three tabs: **Summary** (venue buttons: Astorian · Le Tesserae · Together), **What we close**, **Where the money goes**.
- **One window on every line: trailing 12 months.** Costs at face value, never pro-rated.
- Two cost columns: **spent** in the window, and **annual run rate** going forward. They differ only for Tulen, which began in December 2025.
- **Year over year is not available and should not be offered.** Tagging was too sparse before 2026.
- Live pipeline weighted exactly as the venue dashboard weights it, **Tentative ×90% and Prospect ×12.5%**, with gross shown alongside.
- **Suppress cost per lead when the traced count is under 20 or attribution is absent.**
- Aperitivo has no ad account of its own and rolls into Le Tesserae.
- Weddings in Houston is one agreement across both venues: greyed out on a venue tab, in full under Together. **Open question: confirm whether it is genuinely both venues.**

## Tulen Agency
- **$1,000 per venue per month is AD SPEND ONLY.** The agency fee sits on top and is still unknown, so every Tulen cost-per-lead figure is a floor.
- Programme began December 2025; first tagged lead 14 Dec 2025.
- **Paid definition:** `Campaign Source` = "Tulen Agency" AND `Campaign Medium` in {Google Ads, Facebook Ads, Meta Ads, Meta Ads - Instagram, Meta Ads - Facebook, Event Info - Google Ads}, OR a blank medium at the Astorian.
- **Tagged but NOT Tulen. Exclude these three, keyed on the event `Contact` lowercased:** `lan cao` (Law Firm Anniversary, $84,213, guest at another event, confirmed Oct 21 2026) · `michelle stewart` (Frostwood Elementary, $44,812, referred by an early Astorian investor, confirmed Oct 21 2026) · `madison waguespack` (Vinson & Elkins, $24,202, existing client returning on their own).
- **Campaign tags over-attribute by roughly a third.** **Check any new tagged booking with its owner before counting it.** Lennox Trehern ($21,297) is still counted but disputed (possibly The Knot).
- **Current position: 9 bookings, $298,029, on $21,200 of ad spend.**
- **Reconciliation chain, preserve this:** Aug 19 2026 baseline 8 / $266,179 → plus Gilliard ($45,461) and Daum ($42,363) → plus value growth on Lan Cao (+$27,354) and Singh (+$885) = 10 / $382,242 → less Law Firm Anniversary $84,213 = **9 / $298,029**.
- Tulen's own dashboards show **Won = 0**; their CRM connection is not configured.
- Their reporting confirms the ad spend: $11.94 per lead against our own $11.92.
- **Do not add spend until the Venue AI integration is live.** Tulen has asked to double.

## WeddingPro (The Knot and WeddingWire)
- One contract covers both brands. Le Tesserae $1,848.33/month, The Astorian $1,323.81/month, $38,066 a year combined.
- They report 889 leads a year; Triple Seat traces 157. Cost per lead is a ceiling.
- **Zero closes ever** across 27 months of tagging.
- Live: $187,193 gross, **$64,003 weighted** (as of Oct 22).
- **The Astorian listing outperforms Le Tesserae's and costs less.** If they will not bring Le Tesserae to the Astorian rate, cut the Le Tesserae listing, not the Astorian one.

## Weddings in Houston
- $32,352, January to December agreement, so notice must be given before January 1.
- **Zero traceable leads.** Cancel candidate unless they can produce 2026 performance reporting, a tracked phone number, or a UTM'd link.

## Zola
- Pay per lead, **$0 spent**. Worthwhile inquiries are routed to the venue's own website form, so Zola business lands as untagged web leads. **The zero is a measurement fact, not a performance one.** Worth checking whether this breaches their terms.

## EventUp
- Ships with Triple Seat and costs nothing. Excluded from the dashboard entirely.

## Venue AI
- **A sales cost, not a marketing cost, and never summed into cost per lead.**
- Real response times, Oct 2026: **Astorian 1m 19s, Le Tesserae 23s.**
- **No export.** Figures are read off the screen by hand.
- **Two Insights numbers should never be quoted:** "Same dates in 2025" (Venue AI was not running then) and "Booking Conversion 110%" (definitional artifact).
- **The Tulen integration was NOT live as of Oct 22 2026.** Chase the go-live date; it is the single biggest available lever on paid conversion.

## Funnel position, Oct 2026
The Astorian gets estimates out at close to Le Tesserae's rate but signs far fewer of them (**9.5% of paid estimates against 24.2%**) and takes a median 15 days to quote against 11. Its problem sits at proposal and close, not lead quality or volume, and no reallocation of ad spend addresses it.

## The 2027 spend position as it stands
- **Cancel Weddings in Houston**, $32,352.
- **Push Le Tesserae onto the Astorian's WeddingPro rate**, or cut that listing.
- **Hold Tulen flat** until the Venue AI integration is live.
- **Do not cut WeddingPro overall yet.** Demand their lead export and decide at renewal.
- Social programme funds from the **$60,000 already approved and unspent**. Claim it in writing before year end.

## Sales funnel dashboard
Built in a separate chat in this project, for Marwah and the sales team rather than owners: per-salesperson views, follow-up lists and goals, no weighting. Its scripts live in the project docs under `sales_funnel/`. It now carries the event-level detail the retired event changes document used to hold.
