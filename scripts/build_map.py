"""Build a portable map. Optionally validate all destinations against cached TPxxx.txt files."""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
WEB = ROOT / 'web'


def rows(name):
    with (DATA / (name + '.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def pick(row, fields):
    return {k: row[k] for k in fields.split()}


schools = {s['school_id']: dict(pick(s, 'school_name district public_private address lat lng school_site_li no_district_reason'), scores=[], extra=[])
           for s in rows('schools_map')}
master = {s['school_id']: s for s in rows('schools_master') if s['is_test_entry'] == 'false'}
assert len(schools) == 154 and schools.keys() == master.keys()
# No identifiable assessment section in these documents.
no_section = {'TP009', 'TP040', 'TP112', 'TP134'}
for key, school in schools.items():
    m = master[key]
    assert m['school_name'] == school['school_name']
    school['plan'] = m['school_page_url']
    if key.startswith('MOE'):
        host = {'MOE333611':'hpees','MOE353603':'cips','MOE383611':'bjps','MOE383612':'cnps',
                'MOE413609':'hops','MOE423605':'htes','MOE423607':'cyps'}[key]
        school['site'] = f'https://www.{host}.tp.edu.tw/'
        section = {'cnps':'CurriculumPlan', 'hops':'7001', 'cyps':'t'}.get(host)
        if section:
            school['plan'] = school['site']+'nss/s/main/p/'+section
        if host == 'htes':
            school['plan'] = 'https://drive.google.com/drive/folders/1LJMyLq6Y-kC2cl3KhIjU4-D1GEgLjJvN'
    school['pdf'] = m['item1_url'] if key != 'TP107' else ''
    if school['pdf']:
        assert school['pdf'] == f"https://tten.tp.edu.tw/Login/DownloadOSchoolPlan?SPID={m['spid']}&item=item1"
        assert m['plan_year'] == '115'

for r in (rows('assessment_details') if (DATA / 'assessment_details.csv').is_file() else []):
    s = schools[r['school_id']]
    assert s['pdf'] == r['source_url'] and r['confidence'] in ('high', 'medium')
    s['extra'].append(pick(r, 'subject year metric value unit scope page note confidence method'))

scores = rows('scores_map_ready')
for r in scores:
    key, subject = r['school_id'], r['subject']
    s = schools[key]
    rec = pick(r, 'subject metric_family special_ed_scope confidence missing_reason notes source_page benchmark_warning')
    for name in ['score', 'city', 'gap']:
        rec[name] = [r[f'{name}_{year}'] for year in (112, 113, 114)]
    match = re.search(r'p\.(\d+)', r['source_page'])
    page = int(match[1]) if match and key not in no_section else None
    if page:
        assert r['source_url'] == s['pdf']
        if key == 'TP070':
            page = {'國語': 45, '數學': 50, '英語': 56}[subject]
        if key == 'TP100' and subject == '國語':
            page = 28
        if not rec['score'][2]:
            page = next((int(x['page']) for x in s['extra'] if x['year'] == '114' and x['subject'] == subject), page)
    rec['page'] = page
    s['scores'].append(rec)

for key, s in schools.items():
    assert sorted(x['subject'] for x in s['scores']) == sorted(['國語','英語','數學'])
    s['scores'].sort(key=lambda x: '國語英語數學'.index(x['subject']))
    pages = [x['page'] for x in s['scores'] + s['extra'] if x['page']]
    if len(sys.argv) > 1 and s['pdf']:
        count = (Path(sys.argv[1]) / (key + '.txt')).read_text().count('\f')
        assert count and all(1 <= int(p) <= count for p in pages), key
    s['status'] = ('三年完整' if all(all(x['score']) for x in s['scores']) else
                   '部分資料' if s['extra'] or any(any(x['score']) for x in s['scores']) else
                   '僅有分析' if pages else '未查得')
print(Counter(s['status'] for s in schools.values()))
print('PDF', sum(bool(s['pdf']) for s in schools.values()), 'sections', sum(bool(s['scores'][0]['page']) for s in schools.values()))

li = {r['district']+r['li']: dict(pick(r, 'mapping_type housing_sample_flag housing_transaction_count median_price_per_ping_twd'), zones=[])
      for r in rows('li_map_layer')}
zones = rows('school_district_li')
for r in zones:
    assert r['matched_school_id'] in schools
    li[r['li_district']+r['li']]['zones'].append(pick(r, 'matched_school_id neighborhood_start neighborhood_end is_whole_li district_type note'))
geo = json.loads((DATA/'li_boundaries.geojson').read_text())
assert {f['properties']['district']+f['properties']['li'] for f in geo['features']} == li.keys()
assert len(li) == 456 and len(zones) == 1252
assert Counter(v['housing_sample_flag'] for v in li.values()) == {'足夠':435, '不足':11, '無交易':10}
assert Counter(r['subject'] for r in scores if r['main_layer_eligible']=='true') == {'國語':99,'英語':99,'數學':102}
assert sum(r['composite_eligible_114']=='true' for r in rows('schools_map')) == 90
assert next(r['composite_gap_114'] for r in rows('schools_map') if r['school_id']=='TP049') == '5.3367'
assert [[float(n) for n in r['score']] for r in schools['TP049']['scores']] == [[72.85,78.1,81.22],[83.3,84.09,85.69],[72.58,76.87,75.6]]
assert [x['page'] for x in schools['TP148']['scores']] == [7,11,9]

payload = json.dumps([schools,li,geo],ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
out = (WEB/'template.html').read_text()
for name in ['vendor/leaflet.css','vendor/leaflet.js','vendor/LICENSE','map.js']:
    out = out.replace('{{'+name+'}}', (WEB/name).read_text())
(ROOT/'index.html').write_text(out.replace('{{DATA}}',payload))
