# Commission trackers: shared rules

Decided by Marwah on December 6, 2026, after comparing the separately built trackers side by side. These apply to every commission tracker (Addie, Courtney, Mallory, Rebekah, Emily, Marwah) and **override the individual RULES.md files where they differ.** Each person's own file still governs their plan terms (quota, rates, thresholds, letters).

1. **Privacy.** A tracker shows only its own person. No other salesperson's name, revenue, commission or plan terms appear anywhere on the page or in its data. **No company dollar totals anywhere** (decided Dec 6, 2026): a company total plus the person's own number would let them work out everyone else's. Instead, the team commission is shown as **progress to the team threshold as a percentage only** (for example "the company is at 62% of the $10.5M threshold"), with the threshold and whether the person's own quota gate is met. The percentage is computed in the build and only the percentage is written into the page; no other bookers' rows, anonymous or not, are carried in the page data, because view-source is trivial. Addie's "by booker" table and Courtney's and Addie's company-revenue dollar figures and by-venue totals are removed.

2. **Stacked proposals.** Every tracker applies the same holds as the venue dashboard (`PENDING_EDITS` in `pipeline/common.py`): a Definite or Closed record counts at the signed contract, a Tentative at the proposal out for signature. One correction fixes every dashboard. As of Dec 6, 2026 this removes about $73,800 of qualified-basis revenue from Courtney's 2027 (Catapult 2027) and about $70,000 from Addie's 2027 (Becca & Chad's Wedding C & R), and both from every company total.

3. **Cancelled events** (name contains cancel, postpone, resched, refund or void):
   - **CLOSED or DEFINITE with Grand Total > 0:** the Grand Total is the retained amount. Count it with no deductions (sales tax, card fee, beverage and catering set to zero for the row), with a note. Per the 2027 letters, retained cancellation revenue is qualified revenue. (Addie's rule.)
   - **TENTATIVE or PROSPECT:** dropped. The Grand Total there is the old proposal, not anything retained, and these are flagged in the data quality notes until someone marks them Lost. (Mallory's rule; refined Dec 6.)
   - **Grand Total <= 0:** dropped.

4. **Contracted** = Status DEFINITE or CLOSED (contract and deposit together), not yet qualified. No separate deposit-greater-than-zero test for contracted, because Triple Seat does not record deposits reliably. (Courtney's rule.)
   **Qualified** = Status CLOSED and Amount Due <= 0, event date on or before the snapshot. **From 2027, where the person's letter lists "deposit received" as a qualifying condition (Mallory's does), qualified also requires Deposit > 0**, and a missing deposit shows as a blocker on the event row.

5. **Qualified revenue method** (same for all, Sebastien's payout method): Event Grand Total − Sales Tax − credit card fee (the last column named "Other") − 5.36% × Beverage, floored at 0. Discounts are already in the Grand Total and never deducted again. Planner fees are not in the export (figures run slightly high; say so).

6. **Delivery** is through the repository and Netlify like the other dashboards, with a ZIP as the fallback. Nothing publishes until Marwah approves.

7. **Before any automated tracker goes live**, it must reproduce the person's last published tracker exactly, except for differences explained by these shared rules, each listed by event and dollar amount.

8. **Service charge:** 18% in 2026 and 20% in 2027 for the venue team (Courtney's tracker, confirmed Nov 3, 2026). Mallory's data computing at exactly 20.00% in 2026 is consistent with the Jackson service charge being 20% while the venue charge was 18%; her 2026 plan excludes it either way.
