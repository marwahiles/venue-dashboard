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
| `extract.py` | Reads the exports, applies holds, filters to her rows, builds the `EV` rows, the data quality notes and the team-threshold percentages |
| `build.py` | Swaps the data into the template and applies the shared-rule patches |
| `restore_check.py` | Rebuilds from an export folder and diffs every embedded value against a published page |
| `check_independent.py` | Recompute of qualified, earned and projected from the raw CSVs, sharing no code with the build (RULES.md 12.1) |
| `test_page.js` | Headless Chromium: clicks every year, ledger grain, tab, stage and year filter; reports page errors and NaN/undefined. Stubs Chart.js |

## What the build applies from SHARED_RULES.md

1. **Privacy.** Only rows with Owner = Mallory McNeill are written. Company revenue becomes two percentages of the
   $10.5M team threshold per year (`TEAM`): qualified, and qualified + contracted + tentative (90% venue, 100% catering,
   prospects out). It covers every owner at The Astorian, Le Tesserae, Aperitivo and Jackson & Company. No company
   dollars and no other booker's rows reach the page.
2. **Holds** from `pipeline/common.py` apply to venue records (none touch her rows as of Dec 6 2026).
3. **Cancelled** (name contains cancel, postpone, resched, refund or void): Closed/Definite with Grand Total > 0 count at
   the Grand Total with no deductions, with a note in the events table. Tentative/Prospect and $0 are dropped and
   listed in the data quality report.
4. **Qualified** = Closed, Amount Due <= 0, event date on or before the snapshot. The 2027 deposit gate is switched
   off (`depositGate:false`). Closed events with no deposit are counted in the report, not blocked.
5. **Method:** Grand Total − Sales Tax − card fee − 5.36% × Beverage, floored at 0. The production fee comes out in
   2026 (her component rule) and stays in from 2027. Card fee: Jackson `Convenience Fee`; venue exports use the
   **last** column named `Other`.

Rules carried from the published build: zero-revenue rows are dropped only when `Type` = Tasting (other $0 records
stay, as published). Catering rows are listed by date then name, then venue rows in export order. 2024–2025
catering and 2026 venue rows are out of scope.

## Restore check, Dec 1 2026

`python3 commissions/mallory/restore_check.py /home/claude/exports/2026-12-01 2026-12-01`: 171 rows rebuilt against
171 published, with two differences. Both come from shared rules.

| Difference | Dollars | Rule |
|---|---|---|
| Grace and Cody Wedding C&R (Astorian, 3/25/2028, Definite): card fee published $0.00, rebuilt $1,841.08. The published build read the first, empty `Other` column. | 2028 projected $116,602 → $114,761 | Shared rule 5 (card fee = last `Other`); RULES.md 8.2 says the same |
| "Cancelled" count on the Events tab: published 6, rebuilt 4. Mary & George (2024) and Lizzy & Patrick (2025) are Closed with retained revenue, so they are no longer cancellation drops. They fall out as pre-2026 instead. | none | Shared rule 3 |

The rendered page also changes in three ways. The 2027/2028 note bar no longer says "with a deposit on record", and
event rows lose "no deposit on record" (shared rule 4, no dollar effect: no 2027 event has qualified yet). The team
line now shows the threshold percentage (shared rule 1). All 2026 and 2027 figures match the published page exactly:
qualified $1,520,880, earned $15,626, projected $1,668,096 / $20,043, 2027 projected $1,068,392, guaranteed minimum
$15,032. Same-date events can appear in a different order in the events table. The published build's tie order came
from a non-stable sort and cannot be reproduced. No figure depends on it.
