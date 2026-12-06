# Venue Executive Dashboard: weekly refresh

The Astorian / Le Tesserae / Aperitivo executive sales dashboard, built from four Triple Seat exports.
Netlify publishes `site/index.html` (see `netlify.toml`; nothing outside `site/` is served).
Rules and definitions live in the claude.ai project instructions ("Astorian LT Venue Sales Dashboard"); a copy is in `docs/project_instructions.md` (the project version wins if they differ). This file is the runbook.

## Layout
- `site/index.html`: the published dashboard.
- `pipeline/`: all scripts. `config.py` holds every path and date, driven by `REFRESH_DATE`.
- `data/baseline/`: last week's state: `published.html` and last week's two events CSVs. The record-level diff and the baseline check read these.
- `data/incoming/`: this week's four Triple Seat CSVs (not committed).
- `data/snapshots/`: weekly snapshot JSON.
- `build/`: scratch, not committed.

## Getting the exports (Sunday)
Triple Seat emails five scheduled reports to marwah@brandcreativesolutions.com every Sunday at 6am Central (delivery can lag an hour or more). Sender `reports@tripleseat.com`. Subjects:
- `Astorian Events for Claude`, `LT Events for Claude`, `Astorian Leads for Claude`, `LT Leads for Claude`: this dashboard.
- `Jackson Events for Claude`: not used here. It feeds the sales funnel and Jackson & Company dashboards. Download it anyway and keep it with the others.

Each email holds a "Download report" link (`https://<account>.tripleseat.com/reports/download_report_export?token=...`; take it from the HTML body, the `clicktracking="off"` href, not the sendgrid redirect). **The link needs a logged-in Triple Seat session.** The cloud workspace cannot reach tripleseat.com at all, so download through the built-in browser on Marwah's Mac (signed in to Triple Seat; one login covers Astorian, Le Tesserae and Jackson):
1. Open `https://<account>.tripleseat.com/reports` in the browser pane. If it lands on `/login`, stop and ask Marwah to sign in there (Cmd+Shift+B in the Claude desktop app shows the pane).
2. In that page run: fetch(link) → blob → anchor with `download="<venue>_<type>_YYYY-MM-DD.csv"` → click. Check the response content-type is `text/csv`; HTML means the session has expired.
3. The file lands in `~/Downloads`; move it into `~/Downloads/Triple Seat Reports/`, then stage it into this workspace and copy the four venue files to `data/incoming/`.
4. Confirm by content (see project instructions) that all four venue/type combinations are present, and that the headers match last week's exports column for column.

## Weekly run
1. Put this week's four exports in `data/incoming/`. They are identified by content, so filenames don't matter.
2. Check `PENDING_EDITS` in `pipeline/common.py` against the new export. Delete any hold the CRM has caught up on, and move it to `HELD_LAST_WEEK` in `pipeline/prior_load.py` for this one run.
3. `REFRESH_DATE=YYYY-MM-DD pipeline/rebuild.sh`. It must print `SALES/CATERING/AVREV mismatches 0`: last week's CSVs reproduce last week's published dashboard.
4. Analysis, run from `build/`: `pace.py`, `reconcile.py`, `facts.py`, `node ../pipeline/kpis.js ../data/baseline/published.html venue_executive_dashboard.html`. Every residual must be tied to a named record. Look for stacked proposals: total and F&B floor moving together.
5. Write this week's narrative in `pipeline/mkdocs.js` (highlights only) and the email text. Run `avprep.py` + `mkav.js` if an AV event newly signed. Run `snapshot.py`.
6. `finalcheck.py`, then send Marwah the email text and flags. **Publish only after she approves.**
6b. **Tuan's catering list** (added Dec 2 2026): `python3 pipeline/tuan_list.py` (from `pipeline/`, same REFRESH_DATE) writes `tuan_email_<date>.txt` (line 1 is the subject, then the plain-text body), `tuan_email_<date>.html` (the body that gets sent) and `jackson_catering_events_<date>.xlsx` (attach it). It lists signed (Definite/Closed) upcoming venue events with Jackson catering on the same contract (the dashboard's catering rule, holds applied), with what's new since last week's list. Show it to Marwah with the email text. **Put it in her Astorian drafts for review (htmlBody + plain-text body + the .xlsx, includeSignature on); on her approval, send that draft from marwah@astorianevents.com** (the Astorian Gmail connector) to tuan@jacksonandcompany.com, cc hamza@jacksonandcompany.com and sebastien@jacksonandcompany.com. Never send without her approval that week. Run it before `publish.sh`, because "new" compares against `data/baseline/`.
6c. **Lost-proposal survey list** (added Dec 2 2026): `python3 pipeline/survey_list.py <this week's Jackson events CSV>` (from `pipeline/`, same REFRESH_DATE) writes `survey_list_<date>.csv`: proposals lost since the last survey send without reaching Tentative, venue and Jackson, minus clients who chose our other venue, anyone with a live or booked record, duplicates and anyone already surveyed (`data/survey_sent.csv`). Send Marwah the file with the counts. Once she confirms the surveys went out, rerun with `--log` and commit `data/survey_sent.csv`.
7. `pipeline/publish.sh`, then reset `HELD_LAST_WEEK` to `[]`, commit and push. The push republishes Netlify.

## On the 1st of each month
`ACTUAL_MONTHS_2026` and the Forecast note move automatically from `REFRESH_DATE`. Call out the rolling-average shift in the highlights.

## Leadership dashboards site (decided Dec 6 2026, not built yet)
One Netlify site, one link and one password for: Addie, Courtney, Mallory, Emily, Rebecca, Rebekah, Melissa, MJ, Marwah, Joe, Romain, Seb, Hamza. Home page plus a dark switcher bar (Home · Venue · Jackson & Company · Sales Pipeline) added to the top of each dashboard, which otherwise stays unchanged. Each dashboard keeps its current address. Mockup: claude.ai artifact "Leadership Dashboards" (Dec 6). Build after the sales funnel and Jackson join the Sunday run. Commission trackers never go on this site (see commissions/SHARED_RULES.md rule 6).
