#!/usr/bin/env python3
"""Download tten 115 item1 (現況與背景分析) for schools in a district list and dump text snippets around 基本學力.
Usage: fetch_item1.py 松山區 信義區   (or --spid <spid> ...)
Cache: /tmp/tten_cache/<spid>.pdf/.txt ; snippet: /tmp/tten_cache/<spid>.snippet.txt
Polite: sequential, 0.5s pause, skip cached.
"""
import csv,os,sys,time,re,subprocess
import requests
DATA=os.path.expanduser('~/workspace/goals/goal/hidden_files/data')
CACHE='/tmp/tten_cache'; os.makedirs(CACHE,exist_ok=True)
rows=list(csv.DictReader(open(f'{DATA}/schools_tten_115.csv',encoding='utf-8-sig')))
args=sys.argv[1:]
if args and args[0]=='--spid':
    sel=[r for r in rows if r['spid'] in args[1:]]
else:
    sel=[r for r in rows if r['district'] in args]
s=requests.Session(); s.headers['User-Agent']='Mozilla/5.0 (Taipei elementary curriculum-plan research)'
for r in sel:
    spid=r['spid']; pdf=f'{CACHE}/{spid}.pdf'; txt=f'{CACHE}/{spid}.txt'
    url=f"https://tten.tp.edu.tw/Login/DownloadOSchoolPlan?SPID={spid}&item=item1"
    status='cached'
    if not (os.path.exists(pdf) and os.path.getsize(pdf)>1000):
        try:
            resp=s.get(url,timeout=90)
            status=f"{resp.status_code} {resp.headers.get('Content-Type')} {len(resp.content)}B"
            if resp.status_code==200 and resp.content[:4]==b'%PDF':
                open(pdf,'wb').write(resp.content)
            else:
                open(f'{CACHE}/{spid}.error.txt','w').write(status+'\n'+resp.text[:500])
                print(r['district'],r['school_name'],status,'NOT-PDF'); continue
        except Exception as e:
            print(r['district'],r['school_name'],'ERROR',e); continue
        time.sleep(0.5)
    if not os.path.exists(txt):
        subprocess.run(['pdftotext','-layout',pdf,txt],check=False)
    text=open(txt,encoding='utf-8',errors='ignore').read() if os.path.exists(txt) else ''
    pages=text.split('\f')
    hits=[i+1 for i,p in enumerate(pages) if '基本學力' in p or '學力檢測' in p]
    # snippet: pages with hits, first 12 such pages
    snip=[]
    for i in hits[:14]:
        snip.append(f"\n===== PDF page {i} =====\n"+pages[i-1][:6000])
    open(f'{CACHE}/{spid}.snippet.txt','w',encoding='utf-8').write(
        f"{r['district']} {r['school_name']} spid={spid}\nitem1_url={url}\npages_total={len(pages)} hit_pages={hits}\n"+''.join(snip))
    print(r['district'],r['school_name'],status,f"pages={len(pages)} hits={hits} chars={len(text)}")
