"""Run the data steps on an explicit set of exports: python3 run_with.py DATE file1.csv file2.csv ..."""
import sys, os, glob, runpy
os.environ['PULL_DATE'] = sys.argv[1]
FILES = sys.argv[2:]
_orig = glob.glob
glob.glob = lambda p, **k: list(FILES) if p.endswith('.csv') else _orig(p, **k)
for s in ('funnel_prep.py', 'tour_prep.py', 'progress_prep.py'):
    sys.argv = [s]; runpy.run_path(s, run_name='__main__')
