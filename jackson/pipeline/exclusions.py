"""Jackson portal records counted at $0 until Triple Seat catches up (like the venue dashboard's PENDING_EDITS).

Each entry matches the Jackson export on Name (first column, trimmed) + event Date. While it is active, every money
column on that row is set to $0, so the record counts at $0 everywhere the Jackson export feeds: the Jackson
dashboard (build.py: SALES, MIX, TEAM), combined_total.py (reads build.py's SALES.json), the company-progress
figure in commissions/company.py (reads rows through build.read) and Mallory's tracker (extract.py and
check_independent.py). Status and dates are left alone, so the record still counts as an event.

Remove an entry once the export shows the record Lost or at $0: apply() prints a REMOVE flag when that happens,
and a NOT FOUND flag if the record has left the export.
"""
import sys

JACKSON_EXCLUDE = [
    # Dec 20 2026, Marwah: full refund of $20,198.15 for this wedding (The Astorian, 11/28/2026, owner Mallory McNeill);
    # the client received the refund check the week of Dec 13. The Dec 20 export still shows it CLOSED at $20,198.15
    # with the full amount due. Counted at $0 until Triple Seat shows it Lost or $0. The venue-side Astorian record
    # (Shayan & Devon Wedding Ceremony & Reception, $36,020.48) is a separate record and is not affected.
    {'name': 'Shayan and Devon Wedding C&R', 'date': '11/28/2026', 'why': 'full refund, check received week of Dec 13 2026 (Marwah, Dec 20 2026)'},
]

MONEY = {'Event Grand Total', 'Event Actual', 'Amount Due', 'Deposit', 'Menu', 'Beverages', 'Rentals', 'Staff Services',
         'Production Fee', 'Convenience Fee', 'Sales Tax', 'Other', 'Event F&B Min Balance'}


def _money(s):
    s = (s or '').replace('$', '').replace(',', '').strip().strip('()')
    try: return float(s or 0)
    except ValueError: return 0.0


def apply(h, rows, quiet=False):
    """Zero the money columns of excluded records in place. Returns rows. h = header list, rows = list of lists."""
    di = h.index('Date') if 'Date' in h else None
    si = h.index('Status') if 'Status' in h else None
    gi = h.index('Event Grand Total') if 'Event Grand Total' in h else None
    cols = [i for i, c in enumerate(h) if c in MONEY]
    for e in JACKSON_EXCLUDE:
        hit = [x for x in rows if x and x[0].strip() == e['name'] and di is not None and x[di].strip().split(' ')[0] == e['date']]
        if not hit:
            if not quiet: print(f"JACKSON EXCLUSION NOT FOUND in export: {e['name']} {e['date']} (left the export? remove the entry)", file=sys.stderr)
            continue
        for x in hit:
            st = x[si].strip().upper() if si is not None else ''
            gt = _money(x[gi]) if gi is not None else 0.0
            if st == 'LOST' or gt <= 0:
                if not quiet: print(f"JACKSON EXCLUSION CAUGHT UP: {e['name']} {e['date']} is {st} at ${gt:,.2f} in Triple Seat; "
                                    f"REMOVE it from jackson/pipeline/exclusions.py", file=sys.stderr)
            for i in cols:
                if i < len(x) and x[i].strip(): x[i] = '$0.00'
    return rows
