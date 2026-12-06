# Commission trackers: shared rules

Decided by Marwah on December 6, 2026, after comparing the separately built trackers side by side. These apply to every commission tracker (Addie, Courtney, Mallory, Rebekah, Emily, Marwah) and **override the individual RULES.md files where they differ.** Each person's own file still governs their plan terms (quota, rates, thresholds, letters).

1. **Privacy.** A tracker shows only its own person. No other salesperson's name, revenue, commission or plan terms appear anywhere on the page or in its data. Company figures are shown as totals by venue, never by booker. Other bookers' events may be carried in the data only as anonymous rows (owner = "other") so the company total can be computed. Addie's "by booker" table is removed to match Courtney's.

2. **Stacked proposals.** Every tracker applies the same holds as the venue dashboard (`PENDING_EDITS` in `pipeline/common.py`): a Definite or Closed record counts at the signed contract, a Tentative at the proposal out for signature. One correction fixes every dashboard. As of Dec 6, 2026 this removes about $73,800 of qualified-basis revenue from Courtney's 2027 (Catapult 2027) and about $70,000 from Addie's 2027 (Becca & Chad's Wedding C & R), and both from every company total.

3. **Cancelled events with retained revenue** (name starts with CANCEL, or contains cancel/cancelling, and Grand Total > 0): counted at the retained Grand Total with no deductions (sales tax, card fee, beverage and catering set to zero for the row), with a note. Per the 2027 letter, retained cancellation revenue is qualified revenue. Cancelled rows with Grand Total <= 0 are dropped. (Addie's rule.)

4. **Contracted** = Status DEFINITE or CLOSED (contract and deposit together), not yet qualified. No separate deposit-greater-than-zero test, because Triple Seat does not record deposits reliably. **Qualified** = Status CLOSED and Amount Due <= 0, event date on or before the snapshot. (Courtney's rule.)

5. **Qualified revenue method** (same for all, Sebastien's payout method): Event Grand Total − Sales Tax − credit card fee (the last column named "Other") − 5.36% × Beverage, floored at 0. Discounts are already in the Grand Total and never deducted again. Planner fees are not in the export (figures run slightly high; say so).

6. **Delivery** is through the repository and Netlify like the other dashboards, with a ZIP as the fallback. Nothing publishes until Marwah approves.

7. **Before any automated tracker goes live**, it must reproduce the person's last published tracker exactly, except for differences explained by these shared rules, each listed by event and dollar amount.
