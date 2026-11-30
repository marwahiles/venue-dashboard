# Venue Executive Dashboard: weekly refresh

The Astorian / Le Tesserae / Aperitivo executive sales dashboard, built from four Triple Seat exports.
Netlify publishes `site/index.html` (see `netlify.toml`; nothing outside `site/` is served).
Rules and definitions live in the claude.ai project instructions ("Astorian LT Venue Sales Dashboard"). This file is the runbook.

## Layout
- `site/index.html`: the published dashboard.
- `pipeline/`: all scripts. `config.py` holds every path and date, driven by `REFRESH_DATE`.
- `data/baseline/`: last week's state: `published.html` and last week's two events CSVs. The record-level diff and the baseline check read these.
- `data/incoming/`: this week's four Triple Seat CSVs (not committed).
- `data/snapshots/`: weekly snapshot JSON.
- `build/`: scratch, not committed.

## Weekly run
1. Put this week's four exports in `data/incoming/`. They are identified by content, so filenames don't matter.
2. Check `PENDING_EDITS` in `pipeline/common.py` against the new export. Delete any hold the CRM has caught up on, and move it to `HELD_LAST_WEEK` in `pipeline/prior_load.py` for this one run.
3. `REFRESH_DATE=YYYY-MM-DD pipeline/rebuild.sh`. It must print `SALES/CATERING/AVREV mismatches 0`: last week's CSVs reproduce last week's published dashboard.
4. Analysis, run from `build/`: `pace.py`, `reconcile.py`, `facts.py`, `node ../pipeline/kpis.js ../data/baseline/published.html venue_executive_dashboard.html`. Every residual must be tied to a named record. Look for stacked proposals: total and F&B floor moving together.
5. Write this week's narrative in `pipeline/mkdocs.js` (highlights only) and the email text. Run `avprep.py` + `mkav.js` if an AV event newly signed. Run `snapshot.py`.
6. `finalcheck.py`, then send Marwah the email text and flags. **Publish only after she approves.**
7. `pipeline/publish.sh`, then reset `HELD_LAST_WEEK` to `[]`, commit and push. The push republishes Netlify.

## On the 1st of each month
`ACTUAL_MONTHS_2026` and the Forecast note move automatically from `REFRESH_DATE`. Call out the rolling-average shift in the highlights.
