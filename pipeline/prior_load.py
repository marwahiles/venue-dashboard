from common import *
import config
import common
# Last week's published dashboard held Sydney and Robert at the signed contract (Nov 1 pending edit, cleared in the CRM by Nov 8).
HELD_LAST_WEEK = []  # Nov 15 dashboard holds = current PENDING_EDITS (Becca & Chad's)
def load_prior():
    keep = list(common.PENDING_EDITS); common.PENDING_EDITS[:] = keep + HELD_LAST_WEEK
    try:
        E=[]
        for v,f in (('astorian',config.BASELINE+'/astorian_event.csv'),('lt',config.BASELINE+'/lt_event.csv')):
            h,rows=read(f); E+=events(v,h,rows)
    finally:
        common.PENDING_EDITS[:] = keep
    return E
