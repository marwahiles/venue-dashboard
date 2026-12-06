# Year-End Sales Contest and Dashboard
## Complete rules, decisions and build notes

Lexington Union. Contest runs September 1 to December 18, 2026. Prizes awarded the week of December 21.

This document records every rule, judgment call and data correction behind the competition dashboard, so the scoring can be reproduced exactly or rebuilt from scratch. Written December 6, 2026.

---

## 1. Who competes and how

Three separate races. They do not compete against each other.

| Race | Who | What counts |
|---|---|---|
| Venue | Addie vs Courtney | Venue contracts |
| Catering | Rebekah vs Mallory | In-house venue catering only |
| Intake | Emily, against a target | Bookings she originates |

Monthly prizes for September, October and November. December settles the overall on total points.

Emily is attached to the venue team for team-level awards. Her target started at 12. She cleared it in late October. On November 9 she agreed to raise it to 15 and finished the contest window at exactly 15.

**Client ownership.** If a booking started with a salesperson, or the client is theirs, it stays with them regardless of who processed it. Aperitivo work originated by Courtney stays Courtney's, not Emily's.

---

## 2. Point values

| Contract | Points |
|---|---|
| Venue or venue catering, 2026 event, $10,000 or more | 4 |
| Venue or venue catering, 2027 or later event, $10,000 or more | 3 |
| Offsite catering, $10,000 or more, any event year | 3 |
| Anything from $1,000 to $10,000 | 1 |
| Under $1,000 | 0 |

The **event date** sets the point value. It never decides whether something counts.

There is no sliding scale above $10,000. A $300,000 contract and a $10,001 contract score the same. This was raised and deliberately left alone for 2026.

---

## 3. When a contract counts

This is the rule that generates the most questions. The two sides are deliberately different.

**Venue** counts when the contract goes **definite AND money has been received**. Both conditions. A signed contract with no deposit does not score.

**Catering** counts at **first commitment**: the tentative date, or the definite date if it skipped tentative. There is no payment test on catering.

Lost contracts come off. Contracts under $1,000 never count. The window is September 1 to December 18.

The month a contract counts in is the month it closed, regardless of when the event is.

### Why venue has a payment test and catering doesn't

Venue contracts sit at definite for long stretches before money moves, so definite alone would reward paperwork. Catering commits and collects on a much shorter cycle, so first commitment is the meaningful moment. This was challenged and upheld: the rule is sound, it just has to be applied consistently and explained when asked.

---

## 4. The offsite rule

**The Rebekah vs Mallory head-to-head counts in-house only.** In-house means venue catering at The Astorian, Le Tesserae, Aperitivo and the Parlor at Hawthorne.

Rebekah's offsite catering is scored, displayed and reported every week, but it sits **outside** the head-to-head.

The reason: Mallory has no access to the offsite lane at all. Counting it would decide the race before either of them sold anything. Rebekah booked 57 points of offsite across September to November; Mallory booked none, because she cannot.

**Known conflict.** The original contest brief (`Astorian_LT Sales Contest.docx`) lists outside catering at 3 points in its main points table with no note that it sits outside the race. That brief was never distributed to the team, so the dashboard treatment is the operative rule. If any rules document is ever circulated, this exclusion must be written into it. The 2026 contest ran on an undocumented rule and that is the single biggest process failure of this cycle.

---

## 5. Closed months are locked

Once a month ends, its result is announced and the prize is paid, **that month's points are locked.**

Money or paperwork arriving later counts in the week it is seen, not the week the contract was signed.

This rule exists because of a real error. A Courtney contract (Suvida) that signed September 29 had its payment confirmed in mid-November. It was initially backdated into September, which flipped the September venue result from Addie to Courtney after Addie had already been announced and paid. It was moved to the week of November 9 to 15 and September was restored.

There is no way to defend backdating from the data anyway: TripleSeat has no payment-date field, so there is no way to know when a deposit actually landed.

---

## 6. Manual adjustments carried in the dashboard

Three rows do not match what a clean re-score produces. Each is deliberate. Anyone re-running the numbers will see these three mismatches and should not "fix" them.

**Suvida Healthcare Event**, $23,561, Courtney. Definite 9/29/2026, payment confirmed the week of November 9 to 15. The 4 points sit in Nov 9-15. The contract row keeps "Sep 29" as its booked date so the history stays honest. A clean re-score puts it in Sep 22-30.

**Lauren and Dylan Wedding C&R**, $32,934, Mallory, Le Tesserae. Paid October 30, entered into TripleSeat November 2. Counted in October by decision, because the delay was a notification failure rather than a seller failure. The scorer drops the row entirely and 3 points are added to Mallory's Oct 27-31 week by hand. A clean re-score shows Mallory 3 points lower in that week.

**Catapult 2027.** The export once showed $141,660 for this event, which was two contract documents summed: a signed $57,000.49 and an alternate $84,660.49. The scorer carried a correction that scaled any Catapult total above $60,000 down to $57,000.49. The duplicate has since been deleted in TripleSeat and **the document that survived is the $84,660 one**, so that correction now fires wrongly and should be removed. Which document is the real contract has not been confirmed. October's reported figure includes $84,660; if $57,000 is correct, October drops by about $27,660.

---

## 7. Weekly process

1. Pull three TripleSeat event reports: Astorian, Le Tesserae, Jackson & Company.
2. **Score only the week that just closed.** Never score a window that extends past the export date.
3. Re-run every prior week and compare against the dashboard. Expect exactly three mismatches, listed in section 6. Any fourth mismatch is real drift and needs investigating.
4. Add the new week to `WEEKS` and its contracts to `CONTRACTS`.
5. Deliver as a ZIP, never a raw HTML file, so the download button renders.
6. Deploy to Netlify.

**On rule 2:** three separate corrections had to be issued to the team because a week was scored past the export date and contracts arrived afterwards. It happens every time. Score the closed week.

**Weeks used.** Monday to Sunday, with month boundaries forcing short weeks: Sep 1-7, Sep 8-14, Sep 15-21, Sep 22-30, Oct 1-5, Oct 6-12, Oct 13-19, Oct 20-26, Oct 27-31, Nov 1-8, Nov 9-15, Nov 16-21, Nov 22-30.

---

## 8. TripleSeat data notes

**Status lifecycle:** PROSPECT → TENTATIVE → DEFINITE → CLOSED, plus LOST.

**Date fields:** Prospect Date, Tentative Date, Definite Date, Closed Date, Lost Date (all `%m/%d/%Y`), Date Created (a datetime), and Date (the event date).

**Money fields:** Event Grand Total, Amount Due, Deposit.

**There is no payment-date field.** Amount Due is a current snapshot. Paid is derived as Grand Total minus Amount Due, and it only tells you the position right now. Money-in cannot be reconstructed for any past date. This single limitation drives several rules in this document.

**Line items.** Venue reports: Food, Catering, Beverage, Venue Rental, Staffing, Audio/Visual, Misc/Rentals/Third Party. Jackson: Menu, Beverages, Venue Rental, Staff Services, Rentals. Jackson's `*Forecast` columns are all zero; use actuals.

**Owner field** needs cleaning: strip `*`, strip the `NO - ` prefix, collapse repeated whitespace.

**In-house detection for Jackson rows:** Offsite Venue is one of The Astorian, Le Tesserae, Aperitivo, Parlor at Hawthorne, OR Offsite Address matches "2500 Summer" or "Riverby". Everything else is offsite.

**Deduplicate** on (Name, Grand Total, date).

**Other usable fields:** Lost Reason is well populated and reliable across years. Tour? is not: it was filled on roughly 0% of 2024 leads, 6 to 13% of 2025 leads and 25 to 55% of 2026 leads, so any year-over-year tour comparison measures data entry, not tours. Lead Form and Campaign Source are too sparse to use.

### The duplicate-contract problem

The event export sums **all contract documents on an event** into a single Grand Total, and there is no document-count field. Duplicates are therefore invisible from the export alone. Confirmed cases: Catapult 2027 ($141,660 was two documents), and James Blake Wedding Reception, which dropped from $158,482 to $77,610 when it went definite.

Every revenue figure in this system is potentially overstated by an unknown amount for this reason. An open question with Sebastien is whether TripleSeat can export signed contracts only.

---

## 9. Monthly revenue reporting (separate from the contest)

The contest basis and the revenue-reporting basis are **different**. Do not mix them.

**Venue** = Astorian + Le Tesserae contracts, full grand total, **Aperitivo included**, counted at the **Definite** date.

**Catering** = Jackson & Company contracts, full grand total, counted at **first commitment**.

Lost excluded. No dollar floor. Counted in the month it closed, regardless of event date.

This basis was reverse-engineered from previously reported figures and validated: it reproduces September 2024 to within $887 and October 2024 to the dollar.

### Label warning

"Venue" and "Catering" here are **report sources, not revenue types**. Catering revenue appears on both sides, because venue contracts carry their own food and beverage. In November 2026, $438,768 of catering sat inside the venue column. Room rental was only 11% of the month, and all catering together was 75%.

If there is any chance of a reader taking "venue" to mean room rental, label the columns "Astorian + Le Tesserae" and "Jackson & Company" instead.

### The four-line alternative

When the question is what was actually sold rather than who sold it, split by revenue type instead:

- Room rental
- In-house catering
- Offsite catering
- Staffing, AV, rentals

Keep staffing, rentals and service fees inside the catering line. It is all income.

A longer variant separates Aperitivo venue from ballroom venue. Aperitivo rents lower, so it is worth isolating when venue rates are the question.

### Data drift

TripleSeat is a live snapshot. Grand Totals and statuses change retroactively. **A month computed six weeks ago cannot be reproduced from today's export.**

September was reported at $1,113,522 and now reads $1,191,946. October was reported at $1,349,490 and now reads $1,436,566.

**Keep reported figures as reported. Do not re-derive a closed month.** If a fresh number is needed for a new purpose, recompute every cell in that table from one export so the set is internally consistent, and say which pull it came from.

---

## 10. Year-over-year rules

**Only commitment-date bases work for year-over-year.** Because there is no payment-date field, the contest basis cannot be reconstructed for 2024 or 2025. Any multi-year comparison must count both sides at a commitment date.

**Forward-book comparisons must match the point in the cycle.** Compare the 2027 book as of December 1, 2026 against the 2026 book as of December 1, 2025. Comparing a part-filled year against a finished one is meaningless.

**Quote the figure from the basis you report everything else on.** The 2027 book is 16% ahead on the reporting basis and 22% ahead on a pure first-commitment basis. Use 16%. A number that shrinks when someone reconciles it costs more than the extra points gain.

**Bookings are not revenue.** Say so before anyone asks, particularly with owners or lenders. Just over half of what was booked in September to November is for 2027 and 2028 events. The 2026 profit and loss will land roughly flat, because 82% of the 2026 event year was already sold before September 1.

---

## 11. Dashboard build

Single static HTML file. All data in embedded JavaScript arrays. No build step, no dependencies, no external fonts at render time.

```js
var WEEKS = [
  { week:"Nov 22-30", month:"Nov",
    pts:{ Addie:{v:0,c:0,o:0}, Courtney:{v:3,c:0,o:0},
          Rebekah:{v:0,c:4,o:7}, Mallory:{v:3,c:9,o:0} },
    emily:2 },
];

var CONTRACTS = [
  { w:"Nov 22-30", d:"Nov 30", who:"Mallory",
    name:"Grace and Cody Wedding C&R", total:57057,
    yr:2028, pts:3, lane:"Venue", st:"Definite" },
];

var BOARDS = { venue:["Addie","Courtney"], catering:["Rebekah","Mallory"] };
var EMILY_GOAL = 15;
```

- `v` venue, `c` venue catering, `o` offsite.
- **Board points are `v + c`. Offsite is excluded** (section 4).
- `lane` is one of "Venue", "Venue catering", "Offsite".
- `w` must match a `week` value in WEEKS. `d` is the real booked date, which may fall in a different week when a manual adjustment applies.

**Backup tab.** A person filter across the top. Selecting a name shows only that person's contracts, with a month-by-month summary above the table, then total points on the board, then offsite shown separately and dimmed. Offsite rows in the table are greyed and tagged "tracked" so it is obvious at a glance which lines feed the head-to-head.

This was added after Rebekah could not work out her own total from the combined view and reported the wrong number. The original backup was one table of all four sellers across thirteen weeks whose only subtotal mixed everyone together.

**Brand.** Black `#111111`, gold-leaf `#84754E`, cream background. Serif display face for headings.

**Rendering for screenshots.** Use headless Chromium via Playwright. `wkhtmltoimage` segfaults on this page. Google Fonts are blocked from the shell, so strip the font `<link>` before rendering or the page hangs.

**Deployment.** Netlify, at `venuecateringsalescompetition.netlify.app`.

---

## 12. Final standings, through November 30

| Venue board | Sep | Oct | Nov | Total |
|---|---|---|---|---|
| Addie | 21 | 33 | 22 | **76** |
| Courtney | 18 | 9 | 16 | 43 |

| Catering board | Sep | Oct | Nov | Total |
|---|---|---|---|---|
| Rebekah | 44 | 20 | 24 | **88** |
| Mallory | 12 | 22 | 30 | 64 |

Monthly winners: Addie took all three on venue. Rebekah took September, Mallory took October and November on catering.

Emily finished at 15 of 15.

Rebekah's offsite, tracked outside the race: 20 in September, 8 in October, 29 in November, 57 total.

---

## 13. Mistakes made this cycle

Recorded so they are not repeated.

1. **"October is down 25%."** Venue was counted at definite while catering was counted at tentative, which made venue tentatives invisible. Always use the same basis on both sides of a comparison.
2. **"$0 catering on venue contracts in 2024 and 2025."** Generalized from an October 1 to 19 window. The real figures were $258,276 and $182,519.
3. **"Mallory closed $224,386 in October."** Read "definite in October" as "closed in October." Weddings flip to definite about ten days before the event, at final payment, so they were sold months earlier.
4. **Freshness check measured the wrong thing.** Max status dates reflect when statuses changed, not when the file was pulled.
5. **Three late-arrival corrections** from scoring windows that extended past the export date.
6. **Suvida backdated into a closed month,** flipping an announced and paid result.
7. **"Last November was $1,220,179"** corrected to $1,111,756, then corrected back. The original was right on the reporting basis; the "correction" used the four-line basis. Check which basis a figure came from before calling it wrong.
8. **"Biggest month of the year"** understated it. November 2026 is the biggest booking month in the four years of data, and so is October in second place.
9. **"The 2027 book is 20% ahead."** It is 16% on the reporting basis. Quote the basis you report on.

The pattern in most of these: comparing two things measured different ways, or stating a figure without naming its basis. Name the basis every time.

---

## 14. Open items

- Remove the stale Catapult correction from the scorer; confirm which document is the real contract.
- Mark Mallory's James Blake Astorian proposal ($145,886, January 7 2028) as lost. It duplicates Courtney's live Le Tesserae contract for January 8 2028.
- Resolve Stratford High School Prom, which exists twice for May 21 2027: a live $29,167 tentative and a lost $33,423.
- Resolve Durotech. Mallory's venue contract carries $7,267 of catering and Rebekah has a separate $31,312 proposal carrying $24,127 for the same January 22 event.
- Mark four cancelled or cancelling weddings, $99,507, that still show as tentative.
- M.D. Anderson Holiday Party, $98,126, December 6 event, tentative with nothing collected.
- Ask Sebastien whether TripleSeat can export signed contracts only.
- Decide Emily's award. The $300 was set against a goal of 12; she delivered 15.

---

## 15. For the January 2027 contest

Roles change on January 1. Rebekah moves to offsite catering only. Addie, Courtney and Mallory each sell venue and venue catering together on one estimate. 2026 is a cross-training transition year.

Carry these forward:

- **Write the rules down and give them to the team.** The 2026 contest ran on at least one rule that existed nowhere in writing, and it produced a direct challenge from a competitor who had no way to check her own score.
- **One scoring moment for everyone.** The split between venue-at-definite-plus-money and catering-at-first-commitment is defensible but it costs an explanation every month.
- **Score dollars in $10,000 units** rather than flat tiers, so a $300,000 contract outranks a $10,001 one.
- **One board for Addie, Courtney and Mallory** once they all sell the same thing. Rebekah on her own track, since offsite has no comparison.
- **Score on a one-week lag,** so late entries land inside the week they belong to.
- **Lock months at announcement** and write that rule into the document.

### One fairness finding worth preserving

Rebekah's in-house cycle ran prospect to tentative in 62 days and tentative to definite in **7**. Mallory's ran 124 days and **120**. Rebekah's whole cycle was 46 days against Mallory's 258.

That gap is corporate versus wedding business, not seller behaviour. It was investigated and deliberately left alone. Do not build a speed metric into the next contest without accounting for it.
