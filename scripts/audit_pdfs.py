"""Retrieve official item1 documents to a private cache before validating page numbers."""
import subprocess
import csv
import sys
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
cache = Path(sys.argv[1]).resolve()
cache.mkdir(parents=True, exist_ok=True)
with (root/'data/schools_master.csv').open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['is_test_entry']=='true' or not r['item1_url']:
            continue
        key = r['school_id']
        time.sleep(.6)
        data = subprocess.check_output(['curl', '-fsSL', '--retry','2','--max-time','90', r['item1_url']])
        if key == 'TP107' and '查無檔案'.encode() in data:
            continue
        if not data.startswith(b'%PDF') or key == 'TP107':
            raise ValueError(f'{key} PDF availability changed. Check source before rebuilding.')
        subprocess.run(['pdftotext','-layout','-',str(cache/(key+'.txt'))], input=data, check=True)
