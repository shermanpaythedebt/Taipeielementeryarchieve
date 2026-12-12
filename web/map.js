const el = id => document.getElementById(id);
const info = el('info'), query = el('search'), area = el('area');
const esc = x => String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const link = (url, title, style='') => '<a class="'+style+'" target="_blank" rel="noopener noreferrer" href="'+esc(url)+'">'+esc(title)+'</a>';
const short = s => s.school_name.replace('臺北市','').replace(s.district,'').replace('國民小學','國小');
const entries = Object.entries(schools);
const districts = [...new Set(entries.map(([,s])=>s.district))].sort();
districts.forEach(d=>area.add(new Option(d,d)));
const map = L.map('map',{minZoom:10,maxZoom:18,zoomSnap:0.25,zoomDelta:1,scrollWheelZoom:true}).setView([25.07,121.54],12);
map.attributionControl.setPrefix(false);
map.attributionControl.addAttribution('臺北市教育局、民政局 · 內政部實價登錄 · © OpenStreetMap contributors (ODbL) · Leaflet');
const colors = ['#f7edcd','#e2dda8','#a7d0b0','#59af9e','#237d81'];
el('scale').style.background='linear-gradient(to right,'+colors.map((c,i)=>c+' '+i*20+'% '+(i+1)*20+'%').join(',')+')';
const price = v => v.housing_sample_flag==='足夠' ? (+v.median_price_per_ping_twd/10000).toFixed(1)+' 萬／坪' : '樣本'+v.housing_sample_flag.replace('無交易','為零');
const keyOf = f => f.properties.district+f.properties.li;
const polygons = {}, pins = {};
let current = '', selectedLi = '';
const layer = L.geoJSON(boundaries,{
  style(f){
    const k=keyOf(f), v=villages[k], selected=k===selectedLi || v.zones.some(z=>z.matched_school_id===current);
    const index=[50,70,90,110].filter(n=>+v.median_price_per_ping_twd>=n*10000).length;
    return {fillColor:v.housing_sample_flag==='足夠'?colors[index]:'#cdd6d6',fillOpacity:.89,
      weight:selected?3:.8,color:selected?'#af421d':'#fff',dashArray:selected&&v.mapping_type!=='單校整里'?'5 4':null};
  },
  onEachFeature(f,l){
    const k=keyOf(f);
    polygons[k]=l;
    l.bindTooltip(esc(k+' · '+price(villages[k])),{sticky:true}).on('click',()=>showLi(k));
  }
}).addTo(map);
const centers = {北投區:[25.15,121.50],士林區:[25.129,121.565],內湖區:[25.088,121.592],南港區:[25.038,121.61],文山區:[24.993,121.573],信義區:[25.03,121.575],大安區:[25.025,121.542],松山區:[25.06,121.56],中山區:[25.077,121.538],中正區:[25.034,121.516],萬華區:[25.029,121.497],大同區:[25.069,121.514]};
const labels = L.layerGroup(districts.map(d=>L.tooltip({className:'label',permanent:true,direction:'center',pane:'tooltipPane'}).setLatLng(centers[d]).setContent(d)));
function updateZoom(){
  const z=map.getZoom();
  if(z<14 && (z>=12 || map.getSize().x>550)) labels.addTo(map); else labels.remove();
  el('map').classList.toggle('overview',z<12);
  el('map').classList.toggle('nearby',z>=14);
}
map.on('zoomend',updateZoom);
updateZoom();
for(const [id,s] of entries){
  const icon=L.divIcon({className:'pin '+(s.public_private==='私立'?'private':''),html:'<div class="dot"></div>',iconSize:[20,20]});
  pins[id]=L.marker([+s.lat,+s.lng],{title:s.school_name,icon,riseOnHover:true}).addTo(map)
    .bindTooltip(esc(short(s)+' · '+s.status)).on('click',()=>showSchool(id));
}
function select(id='',k=''){
  if(current && pins[current])pins[current].closeTooltip();
  current=id; selectedLi=k;
  for(const [i,p] of Object.entries(pins)) p.getElement().classList.toggle('active',i===id);
  layer.resetStyle();
  for(const [name,p] of Object.entries(polygons)) if(name===k||villages[name].zones.some(z=>z.matched_school_id===id))p.bringToFront();
  info.scrollTop=0;
}
function row(attr,id,title,note){
  return '<button class="row" data-'+attr+'="'+esc(id)+'"><span>'+esc(title)+'</span><small>'+esc(note)+' ›</small></button>';
}
function showLi(k){
  const v=villages[k];
  select('',k);
  map.fitBounds(polygons[k].getBounds(),{padding:[22,22],maxZoom:16,animate:false});
  info.innerHTML='<small>115 學年度 · '+esc(v.mapping_type)+'</small><h2>'+esc(k)+'</h2><h3>'+price(v)+' · '+v.housing_transaction_count+' 筆</h3><small>2024/12/12–2026/11/15 住宅成交，未調整屋齡</small><section>戶籍學區與鄰別</section>'+
  v.zones.map(z=>{
    const range=z.is_whole_li==='true'?'全里':z.neighborhood_start+'–'+(z.neighborhood_end||'末')+' 鄰';
    return row('school',z.matched_school_id,short(schools[z.matched_school_id]),range+' · '+z.district_type)+(z.note?'<small>'+esc(z.note)+'</small><br>':'');
  }).join('')+'<p class="muted">共同學區及分鄰以當年度招生公告為準。</p>';
}
function subject(s,r){
  const extra=s.extra.filter(x=>x.subject===r.subject).sort((a,b)=>b.year-a.year);
  let h='<section><div class="title"><b>'+r.subject+'</b>'+(r.page?link(s.pdf+'#page='+r.page,'原文第 '+r.page+' 頁 ↗'):'')+'</div>';
  if(r.score.some(Boolean)){
    const unit=r.metric_family==='量尺分數'?'分':'%';
    h+='<small>'+esc(r.metric_family+'（'+unit+'） · '+r.special_ed_scope)+'</small><table><thead><tr><th>學年度</th><th>112</th><th>113</th><th>114</th></tr></thead><tbody>';
    for(const [key,label] of [['score','本校'],['city','北市'],['gap',unit==='分'?'差距（分）':'差距（百分點）']]){
      h+='<tr><td>'+label+'</td>'+r[key].map(v=>'<td>'+(v===''?'—':(key==='gap'&&+v>0?'+':'')+(+v).toFixed(2))+'</td>').join('')+'</tr>';
    }
    h+='</tbody></table>';
  }
  if(extra.length){
    h+='<div class="muted">原文補充 · 不併入綜合比較</div>';
    for(const year of new Set(extra.map(x=>x.year))){
      const list=extra.filter(x=>x.year===year);
      h+='<p><b>'+year+'</b>　'+list.map(x=>esc(x.metric+' '+x.value+x.unit)).join('、')+'</p>';
      h+='<small>'+esc([...new Set(list.map(x=>x.scope))].join('／'))+' · '+link(s.pdf+'#page='+list[0].page,'第 '+list[0].page+' 頁')+'</small>';
    }
    for(const n of new Set(extra.map(x=>x.note).filter(Boolean)))h+='<p class="muted">'+esc(n)+'</p>';
  }
  if(r.missing_reason && !extra.length) h+='<p class="muted">'+esc(r.missing_reason)+'</p>';
  if(r.benchmark_warning)h+='<small>'+esc(r.benchmark_warning)+'</small>';
  const evidence=[r.source_page,r.notes,...new Set(extra.map(x=>x.method+' · '+x.confidence))].filter(Boolean);
  if(evidence.length) h+='<details><summary>查核註記</summary>'+evidence.map(x=>'<p>'+esc(x)+'</p>').join('')+'</details>';
  return h+'</section>';
}
function showSchool(id){
  const s=schools[id], k=s.district+s.school_site_li;
  select(id);
  map.setView(pins[id].getLatLng(),Math.max(15,map.getZoom()),{animate:false});
  pins[id].openTooltip();
  const pages=s.scores.map(x=>x.page).filter(Boolean);
  const first=pages.length?Math.min(...pages):null;
  const url=first?s.pdf+'#page='+first:s.plan||s.site;
  const action=first?'學力分析 · 第 '+first+' 頁 ↗':s.plan?'校方課程計畫 ↗':'學校官網 ↗';
  const zones=Object.keys(villages).filter(name=>villages[name].zones.some(z=>z.matched_school_id===id));
  info.innerHTML='<div class="title"><small>'+esc(s.district+' · '+s.public_private)+'</small><span class="tag">'+s.status+'</span></div><h2>'+esc(short(s))+'</h2><small>'+esc(s.address)+'</small>'+
    '<div class="links">'+link(url,action,'primary')+(first?link(s.plan,'115 課程計畫'):s.pdf?link(s.pdf,'背景文件'):s.plan&&s.site?link(s.site,'學校官網'):link('https://tten.tp.edu.tw/Login/PlanView','市府查詢'))+'</div>'+
    '<small>'+(first?'115 課程計畫收錄的歷年檢測。若瀏覽器下載 PDF，請依頁碼開啟。':'未找到可定位的學力分析頁，以上提供查詢入口。')+'</small>'+
    row('li',k,'校址 · '+k,price(villages[k]))+
    (zones.length?'<details><summary>查詢學區 '+zones.length+' 里房價與鄰別 · 虛線表示非單校整里</summary>'+zones.map(z=>row('li',z,z,price(villages[z]))).join('')+'</details>':'<small>'+esc(s.no_district_reason)+'</small>')+
    s.scores.map(r=>subject(s,r)).join('')+'<p class="muted">各校指標與特殊生口徑不同，請勿直接排名。— 表示資料不足。</p>';
}
function list(){
  const clean=x=>x.replaceAll('薇閣國小','薇閣小學').replaceAll('台','臺').replaceAll('微格','薇閣').replaceAll('國民小學','小學').replaceAll('國小','小學');
  const q=clean(query.value.trim()), d=area.value;
  const results=entries.filter(([,s])=>(!d||s.district===d)&&clean(s.school_name+s.district).includes(q));
  const names=Object.keys(villages).filter(k=>(!d||k.startsWith(d))&&clean(k).includes(q));
  info.scrollTop=0;
  const count = status => entries.filter(([,s])=>s.status===status).length;
  info.innerHTML='<small>115 學年度課程計畫　·　112–114 檢測</small><h2>'+(d||'臺北市')+' · '+results.length+' 校</h2>'+
    (!q&&!d?'<p>點選學校查看各科成績與原文，點選里界查房價和戶籍學區。</p><details><summary>' + count('三年完整') + ' 校三年完整 · ' + count('部分資料') + ' 校有部分數據</summary>另有 ' + count('僅有分析') + ' 校僅有分析，' + count('未查得') + ' 校未找到分析頁。各校指標不同，無法直接排名。房價為近兩年住宅成交中位數，未控制屋齡與坪數，少於 5 筆不顯示。門牌對里圖層授權待確認，僅供內部核對。</details>':'')+
    (q?names.map(k=>row('li',k,k,price(villages[k]))).join(''):'')+
    results.map(([id,s])=>row('school',id,short(s),s.district+' · '+s.status)).join('')+
    (!results.length&&!names.length?'查無結果，請更換關鍵字。':'');
}
info.onclick=e=>{
  const b=e.target.closest('button');
  if(b?.dataset.school)showSchool(b.dataset.school);
  if(b?.dataset.li)showLi(b.dataset.li);
};
query.oninput=list;
query.onkeydown=e=>{if(e.key==='Enter'){query.blur(); info.querySelector('button')?.click()}};
area.onchange=()=>{
  select(); list();
  const bounds=L.latLngBounds();
  for(const [k,l] of Object.entries(polygons))if(k.startsWith(area.value))bounds.extend(l.getBounds());
  map.fitBounds(bounds,{padding:[14,14],animate:false});
};
el('reset').onclick=()=>{query.value='';area.value='';area.onchange()};
el('reset').click();
