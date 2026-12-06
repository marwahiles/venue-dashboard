# Mallory McNeill commission tracker: weekly build

Rules: `RULES.md` in this folder (plan terms, methods), overridden where they differ by `../SHARED_RULES.md` (Dec 6 2026).

## Run it

```
python3 commissions/mallory/build.py <export folder> <snapshot YYYY-MM-DD>
node    commissions/mallory/test_page.js commissions/mallory/build/index.html   # errors [] and bad 0 required
python3 commissions/mallory/check_independent.py <export folder> <snapshot>      # must match the page KPIs to the dollar
```

Example: `python3 commissions/mallory/build.py /home/claude/exports/2026-12-06 2026-12-06`

- **Inputs:** a folder with the Triple Seat events exports. Files are identified by content, not name: Jackson (has
  `Production Fee` and `Event Actual`), Astorian events (has `Hpd Officers`), LT events (has `Food`). Leads exports
  in the same folder are ignored. Stacked-proposal holds are read from `PENDING_EDITS` in `pipeline/common.py`.
- **Template:** the last published page, `site/index.html` by default (`--template` to use another). Only the data
  constants (`VENUES`, `EV`, `DROPPED`, `CANCELLED`, `LOSTN`, `TEAM`), the snapshot date and a few idempotent
  shared-rule code patches change. A page this script built can be used as next week's template.
- **Outputs:** `build/index.html` (`--out` to change; it refuses to overwrite `site/index.html`) and
  `reports/data_quality_<snapshot>.txt`, the RULES.md section 9 pass for Marwah. The report is kept outside the page
  folder so it is never deployed. `build/` is git-ignored.
- **Publish:** only after Marwah approves (shared rule 6).

## Files

| File | Job |
|---|---|
| `extract.py` | Reads the exports, applies holds, filters to her rows, builds the `EV` rows and the data quality notes, and takes the team-threshold percentages from `../company.py` |
| `build.py` | Swaps the data into the template and applies the shared-rule patches |
| `restore_check.py` | Rebuilds from an export folder and diffs every embedded value against a published page |
| `check_independent.py` | Recompute of qualified, earned and projected from the raw CSVs, sharing no code with the build (RULES.md 12.1) |
| `test_page.js` | Headless Chromium: clicks every year, ledger grain, tab, stage and year filter; reports page errors and NaN/undefined. Stubs Chart.js |

## What the build applies from SHARED_RULES.md

1. **Privacy.** Only rows with Owner = Mallory McNeill are written. Company revenue comes from the shared
   `commissions/company.py` (`company_progress(export_dir, snapshot)`, the same figure on every tracker: venue
   exports for all owners plus Jackson catering at our venues, no double counting). Only its `q` and `p`
   percentages for 2027 and 2028 go into the page (`TEAM`). Her 2026 plan has no team commission. Its dollar keys are
   never written. If `company.py` is missing, the page shows no team percentage. Nothing is computed locally.
2. **Holds** from `pipeline/common.py` apply to venue records (none touch her rows as of Dec 6 2026).
3. **Cancelled** (name contains cancel, postpone, resched, refund or void): Closed/Definite with Grand Total > 0 count at
   the Grand Total with no deductions, with a note in the events table. Tentative/Prospect and $0 are dropped and
   listed in the data quality report.
4. **Qualified** = Closed, Amount Due <= 0, event date on or before the snapshot. The 2027 deposit gate is switched
   off (`depositGate:false`). Closed events with no deposit are counted in the report, not blocked.
5. **Method:** Grand Total − Sales Tax − card fee − 5.36% × Beverage, floored at 0. The production fee comes out in
   2026 (her component rule) and stays in from 2027. Card fee: Jackson `Convenience Fee`; venue exports use the
   **last** column named `Other`.

## Decisions by Marwah, Dec 6 2026 (after the shared rules)

- **Mis-filed production fee.** On her Jackson book, a non-empty grand-total `Other` (the last `Other` column)
  that is 20% of Event Actual, within 0.5% or $1, is a production fee entered in the wrong column. It is
  treated as the production fee, which means it is excluded under her 2026 plan and included from 2027. The event row carries a one-line note and
  the data quality report lists it. Any other value in that column stays in the grand total and is flagged in
  the report only. Records it touches (Dec 1 and Dec 6 exports): **Samuel and Caitlin Wedding C&R, 9/26/2026,
  $2,518.40** (2026 qualified −$2,518.40). Not touched: the $30.00 on Victoria Nguyen Wedding Tasting, 4/16/2026,
  which is a 4% card fee and stays flagged.
- **Venue credit where she sold both.** "Mallory's should include venue on any where she did both." A venue record
  counts in every year, 2026 included, when **she owns the venue record** and catering is on it (Catering or Food > 0)
  or she owns the matching Jackson record (normalised name + date, or contact + date). The venue side uses the venue
  team's Grand Total method (GT − Sales Tax − card fee − 5.36% × Beverage, so the venue service charge stays in even
  in 2026). These rows carry source `B` in 2026. When a venue record with catering also matches her Jackson record,
  the venue side drops its catering share pro rata so catering is never counted twice. No such case exists today.
  Added in the Dec 1 and Dec 6 exports: **Sysco Private Dinner, The Astorian, 11/17/2026, Closed, paid**, grand total
  $16,939.58, counted at **$16,116.60** (2026 qualified). From 2027, every venue booking she leads already counted.
  Events where she sold the catering but another salesperson owns the venue record (for example Twin Eagle, Lone Star,
  Shell) are not credited with the venue.

## Page text (Marwah, Dec 6 2026: less noise)

`build.py`'s `declutter()` rewrites the page text once, and it is idempotent. Numbers and data constants are untouched. The
only note on the Commission tab is a four-line **How it's counted** block, with no stage definitions (qualified revenue, projection,
commission and payout, cancellations and extra proposals), worded for the year's plan. A one-line team-commission
percentage sits under the progress rail for 2027 and 2028. The treatment-of-charges table, the empty category card,
the ledger caveats, the removal counts, the data-quality list and the Events "Excluded" column are gone from the page.
Data-quality detail now lives only in `reports/`. Event rows keep what to chase (balance outstanding, not yet completed)
and short notes ("Production fee was filed under Other; excluded."). There are no em dashes.

Rules carried from the published build: zero-revenue rows are dropped only when `Type` = Tasting (other $0 records
stay, as published). Catering rows are listed by date then name, then venue rows in export order. 2024–2025
catering and 2026 venue rows are out of scope.

## Restore check, Dec 1 2026

`python3 commissions/mallory/restore_check.py /home/claude/exports/2026-12-01 2026-12-01` now reports 172 rebuilt rows
against 171 published. The two shared-rule differences below were the only ones before Marwah's Dec 6 decisions.
Those decisions add two more: Samuel and Caitlin, with PF $0 → $2,518.40 plus a note, and Sysco Private Dinner, a new `B`
row. The effect on Dec 1: 2026 qualified $1,520,880 → $1,534,478, earned $15,626 → $16,034, projected
$1,668,096 → $1,681,694, projected commission $20,043 → $20,451, 2027 guaranteed minimum $15,032 → $15,338.

| Difference | Dollars | Rule |
|---|---|---|
| Grace and Cody Wedding C&R (Astorian, 3/25/2028, Definite): card fee published $0.00, rebuilt $1,841.08. The published build read the first, empty `Other` column. | 2028 projected $116,602 → $114,761 | Shared rule 5 (card fee = last `Other`); RULES.md 8.2 says the same |
| "Cancelled" count on the Events tab: published 6, rebuilt 4. Mary & George (2024) and Lizzy & Patrick (2025) are Closed with retained revenue, so they are no longer cancellation drops. They fall out as pre-2026 instead. | none | Shared rule 3 |

The rendered page also changes in three ways. The 2027/2028 note bar no longer says "with a deposit on record", and
event rows lose "no deposit on record" (shared rule 4, no dollar effect: no 2027 event has qualified yet). The team
line now shows the threshold percentage (shared rule 1). Before Marwah's Dec 6 decisions, all 2026 and 2027 figures matched the published page exactly:
qualified $1,520,880, earned $15,626, projected $1,668,096 / $20,043, 2027 projected $1,068,392, guaranteed minimum
$15,032. Same-date events can appear in a different order in the events table. The published build's tie order came
from a non-stable sort and cannot be reproduced. No figure depends on it.
