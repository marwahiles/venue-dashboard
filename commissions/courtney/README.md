# Courtney McCormack commission tracker: weekly build

Rules: `RULES.md` in this folder (plan terms, method), overridden where they differ by `../SHARED_RULES.md` (Dec 6 2026).

## Weekly run

```
python3 commissions/courtney/build.py <export_dir> <snapshot YYYY-MM-DD>
node commissions/courtney/browser_test.js commissions/courtney/build/index.html
```

- `export_dir`: the week's Triple Seat CSVs. The Astorian and Le Tesserae events exports are found by content
  (Status/Rooms/Event Grand Total, single Location); leads and Jackson exports in the same folder are ignored.
- `snapshot`: the date the exports were pulled. Drives "executed", pace and the header and footer dates.
- `--template`: last published page, default `site/index.html`. Its HTML/CSS/JS are kept. The build swaps the `EV`
  array (her events only), the `TEAM` percentages, `SNAPSHOT`, the header and footer dates, and rewrites the amber
  "Since the ... refresh" note from an event-by-event diff against the template's events.
- `--out`: default `build/index.html`. The build refuses to overwrite the template unless `OVERWRITE_TEMPLATE=1`.
  After Marwah approves, copy `build/index.html` over `site/index.html` so it becomes next week's template.

The first run on the pre-Dec 6 page applies the shared-rule privacy changes once (marked in the page by
`/* privacy: SHARED_RULES.md rule 1 applied */`); later runs only swap data.

What the build does, in order:
1. Reads both events exports (`tracker_data.py`): first occurrence of repeated headers, card fee from the **last**
   `Other` column, CLOSED/DEFINITE/TENTATIVE only, event years 2026-2028, venue by Rooms/Location, owner exact
   "Courtney McCormack".
2. Applies the venue dashboard's stacked-proposal holds (`PENDING_EDITS` in `pipeline/common.py`, shared rule 2).
   Held fields come from `set_gt`/`set_cols`; sales tax, card fee and the discount memo follow the held total pro
   rata, and Amount Due drops by the removed amount (payments unchanged).
3. Cancellations (shared rule 3): CLOSED/DEFINITE with a grand total > 0 count the grand total with no deductions and
   a note; TENTATIVE/PROSPECT and grand total <= 0 are dropped and listed in the build log.
4. Stages (shared rule 4): qualified = CLOSED, Amount Due <= 0, event date on or before the snapshot.
5. Takes the company's progress to each year's team threshold from `commissions/company.py` (Dec 6 2026): every booker
   in the venue exports plus Jackson & Company catering billed separately at our venues, the same figure Addie's
   tracker uses. Percentages to one decimal only (shared rule 1). Only Courtney's rows and those percentages are
   written into the page; the dollar components appear in the build log only.
6. Privacy check before writing: every row is hers, no staff name from any Owner/Lead Owner/Managers column appears,
   `TEAM` holds q/c/t/p percentages (one decimal) only, the company dollar views are gone. A failure stops the build.
7. Prints a build log: her totals by year, team percentages, card-fee sanity check (fee never negative or above 4% of
   the grand total), holds applied, dropped cancellations, CLOSED events with no deposit recorded.

## Restore check (shared rule 7)

```
python3 commissions/courtney/build.py /home/claude/exports/2026-12-01 2026-12-01 --out /tmp/restore.html
python3 commissions/courtney/restore_check.py /home/claude/exports/2026-12-01 2026-12-01 commissions/courtney/site/index.html /tmp/restore.html
```

Result on the Dec 1 2026 exports (run Dec 6 2026): **PASS.**

- Parser proof: the Dec 1 exports read under the old rules reproduce the published page's `EV` array exactly,
  all 276 rows (every booker), every field.
- Every difference between the rebuild and the published page is a shared rule:
  - Rule 1, privacy: 173 other-booker rows removed (117 for 2026, 53 for 2027, 3 for 2028). Company tab dollar KPIs,
    the all-bookers chart, the by-venue table and the company liquor-tax line replaced by percentages of the threshold.
    Team commission is no longer shown in dollars on the Commission tab (it was $0 in every year on Dec 1, so no
    total she saw changes).
  - Rule 2, holds: Catapult 2027 (Apr 10 2027) at the signed $84,660.49 instead of $160,165.08; qualified-basis value
    $156,585 to $82,709 (-$73,876). Her 2027 contracted falls from $1,322,736 to $1,248,860.
  - Rule 3, cancellations: CANCELLING: Megan King Wedding Ceremony & Reception (Apr 5 2027, Definite, $16,750): note
    text only, value unchanged (no tax, fee or beverage on the record).
  - Rules 4 and 5: no difference on her events at Dec 1.
- Her 2026 figures are unchanged: qualified $1,922,732, contracted $429,481, tentative $96,196, projected
  individual commission $8,776.

## Files

- `build.py`: the weekly build (template patching, privacy patch, amber note, privacy check, build log).
- `tracker_data.py`: export parsing, legacy and shared rule sets, page arithmetic mirrored in Python.
- `restore_check.py`: shared rule 7 comparison against a published page.
- `browser_test.js`: headless Chromium run clicking every tab and button (Chart.js stubbed).

## Plain page (Dec 6, 2026)

`plain()` in `build.py` runs after the privacy patch on every build. It puts in the short "How it's counted" box, trims captions, footer and plan-term text, and takes method history, rule references and data-quality detail off the page. Data-quality lines stay in the build log. The weekly "Since the last refresh" note is limited to qualified status, signings, new events, holds, the net of price changes and the chase list. Wording only; no data constant changes.
