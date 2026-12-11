#!/usr/bin/env python3
"""Merge parts/scores_g*.csv -> scores_all.csv + coverage.json + QC flags (city avg consistency, dupes, missing schools)."""
import csv,glob,os,json
from collections import Counter,defaultdict
DATA=os.path.expanduser('~/workspace/goals/goal/hidden_files/data')
master=[r for r in csv.DictReader(open(f'{DATA}/schools_master.csv',encoding='utf-8-sig')) if r['is_test_entry']=='false']
rows=[]
for fn in sorted(glob.glob(f'{DATA}/parts/scores_g*.csv')):
    for r in csv.DictReader(open(fn,encoding='utf-8-sig')):
        r['_part']=os.path.basename(fn); rows.append(r)
print('parts rows',len(rows))
# dedupe by school+subject keep first, flag dupes
seen={}; dup=[]
for r in rows:
    k=(r['school_name'],r['subject'])
    if k in seen: dup.append(k)
    else: seen[k]=r
rows=list(seen.values())
fields=[f for f in rows[0].keys() if not f.startswith('_')] if rows else []
with open(f'{DATA}/scores_all.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore'); w.writeheader(); w.writerows(rows)
def complete(r): return all(r.get(f'score_{y}') for y in (112,113,114))
def any_score(r): return any(r.get(f'score_{y}') for y in (112,113,114))
byschool=defaultdict(list)
for r in rows: byschool[r['school_name']].append(r)
cov={'total_schools':len(master),'schools_with_rows':len(byschool),
 'missing_schools':[m['school_name'] for m in master if m['school_name'] not in byschool],
 'rows':len(rows),'dupes':dup,
 'subject_complete':{},'subject_partial':{},'subject_missing':{},'metric_counts':dict(Counter(r['metric_name'] for r in rows)),
 'confidence_counts':dict(Counter(r['confidence'] for r in rows))}
for subj in ['國語','英語','數學']:
    rs=[r for r in rows if r['subject']==subj]
    cov['subject_complete'][subj]=sum(complete(r) for r in rs)
    cov['subject_partial'][subj]=sum(any_score(r) and not complete(r) for r in rs)
    cov['subject_missing'][subj]=sum(not any_score(r) for r in rs)
cov['schools_3subj_complete']=sum(1 for s,rs in byschool.items() if len(rs)==3 and all(complete(r) for r in rs))
# city consistency: same subject+metric-family+year city values should cluster
city=defaultdict(Counter)
for r in rows:
    fam='答對率' if '答對率' in r['metric_name'] else ('量尺' if '量尺' in r['metric_name'] else '其他')
    for y in (112,113,114):
        v=r.get(f'city_{y}')
        if v: city[(r['subject'],fam,y)][v]+=1
cov['city_value_clusters']={str(k):dict(v.most_common(8)) for k,v in sorted(city.items())}
# by district / public-private
for key in ['district','public_private']:
    d={}
    for m in master:
        d.setdefault(m[key],{'total':0,'complete3':0}); d[m[key]]['total']+=1
    for s,rs in byschool.items():
        if len(rs)==3 and all(complete(r) for r in rs):
            d[rs[0][key]]['complete3']+=1
    cov[f'by_{key}']=d
json.dump(cov,open(f'{DATA}/coverage.json','w'),ensure_ascii=False,indent=2)
print(json.dumps(cov,ensure_ascii=False,indent=2)[:6000])
