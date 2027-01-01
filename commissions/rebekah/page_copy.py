"""Page wording for Rebekah's tracker (Marwah, Dec 6 2026: cut the noise, keep her numbers).

Every change is a scripted replacement on the template, never a hand edit, and is idempotent: a
statement is replaced from its anchor to the end of the statement, so re-running on an already
patched page gives the same result. No change here touches a number or the data constants.
Internal caveats that came off the page live in NOTES.md beside this file.
"""
import re


def stmt(h, anchor, new):
    """Replace one JS statement: from `anchor` to the first ';\\n' after it."""
    assert h.count(anchor) == 1, f'anchor not unique or missing: {anchor[:60]}'
    i = h.index(anchor)
    j = h.index(';\n', i) + 2
    assert 'document.getElementById(' not in h[i + len(anchor):j], f'statement overran: {anchor[:60]}'
    return h[:i] + new.rstrip('\n') + '\n' + h[j:]


def block(h, start, end, new):
    """Replace from `start` through `end` (inclusive)."""
    if new in h:
        return h
    assert h.count(start) == 1, f'block start missing: {start[:60]}'
    i = h.index(start)
    j = h.index(end, i) + len(end)
    return h[:i] + new + h[j:]


def swap(h, old, new):
    if old not in h:
        assert new in h, f'neither text nor its replacement found: {old[:60]}'
        return h
    assert h.count(old) == 1, f'text not unique: {old[:60]}'
    return h.replace(old, new, 1)


HOW = r"""  document.getElementById('r-note').innerHTML =
    '<strong>How it&#39;s counted, '+rYr+'</strong><ul class="open-list">'+
    '<li>Qualified revenue: menu, staff services, '+(P.rentals==='margin' ? 'the markup on rentals and add-ons such as d&eacute;cor, valet and security ('+Math.round(P.rentMargin*100)+'&#37; of the charge until cost data arrives)' : 'rentals')+
      ' and other items, plus beverage less 5.36&#37; (the mixed beverage tax)'+(P.productionFee ? ', plus the production fee' : '')+
      '. '+(P.productionFee ? 'Sales tax and the card fee are' : 'Sales tax, the card fee and the production fee are')+' left out.</li>'+
    '<li>Commission: '+rateText(P)+', '+PAYOUT_TEXT[P.payout]+'.</li>'+
    '<li>Projection: qualified plus contracted plus tentative, all at full value.</li>'+
    '<li>Cancelled events count at what the client forfeited.</li></ul>';
"""

ALERT = r"""  if (!P.settled){
    al.style.display='';
    al.innerHTML='<strong>'+rYr+' figures use a placeholder markup.</strong> Rentals and add-ons count at '+Math.round(P.rentMargin*100)+'&#37; of the charge until cost records are loaded, so these figures may move.';
  } else if (rYr===SNAPSHOT.getFullYear() && gap>0 && heldVal>gap){
    al.style.display='';
    al.innerHTML='<strong>'+held.length+(held.length===1?' paid event is':' paid events are')+' still open in Tripleseat.</strong> Closing them out adds '+fmt(heldVal)+', crosses the threshold and puts '+fmt(commOn(s.qualified+heldVal))+' into commission.';
  } else { al.style.display='none'; al.innerHTML=''; }"""


def apply(h, snap_label):
    # 1. "How it's counted" replaces the plan-year note
    h = stmt(h, "  document.getElementById('r-note').innerHTML =", HOW)
    h = stmt(h, "const PAYOUT_TEXT={", "const PAYOUT_TEXT={quarterly:'paid quarterly', half:'paid in July and the following January'};")
    # 2. Alerts: one line each
    h = block(h, "  if (!P.settled){", "  } else { al.style.display='none'; al.innerHTML=''; }", ALERT)
    # 3. Progress note
    h = stmt(h, "  document.getElementById('r-rail-note').innerHTML =",
             "  document.getElementById('r-rail-note').innerHTML = gap>0\n"
             "    ? fmt(gap)+' to go to the threshold.'+(heldVal>gap ? ' Closing out the paid events below would get there.' : '')\n"
             "    : 'Threshold crossed. Commission accrues above it at '+rateShort(P)+'.';")
    # 4. Paid but not closed out: what to chase
    h = swap(h, '<div class="stage-lbl">Held out of qualified sales by event status</div>',
             '<div class="stage-lbl">Paid but not closed out in Tripleseat</div>')
    h = swap(h, "<span class=\"sub\">event date has passed, balance settled</span>", "<span class=\"sub\">held and paid</span>")
    h = swap(h, '<td colspan="3">Total held out</td>', '<td colspan="3">Total to close out</td>')
    h = stmt(h, "    document.getElementById('r-hold-note').innerHTML =",
             "    document.getElementById('r-hold-note').innerHTML =\n"
             "      'Closing these out in Tripleseat moves them into qualified sales.'+\n"
             "      (heldZero ? ' '+heldZero+' more with no charges are on the Events tab.' : '');")
    # 5. "Contracted" wording (shared rule 4); the Tripleseat status pill in the table above stays "Definite"
    h = swap(h, '<span><i class="ldot" style="background:#7ba7d4"></i>Definite, not yet complete or not yet paid</span>',
             '<span><i class="ldot" style="background:#7ba7d4"></i>Contracted</span>')
    h = swap(h, '<span><i class="ldot" style="background:#7ba7d4"></i>Definite</span>',
             '<span><i class="ldot" style="background:#7ba7d4"></i>Contracted</span>')
    h = swap(h, "{type:'bar',label:'Definite',", "{type:'bar',label:'Contracted',")
    h = swap(h, "const STAGE_LBL=['Prospect','Tentative','Definite','Qualified'];",
             "const STAGE_LBL=['Prospect','Tentative','Contracted','Qualified'];")
    h = swap(h, "{l:'Definite',v:2}", "{l:'Contracted',v:2}")
    h = swap(h, "o.push(e[F.HOLD] ? 'event has taken place but is still open in Tripleseat' : 'definite, event not yet completed');",
             "o.push(e[F.HOLD] ? 'paid, not closed out in Tripleseat' : 'event not yet held');")
    # 6. Ledger and category notes
    h = stmt(h, "  document.getElementById('r-ledger-note').innerHTML =",
             "  document.getElementById('r-ledger-note').innerHTML = byMonth\n"
             "    ? 'Revenue only. Switch to '+per.btn.toLowerCase()+' for commission.'\n"
             "    : (showEarned ? '' : 'Commission starts once qualified sales cross '+fmt(THRESH)+'.');")
    h = stmt(h, "  document.getElementById('r-cat-note').innerHTML =", "  document.getElementById('r-cat-note').innerHTML = '';")
    # 7. Events note
    h = stmt(h, "  document.getElementById('e-note').innerHTML =",
             "  document.getElementById('e-note').innerHTML =\n"
             "    '<strong>'+list.length+' events.</strong> Lost business, prospects and zero-value tastings are not listed.';")
    # 8. Footer: snapshot, terms, disclaimer
    h, n = re.subn(r'<footer>.*?</footer>',
                   '<footer>\n  Tripleseat snapshot ' + snap_label + '. 2026 terms as confirmed August 21, 2026. 2027 terms from the letter of October 30, 2026, countersigned December 15, 2026.<br>\n'
                   '  Working estimates from event records, not a statement of amounts owed.\n</footer>', h, flags=re.S)
    assert n == 1, 'footer not found'
    assert '—' not in h and '&mdash;' not in h, 'em dash on the page'
    return h
