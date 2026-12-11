import csv, json, pathlib, shutil, collections, statistics
root=pathlib.Path.home()/"workspace/goals/goal/hidden_files/data"
p2=root/"phase2"; parts=p2/"parts"
def read(p): return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def write(p,rows,fields=None):
    fields=fields or list(rows[0].keys())
    with open(p,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
master=[r for r in read(root/"schools_master.csv") if r['is_test_entry']!='true']
coords={r['school_id']:r for r in read(parts/"coordinates/school_coordinates.csv")}
comp={r['school_id']:r for r in read(parts/"scores_map/scores_composite.csv")}
scores=read(parts/"scores_map/scores_map_ready.csv")
score_by={(r['school_id'],r['subject']):r for r in scores}
without={r['school_id']:r for r in read(parts/"district_geo/schools_without_district.csv")}
district_rows=read(parts/"district_geo/school_district_li.csv")
dist_schools=set(r['matched_school_id'] for r in district_rows)
# point in polygon
geo=json.load(open(parts/"district_geo/li_boundaries.geojson"))
def ring_contains(x,y,ring):
    inside=False; n=len(ring); j=n-1
    for i in range(n):
        xi,yi=ring[i][0],ring[i][1]; xj,yj=ring[j][0],ring[j][1]
        if ((yi>y)!=(yj>y)) and (x < (xj-xi)*(y-yi)/(yj-yi)+xi): inside=not inside
        j=i
    return inside
def poly_contains(x,y,poly): # list rings
    return ring_contains(x,y,poly[0]) and not any(ring_contains(x,y,r) for r in poly[1:])
def find_li(x,y):
    for feat in geo['features']:
        g=feat['geometry']; polys=[g['coordinates']] if g['type']=='Polygon' else g['coordinates'] if g['type']=='MultiPolygon' else []
        # bbox quick
        for poly in polys:
            xs=[c[0] for c in poly[0]]; ys=[c[1] for c in poly[0]]
            if min(xs)<=x<=max(xs) and min(ys)<=y<=max(ys) and poly_contains(x,y,poly):
                pr=feat['properties']; return pr.get('district',''),pr.get('li',''),pr.get('li_code','')
    return '','',''
print("geo props sample",geo['features'][0]['properties'],len(geo['features']))
schools=[]
for m in master:
    sid=m['school_id']; c=coords.get(sid,{}); cp=comp.get(sid,{})
    lat=float(c['lat']) if c.get('lat') else None; lng=float(c['lng']) if c.get('lng') else None
    sd,sl,sc=find_li(lng,lat) if lat else ('','','')
    row=dict(school_id=sid,school_name=m['school_name'],district=m['district'],public_private=m['public_private'],
      address=c.get('address',''),lat=c.get('lat',''),lng=c.get('lng',''),coord_precision=c.get('precision',''),coord_source=c.get('coord_source',''),
      school_site_district=sd,school_site_li=sl,school_site_li_code=sc,
      has_school_district=str(sid in dist_schools).lower(),
      no_district_reason=without.get(sid,{}).get('reason_category',''),
      composite_gap_112=cp.get('composite_gap_112',''),composite_gap_113=cp.get('composite_gap_113',''),composite_gap_114=cp.get('composite_gap_114',''),
      composite_eligible_114=cp.get('composite_eligible_114',''),composite_scope=cp.get('composite_scope',''),composite_metric_mix=cp.get('composite_metric_mix',''),
      plan_url=m.get('school_page_url',''))
    for subj in ['國語','英語','數學']:
        s=score_by.get((sid,subj),{})
        row[f'gap114_{subj}']=s.get('gap_114',''); row[f'eligible114_{subj}']=s.get('main_layer_eligible','')
        row[f'metric_{subj}']=s.get('metric_family',''); row[f'effective_scope_{subj}']=s.get('effective_scope','')
    schools.append(row)
write(p2/"schools_map.csv",schools)
# li layer
summary=read(parts/"district_geo/li_school_summary.csv")
housing={(r['district'],r['li']):r for r in read(parts/"housing/housing_by_li.csv")}
li_rows=[]
for s in summary:
    ids=[x for x in s['school_ids'].split(';') if x] if s['school_ids'] else []
    # check separator
    if len(ids)==1 and ',' in ids[0]: ids=ids[0].split(',')
    elig=[i for i in ids if comp.get(i,{}).get('composite_eligible_114')=='true']
    gaps=[float(comp[i]['composite_gap_114']) for i in elig]
    single = len(ids)==1
    chor = gaps[0] if single and elig else ''
    reason = '' if chor!='' else ('single_school_not_composite_eligible' if single else 'multi_school_li_no_single_value_use_neighborhood_or_school_layer')
    h=housing.get((s['district'],s['li']),{})
    li_rows.append(dict(district=s['district'],li=s['li'],mapping_type=s['mapping_type'],school_count=s['school_count'],schools=s['schools'],school_ids=s['school_ids'],
      has_common=s['has_common'],has_partial=s['has_partial'],
      composite_eligible_school_count=len(elig),composite_eligible_school_ids=';'.join(elig),
      composite_gap114_min=min(gaps) if gaps else '',composite_gap114_max=max(gaps) if gaps else '',
      li_choropleth_composite_gap114=chor,li_choropleth_reason=reason,
      median_price_per_ping_twd=h.get('median_price_per_ping_twd',''),housing_transaction_count=h.get('transaction_count',''),
      housing_sample_flag=h.get('sample_flag',''),housing_period_start=h.get('period_start',''),housing_period_end=h.get('period_end','')))
write(p2/"li_map_layer.csv",li_rows)
# copy main deliverables
copies=[("district_geo/school_district_li.csv","school_district_li.csv"),("district_geo/li_school_summary.csv","li_school_summary.csv"),
("district_geo/schools_without_district.csv","schools_without_district.csv"),("district_geo/li_boundaries.geojson","li_boundaries.geojson"),
("district_geo/neighborhood_boundaries.geojson","neighborhood_boundaries.geojson"),("coordinates/school_coordinates.csv","school_coordinates.csv"),
("housing/housing_by_li.csv","housing_by_li.csv"),("scores_map/scores_map_ready.csv","scores_map_ready.csv"),
("scores_map/scores_composite.csv","scores_composite.csv"),("scores_map/experimental_scores.csv","experimental_scores.csv"),
("scores_map/experimental_schools_check.md","experimental_schools_check.md")]
for src,dst in copies: shutil.copyfile(parts/src,p2/dst)
# coverage
cov={}
cov['schools_total']=len(schools)
cov['coord_precision']=dict(collections.Counter(r['coord_precision'] for r in schools))
cov['school_site_li_matched']=sum(1 for r in schools if r['school_site_li'])
cov['school_site_district_mismatch_vs_master']=[r['school_name'] for r in schools if r['school_site_district'] and r['school_site_district']!=r['district']]
cov['with_school_district']=sum(1 for r in schools if r['has_school_district']=='true')
cov['without_school_district']=len(without)
cov['li_total']=len(li_rows)
cov['li_mapping_type']=dict(collections.Counter(r['mapping_type'] for r in li_rows))
cov['li_single_school_choropleth_composite114']=sum(1 for r in li_rows if r['li_choropleth_composite_gap114']!='')
cov['li_with_any_composite_eligible_school']=sum(1 for r in li_rows if r['composite_eligible_school_count']>0)
cov['housing_sample_flag']=dict(collections.Counter(r['housing_sample_flag'] for r in li_rows))
for subj in ['國語','英語','數學']:
    cov[f'eligible114_{subj}_schools']=sum(1 for r in schools if r[f'eligible114_{subj}']=='true')
cov['composite_eligible_114_schools']=sum(1 for r in schools if r['composite_eligible_114']=='true')
cov['dongmen']=[r for r in schools if '東門' in r['school_name']]
cov['dongmen_district_rows']=[r for r in district_rows if r['matched_school_id']==cov['dongmen'][0]['school_id']]
json.dump(cov,open(p2/"coverage_phase2.json",'w'),ensure_ascii=False,indent=2)
print(json.dumps({k:v for k,v in cov.items() if k not in('dongmen','dongmen_district_rows')},ensure_ascii=False,indent=2))
print("dongmen",cov['dongmen']); print("dongmen rows",len(cov['dongmen_district_rows']))
