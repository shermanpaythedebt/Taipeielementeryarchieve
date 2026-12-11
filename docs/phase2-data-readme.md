# 第二階段資料包：可直接建互動地圖（2026-12-11）

## 主檔案
- `schools_map.csv` 154校：地址/座標(OSM校地圖徵中心)/校址所在里(point-in-polygon)/有無學區/三科gap114與eligible/綜合gap。學校點位層主檔。
- `li_map_layer.csv` 456里：學區對應型態、對應學校、綜合eligible校數與gap範圍、單校里著色值 `li_choropleth_composite_gap114`（170里）、房價中位數/筆數/樣本旗標。里著色層主檔；多校里著色值故意留空，須用鄰界層或學校點位，不得平均多校冒充整里。
- `li_boundaries.geojson` 456里 WGS84 簡化版（容差2m）；`neighborhood_boundaries.geojson` 9,609鄰簡化版。
- `school_district_li.csv` 1,252列官方學區對照（140校/456里，單一824/共同428，38列年級例外/試辦註記，完整性見限制）。
- `li_school_summary.csv`、`schools_without_district.csv`（私立12+政大實小+戲曲學院附小=14）。
- `school_coordinates.csv` 154校 school_feature 精度；`housing_by_li.csv` 456里近2年實價中位數；`scores_map_ready.csv` 462列 gap 主指標；`scores_composite.csv` 154校綜合；`experimental_*` 7所實驗國小補查（皆無公開成績，維持缺漏）。
- `coverage_phase2.json` 整合覆蓋率；`QC_REPORT.md` 驗證與限制；`parts/` 各子代理原始產出與README/QC/腳本；`integrate_phase2.py` 整合腳本。

## 覆蓋率摘要
- 學區：140/154校在官方表、456/456里對應；單校整里262、多校/共同/部分194里。
- 座標：154/154 school_feature（校地中心，非校門）；校址里 point-in-polygon 154/154，行政區與master 0不一致。
- 房價：篩選後14,531筆、門牌對里96.2%（13,975筆）；456里中足夠(>=5)435、不足11、無交易10；期間交易日2024-12-12–2026-11-15（登記至2026-11-30，近月申報落差）。
- 成績主指標114 eligible：國99、英99、數102校；三科綜合114可計算90校（同家族58、混合百分點家族32）；單校里可直接著色170里、任一eligible校涵蓋327里。

## 建圖必須顯示的警示
1. 成績為「與同指標家族、同特殊生口徑北市基準差距」，非原始分排名；百分點與量尺分不可同色階；推定口徑、benchmark deviates 列須標示/可篩選；綜合為差距平均且32校混合百分點家族。
2. 多校/共同/部分鄰別里（194里）不可假裝整里屬一校；用鄰界層或點擊列出各鄰學校；年級例外註記不保證全市完整且來源有衝突（見 parts/district_geo/README）。
3. 私立12校無學區、政大實小與戲曲學院附小不在官方學區表，只以點位呈現。
4. 房價為排除特殊關係/預售分件/毛胚/車位價未分列後的一般成屋中位數，未控制屋齡/型態/坪數；不足/無交易21里不著色；未配對556筆偏高價，相關里可能低估；門牌圖層授權未標示，公開前須確認授權或以TGOS/民政局資料重跑。
5. 座標為OSM校地圖徵中心，公開須標示 © OpenStreetMap contributors (ODbL)；政府資料須顯名。
6. 7所實驗國小與其他缺漏校無公開成績，不補值；地圖須顯示缺漏原因。
