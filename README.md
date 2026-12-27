# Venue Executive Dashboard: weekly refresh

The Astorian / Le Tesserae / Aperitivo executive sales dashboard, built from four Triple Seat exports.
Netlify publishes `site/index.html` (see `netlify.toml`; nothing outside `site/` is served).
Rules and definitions live in the claude.ai project instructions ("Astorian LT Venue Sales Dashboard"); the working copy is `docs/project_instructions.md`, and **since Dec 6 2026 the repo copy wins if they differ**: rule changes are made there, so Marwah no longer has to paste instruction updates into the project. This file is the runbook.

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
   **Le Tesserae quirk (Dec 20 2026):** downloads started from the letesseraeevents.tripleseat.com origin never land, and only the seed tab saves files. Workaround: on the Le Tesserae /reports page fetch the export, base64 the bytes into `window.name` (JSON with the file name), navigate the same tab to the Astorian or Jackson /reports page (same site, so `window.name` survives), decode into a Blob and download from there; one file per page load, and clear `window.name` afterwards. If a second download from the same origin does not land, switch to the other origin (Jackson worked). Check byte size and the header against last week.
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

## Sales funnel and Jackson & Company (added Dec 6 2026, same Sunday run)
Both read the same Triple Seat exports. Each publishes from its own folder: Netlify sites linked to this repo with
Base directory `sales_funnel` (salespipelineanalysis) and `jackson` (jacksonandcompany), publish directory `site`.

**Sales funnel** (rules: claude.ai project doc `sales_funnel/RULES.md`)
1. Tours: for each of addie@, courtney@, mallory@astorianevents.com and emily@letesseraeevents.com (added Dec 6 2026, history backfilled from Oct 2024), run Google Calendar `list_events` with
   `fullText: "tour"`, from 2 days before last week's refresh to today. Write `[[start, summary, status, [attendee emails]], ...]`
   per person to a JSON file and run `python3 sales_funnel/pipeline/cal_from_json.py that.json` (merges into `data/cal_extra/`).
   `data/cal_base/` holds the full tour history from the Nov 29 2026 Google exports (tour events only).
2. Holds: `PENDING_EDITS` in `sales_funnel/pipeline/funnel_prep.py` must match the venue dashboard's holds.
3. `sales_funnel/run.sh DATE <astorian events> <astorian leads> <lt events> <lt leads> <jackson events>` builds
   `sales_funnel/build/index.html` from this week's data inside last week's page and prints `weekdiff.txt` (what moved).
4. Check: 2024 and 2025 cohorts should not move week to week; page loads with no errors.
5. On approval: copy `build/index.html` to `site/index.html`, keep `pipeline/funnel_data.json` (next week's diff base).
6. The 2027 goals table reads against the goal (Marwah, Dec 27 2026): column "On pace for goal by now" (goal x the share normally signed by this date), not "Historical pace". `pipeline/build_html.py` patches the wording every week and asserts "Historical pace" is gone.

**Jackson & Company** (rules: `jackson/RULES.md`)
1. `python3 jackson/pipeline/build.py <jackson export> jackson/build` (SALES, MIX, TEAM).
   Restore check: `build.py jackson/data/baseline/jackson_event.csv /tmp/x && compare.py jackson/site/index.html /tmp/x` must print 0.
2. `REFRESH_DATE=DATE python3 jackson/pipeline/cater.py <jackson export> jackson/build` (venue catering, from the venue pipeline, holds applied, double-count guard).
3. `python3 jackson/pipeline/update.py jackson/site/index.html jackson/build DATE jackson/build/index.html` (swaps data, advances the snapshot, SNAPSHOT_DATE, ACTUAL_MONTHS_2026 and the Forecast note).
3b. `REFRESH_DATE=DATE python3 jackson/pipeline/billing.py <jackson export> "jackson_catering_billing M.D.xlsx"` (COO billing workbook, signed catering only, same rows as Tuan's list).
4. `python3 jackson/pipeline/diff.py jackson/data/baseline/jackson_event.csv <jackson export>` for the highlights; Catering Side headline written fresh each week, never the theft category.
3c. **Jackson exclusions** (Dec 20 2026): `jackson/pipeline/exclusions.py` holds Jackson records counted at $0 until Triple Seat catches up (first entry: Shayan and Devon Wedding C&R, refunded in full, Marwah Dec 20 2026; see `jackson/RULES.md` section 15). Watch the build output for `JACKSON EXCLUSION CAUGHT UP ... REMOVE` and delete the entry then. Restore checks against older pages run with `JACKSON_NO_EXCLUDE=1`.
4b. `python3 jackson/pipeline/combined_total.py` (after cater.py): end the Catering Side with its SENTENCE line, the JCO total including catering on combined venue contracts against the $6MM goal (Marwah, Dec 13 2026).
5. On approval: copy `build/index.html` to `site/index.html` and the export to `data/baseline/jackson_event.csv`.

**Monday team email**: draft it in the Astorian Gmail (marwah@astorianevents.com) as a reply-style copy of the previous week's
"Sales Dashboards Updated through ..." email: same recipients as the last sent one (14 as of Dec 27 2026: mallory@, courtney@, emily@letesseraeevents.com, rebekah@jacksonandcompany.com, addie@, melissa@jacksonandcompany.com, rebecca@, mj@, joe@, hamza@jacksonandcompany.com, sebastien@jacksonandcompany.com, romain@, alyssa@astorianevents.com, and landon@evolvcfo.com, added Dec 27 2026 at Seb's request), then ONE link (from Dec 6 2026): "Sales Dashboards" -> https://lexington-sales-dashboards.netlify.app/ plus a line "Password: [add password]" for Marwah to fill (never write the password into the repo or a draft), then 2025 - 2026 Comparison, Venue Side,
Catering Side, Focusing on 2027, Sales Pipeline, Venue Highlights (trimmed), Jackson & Company highlights. Never send it; Marwah sends. Gmail drops her signature image when a draft is written by API: tell her to insert it.
**Seb catering billing email**: draft "Weekly Catering Report" to sebastien@jacksonandcompany.com with the billing workbook attached as "Jackson Catering Billing for Seb M.D.YY.xlsx" (as sent Nov 16 2026). Draft only.
**Premier email**: when an AV event newly signed, draft "Premier AV at Events - as of M.D.YY" to albert@ and senega@premiersoundandlighting.com,
cc addie@, courtney@, mallory@astorianevents.com, attaching "AV for Premier M.D.YY.docx". Draft only.
**Survey emails**: one draft per person on the survey list, subject "A quick favor from <venue>", body as the Dec 2 sends,
links https://www.surveymonkey.com/r/astorian, /r/letesserae, /r/aperitivohtx, /r/jacksonandco (plain links, never the google.com redirect). Draft only.

## On the 1st of each month
`ACTUAL_MONTHS_2026` and the Forecast note move automatically from `REFRESH_DATE`. Call out the rolling-average shift in the highlights.

## Leadership dashboards site (decided Dec 6 2026, not built yet)
One Netlify site, one link and one password for: Addie, Courtney, Mallory, Emily, Rebecca, Rebekah, Melissa, MJ, Marwah, Joe, Romain, Seb, Hamza. Home page plus a dark switcher bar (Home · Venue · Jackson & Company · Sales Pipeline) added to the top of each dashboard, which otherwise stays unchanged. Each dashboard keeps its current address. Mockup: claude.ai artifact "Leadership Dashboards" (Dec 6). Build after the sales funnel and Jackson join the Sunday run. Commission trackers never go on this site (see commissions/SHARED_RULES.md rule 6).
