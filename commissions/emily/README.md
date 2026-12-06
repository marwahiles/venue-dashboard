# Emily McDonald commission tracker: weekly build

Rules: `RULES.md` (plan terms, columns, flags) as overridden by `../SHARED_RULES.md` (Dec 6 2026).

## Run it

```
python3 commissions/emily/build.py <export dir> <snapshot YYYY-MM-DD> [out.html] [--template page.html]
node    commissions/emily/rendertest.js commissions/emily/build/index.html [dump.json]
python3 commissions/emily/compare.py <last published index.html> commissions/emily/build/index.html
```

Example (Dec 6 2026): `python3 commissions/emily/build.py /home/claude/exports/2026-12-06 2026-12-06`

- **Inputs:** the folder of weekly Triple Seat CSVs. Files are identified by content (events exports have
  Status, Rooms, Location and Event Grand Total; one location per file); leads exports are ignored. The Le
  Tesserae and Astorian events exports are required; the Jackson export is read only for flags. Holds come
  from `PENDING_EDITS` in `pipeline/common.py` (read, not imported).
- **Template:** defaults to `site/index.html`, the last published page. Its HTML, CSS and JS are kept; the
  script swaps `EV`, `SIGNED_TEXT`, `CLOSE_P90`, `SNAPSHOT` and the header and footer dates, and applies the
  scripted, idempotent text changes in `page_patches.py` (privacy removals, the generated green-box line, the
  Dec 6 "How it's counted" block and noise cuts, the optional cancellation-note field). Running it on its own
  output gives a byte-identical page. Never hand-edit the output; change `page_patches.py`.
- **Outputs** (default `commissions/emily/build/`, git-ignored): `index.html`; `data.json` (every embedded
  value plus headline figures); `notes.txt` (data-quality flags for Marwah, never published).
- `rendertest.js` loads the page in headless Chromium with Chart.js stubbed, clicks both tabs, both years and
  all 24 Events filter combinations, and fails on any page error or NaN/undefined/Infinity.

## What the build computes

- Emily's rows: Owner exactly "Emily McDonald", status CLOSED/DEFINITE/TENTATIVE, event year 2026 or 2027,
  Le Tesserae location (Aperitivo = 0, Le Tesserae rooms = 2, any Parlor room = 1). Astorian and other
  locations are flagged, not counted. Row id = the record's row position in the export (as published).
- Credit card fee = the last `Other` column. Qualified revenue = GT - Sales Tax - card fee - 5.36% Beverage.
- Flags per SHARED_RULES 4: signed = DEFINITE/CLOSED; executed = event date on or before the snapshot;
  paid = executed and Amount Due <= 0; qualified = CLOSED and paid.
- SHARED_RULES 3: cancel/postpone/resched/refund/void names: CLOSED/DEFINITE with GT > 0 counted with no
  deductions plus a note; otherwise dropped and flagged.
- `CLOSE_P90`: nearest-rank 90th percentile of (Closed Date - event date) over all 2026 CLOSED events in the
  Le Tesserae location export (87 events, 28 days on both Dec 1 and Dec 6).
- Green box line 1: Emily's CLOSED/DEFINITE events with a Definite Date from Sep 1 2026 to the snapshot,
  summed at qualified revenue, naming the two previous months and the current month if it has signings.
- Nothing about other bookers reaches the page: `AP_ALL` and the "26 of Aperitivo's 37 events" line are gone.

## Page wording (Marwah, Dec 6 2026: less noise)

One four-line "How it's counted" block (how she earns, qualified revenue, projection,
cancellations and stacked proposals) replaces the method and status notes. Cut from the page and kept in
`build/notes.txt` where relevant: the deduction arithmetic and discount memo per event, the "held before
Aug 9" tag (8 events, $91,091 on Dec 6), the plan-year restatement, the booking-lead remark, the internal-event
and CRM caveats in the footer, and the origination-list to-do. Candace Metz, Basil Hayden and Chirados stay in
her numbers while Marwah checks with Emily. No number changed: `EV` is identical and every dollar, count and
percentage on every view matches the pre-change Dec 6 page. No stage definitions (Marwah, Dec 6). Visible words (both tabs, both years) 2,034 to 1,523.

## Restore check (SHARED_RULES 7), Dec 1 2026 exports, snapshot Dec 1

`EV`: 33 rows, **0 field differences** (the `EV` line is byte-identical to the published page). `CLOSE_P90`,
`SNAPSHOT` and all dates match. Rendered text of every tab and filter matches the published page except for these:

| Difference | Shared rule |
|---|---|
| `AP_ALL` (all-booker Aperitivo revenue $344,299, average $9,305, median $7,642, guests 58, count 37) removed. The build reproduces all five removed values exactly. | 1 (no company dollar totals) |
| Green box line 2 ("26 of Aperitivo's 37 events this year, 66% of the venue's event revenue across all bookers") removed. | 1 |
| Explanatory text shortened (see Page wording). | Marwah, Dec 6 (wording only) |
| Green box line 1 is generated instead of hand-typed; it produces the published sentence exactly (18 events, $132,877, 8 in October and 6 in November). | (automation, no number change) |

No holds (rule 2), cancellations (rule 3) or contracted/qualified-definition changes (rule 4) touch Emily's
records on Dec 1, and her method already matches rule 5, so none of those produce a difference.
