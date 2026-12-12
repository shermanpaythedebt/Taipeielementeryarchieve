"""Compare the default TTEN catalogue with the IDs behind the published map."""
import csv
import html
import re
import subprocess
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse

root = Path(__file__).resolve().parents[1]
url = 'https://tten.tp.edu.tw/Login/PlanView'


def fetch(target):
    time.sleep(.6)
    return subprocess.check_output(['curl', '-fsSL', '--retry', '2', '--max-time', '45', target]).decode('utf-8-sig')


first = fetch(url)
key, year = re.search(r'<option selected="selected" value="(\d+)">(\d{3})</option>', first).groups()
pages = max(map(int, re.findall(r'page=(\d+)', first)))
print(year, pages, flush=True)
catalog = set()
for n in range(1, pages + 1):
    page = first if n == 1 else fetch(f'{url}?page={n}&SPAID={key}')
    links = re.findall(r'href="(/Login/SchoolDownloadFile\?[^"]+)"', page)
    assert links, n
    for link in links:
        args = parse_qs(urlparse(html.unescape(link)).query)
        catalog.add((args['SCHName'][0], args['SPID'][0], year))

with (root / 'data/schools_master.csv').open(encoding='utf-8-sig') as f:
    known = {(s['school_name'], s['spid'], s['plan_year']) for s in csv.DictReader(f) if s['spid']}
print('TTEN', len(catalog), 'master', len(known))
if known != catalog:
    print('New or changed', sorted(catalog - known))
    print('Missing or outdated', sorted(known - catalog))
    raise SystemExit(1)
