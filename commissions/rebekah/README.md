# Rebekah Wesley commission tracker: weekly build

Rules: `RULES.md` in this folder (plan terms, methods), overridden by `../SHARED_RULES.md` where they differ.

## Run it

```
python3 commissions/rebekah/build.py <export_dir> <snapshot YYYY-MM-DD> [--json payload.json]
python3 commissions/rebekah/restore_check.py commissions/rebekah/site/index.html commissions/rebekah/build/index.html
NODE_PATH=$(npm root -g) node commissions/rebekah/clicktest.js commissions/rebekah/build/index.html
```

- **Input:** a folder of Triple Seat CSV exports. Only the Jackson & Company events export is used; it is found by its
  columns (Offsite Address, Menu, Production Fee, Staff Services, Owner), not its file name. It has to carry the RULES.md
  section 4 columns, and the build stops if one is missing.
- **Template:** `site/index.html` (the last published page) by default, `--template` to override. Only the data constants
  (`VENUES`, `EV`, `DROPPED_TASTINGS`, `DROPPED_CANCELLED`), the `SNAPSHOT` constant and the prose snapshot dates in the
  header and footer change. Other dates (Aug 21 and Oct 30 2026) are never touched.
- **Output:** `build/index.html` by default (`--out`). The build never writes `site/index.html`. Once Marwah approves a
  week, the approved build is copied there and becomes next week's template. Every template patch is idempotent.
- **Scope floor:** defaults to **2026 until 2027-04-01**, then the snapshot year (Marwah, Dec 6 2026). This keeps 2026
  visible into January while December events close and Q4 is paid. Override with `--floor YEAR`.
- **Wording:** `page_copy.py` holds the page's wording. That covers the short "How it's counted" block, the one-line
  alerts and notes, the "Contracted" labels and the footer, all applied by script. Never hand-edit the output. The caveats
  that came off the page are in `NOTES.md`. Wording changes no number, and the data constants are unchanged.
- **Build log:** prints the Other-column check, the statuses present, the owner count, the stacked-proposal hold check,
  past-dated open events, test records, closed-and-paid events with no deposit, reconciliation breaks by year and status,
  and per-year qualified, contracted, tentative, projected and commission figures, replayed from the page's own arithmetic.

## What build.py does (summary of the rules it applies)

1. Parses by header name. The export repeats Name, Status, Lost Reason and Other. The **first** occurrence (event level)
   is used for Name and Status, as the published tracker did. The first `Other` is the item category; the build checks this
   against `Event Actual` every run (Dec 1: 6 rows break with the first, 50 with the second).
2. Keeps `Owner = Rebekah Wesley` only, event years from the floor forward. Drops LOST, PROSPECT (by ruling), test records
   and zero-revenue records whose **Type** is Tasting. Records with a blank type and "Tasting" in the name are kept, which
   matches the published page.
3. Shared rule 2: checks `PENDING_EDITS` in `pipeline/common.py` and stops if a hold matches one of her records by name and
   date. None do. The holds are venue records.
4. Shared rule 3: a cancel/postpone/resched/refund/void name that is CLOSED or DEFINITE with a Grand Total above 0 counts at the
   Grand Total with no deductions, and the Events tab labels it. A TENTATIVE one, or one at $0 or less, is dropped and
   printed in the log. None are in her book as of Dec 6.
5. Shared rule 4: qualified means CLOSED, Amount Due <= 0, **and an event date on or before the snapshot** (page patch). A
   closed, paid event dated after the snapshot reads as contracted, and the Events tab says why. Contracted is the page's
   existing "Definite" stage: DEFINITE, or CLOSED and not yet qualified.
6. Shared rule 5: she keeps her component method from RULES.md section 3.
7. Shared rule 1: the payload carries only her own events, with no Owner, Contact or Managers fields and no company figures.

## Restore check (shared rule 7), Dec 1 2026 exports, snapshot Dec 1 2026

**Zero differences.** All 174 events and 16 fields per event match the published page exactly, along with the
`VENUES` array, its order, the row order, `DROPPED_TASTINGS=15` and `DROPPED_CANCELLED=0`. Headline figures: qualified
$1,706,722.98 over 136 events, definite $796,578.79, tentative $65,461.37, projected $2,568,763.13, commission $21,201.69,
projected commission $47,062.89. These match RULES.md section 12.

None of the shared rules changes a number on the Dec 1 data:
- Rule 1: the published page already held only her events. Her plan has no team commission, so there is no team
  threshold to show.
- Rule 2: no hold in `PENDING_EDITS` touches her book.
- Rule 3: none of her 2026+ records has a cancellation keyword in its name.
- Rule 4: no CLOSED, paid event is dated after the snapshot.
- Rule 5: she keeps her own method.

The page code differs from the published page in these scripted places: the `isQual` date test, a `CXL` field-map
entry and Events-tab label for retained cancellations, a blocker line for closed-but-future events, and the wording
changes in `page_copy.py` (Dec 6 2026).

Checks run: the confidentiality grep found every hit to be an event title (the RULES.md false positives, plus "Cooking Class
with Chef Adam Paul" and "Rebekah Johnson Pantry Order"), the 2027 tier table matches the letter on all six points, and the
headless click test produced no errors and no NaN or undefined values.
