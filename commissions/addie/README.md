# Addie Ford commission tracker: weekly build

Rules: `RULES.md` (plan terms, methods), overridden where they differ by `../SHARED_RULES.md` (Dec 6, 2026).

## Run it

```
cd commissions/addie
python3 build.py <export folder> <snapshot YYYY-MM-DD>            # writes build/index.html
python3 build.py /home/claude/exports/2026-12-06 2026-12-06       # this week's build
```

- **Inputs:** a folder holding the Triple Seat Astorian events and Le Tesserae events exports (the leads and Jackson exports can sit in the same folder; they are ignored). Files are found by content, not by name: an events export has Status, Rooms and Event Grand Total; The Astorian has `Hpd Officers`, Le Tesserae does not. Duplicate uploads (same MD5) are skipped.
- **Holds:** read on every run from `PENDING_EDITS` in `pipeline/common.py` (shared rule 2). Nothing to copy by hand.
- **Snapshot date:** the export date. It drives the "executed" test, the header, the footer and the even-pace marker.
- **Output:** `build/index.html`. `site/index.html` is the published page and is replaced only after Marwah approves (shared rule 6). The repo's `.gitignore` ignores `build/`.
- The build stops with an assertion if the page contains another booker's name, an owner index other than Addie's, or any company dollar total (shared rule 1).

## Files

| File | What it does |
|---|---|
| `tracker.py` | Loads the two events exports and computes every booker's rows: filters, owner normalisation, the last "Other" column as card fee, holds, cancellations, status flags, qualified revenue, company percentages. Each shared rule is a switch so the restore check can attribute differences. |
| `build.py` | Fills `template.html` with Addie's rows (`EV`), company progress as percentages (`CO`), data quality notes (`DQ`) and the snapshot date, then runs the privacy check. |
| `template.html` | The page. Made once from the Dec 1 published page by `make_template.py`. Change the page by changing that script, not by hand. |
| `make_template.py` | One-time conversion of the Dec 1 page under the shared rules (privacy restructure of the Company tab, rule 3/4 wording, data quality bar). Already applied; it refuses to run on its own output. |
| `restore_check.py` | Shared rule 7. `python3 restore_check.py <export folder> <snapshot> [published page]`. |

## What the page carries (shared rule 1)

Only Addie's events. The Company tab shows the company's qualified and projected revenue as a **percentage of the team threshold**, the threshold, and whether her own quota gate is met. The ledger's team commission line reads in percent too. No other booker's name, rows or totals and no company dollar figures are in the page or its data. Her team commission dollars are carried (`CO.teamQ` / `teamP`); they are $0 in every year today.

## Restore check, Dec 1, 2026 exports against `site/index.html`

```
python3 restore_check.py /home/claude/exports/2026-12-01 2026-12-01
```

**Step 1, shared rules switched off: exact.** All 276 published rows (every booker) rebuilt with 0 value differences and identical row order. Two whitespace and note-wording details were matched to the hand build: contacts trimmed, and the negative-fee note worded as published.

**Step 2, shared rules switched on. Every difference in Addie's figures:**

| Event | Change | Rule |
|---|---|---|
| Becca & Chad's Wedding C & R, Le Tesserae, 3/13/2027, Definite | Qualified basis $101,502.49 → $31,512.02 (**−$69,990.46**), 2027 contracted. Grand total held at the signed $33,465.10 (Triple Seat $107,881.41); beverage at the held $10,530; sales tax scaled to the held total ($4,476.66 → $1,388.67) | Rule 2, stacked-proposal hold |
| Essential Friends Foundation Casino Night (1/23/2027), 2027 Akin Rodeo Event (3/3/2027), Glenfarne Gastech Cocktail Party (9/15/2027), Funk Bat Mitzvah (1/29/2028) | Tentative with a deposit: deposit flag dropped, **stage and dollars unchanged** (still Tentative) | Rule 4, no separate deposit test |
| Jennifer Viana (5/16/2026), Nicole & Alec (3/5/2027) | No change: both Closed at $15,000 retained, counted with no deductions under both the old and the shared rule | Rule 3 |

Addie, Dec 1: **2026** qualified $1,859,552, contracted $822,347, tentative $0, projected $2,681,899, projected commission $13,638 (all unchanged, and equal to the RULES.md snapshot history). **2027** contracted $1,920,498 → $1,850,508, projection $2,118,781 → $2,048,790, projected commission $2,376 → $976 (all from the Becca & Chad hold). **2028** unchanged.

Company figures (now shown only as percentages): holds take $143,866 off the projected basis (Becca & Chad plus Catapult 2027, Courtney's); rule 4 adds $495 (two Definite records without a deposit move from Tentative at 90% to Contracted). 2027 projected progress 34.9% → 33.5%; 2026 unchanged at 65.8% qualified and 87.8% projected.

**Rule 1 removals:** 155 rows of other bookers, the 10-name owner list, the Company tab's dollar KPIs, the all-bookers by-venue chart and the by-booker table.

Nothing is unexplained.

## Weekly checklist

1. Put the new exports in a folder and run `build.py` with the export date.
2. Diff Addie's rows against last week's build (RULES.md 8.4). Every change needs an explanation.
3. Open `build/index.html`, click every tab and year, then send it to Marwah for approval.
4. Hand-written row notes live in `ROW_NOTES` in `tracker.py`, keyed by event id.
