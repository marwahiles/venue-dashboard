"""Single source of paths and dates for a refresh. Set REFRESH_DATE=YYYY-MM-DD (defaults to today, Chicago)."""
import os
from datetime import datetime, timedelta
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
INCOMING = os.path.join(ROOT, 'data', 'incoming')          # this week's four Triple Seat CSVs
BASELINE = os.path.join(ROOT, 'data', 'baseline')          # last week's events CSVs + last week's published.html
PRIOR_HTML = os.path.join(BASELINE, 'published.html')      # the dashboard as published last week
WORK = os.path.join(ROOT, 'build')                         # scratch: json, check.js, docs
WORK_HTML = os.path.join(WORK, 'venue_executive_dashboard.html')
OUT = os.environ.get('OUT_DIR', os.path.join(WORK, 'out'))
SITE_HTML = os.path.join(ROOT, 'site', 'index.html')       # what Netlify publishes
REFRESH = datetime.strptime(os.environ['REFRESH_DATE'], '%Y-%m-%d') if os.environ.get('REFRESH_DATE') else datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
LAST_YEAR = REFRESH.replace(year=REFRESH.year - 1)
SNAP_LABEL = REFRESH.strftime('%B ') + str(REFRESH.day) + REFRESH.strftime(', %Y')   # "November 29, 2026"
DATE_TAG = REFRESH.strftime('%Y-%m-%d')
# Forecast: months of 2026 completed or in progress
ACTUAL_MONTHS_2026 = 12 if REFRESH.year > 2026 else REFRESH.month
def sweep_dates():
    """Candidate stamp baselines: 4 to 13 days before the refresh."""
    return [REFRESH - timedelta(days=d) for d in range(13, 3, -1)]
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
