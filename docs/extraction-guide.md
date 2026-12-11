# 萃取規範（115學年度課程計畫「一、現況與背景分析」item1）
學校清單：~/workspace/goals/goal/hidden_files/data/schools_tten_115.csv（149筆，含信義區2筆測試用：永吉國民小學(測試用)、測試小學，排除不萃取）
下載+文字萃取：python3 ~/workspace/goals/goal/hidden_files/data/scripts/fetch_item1.py <行政區...>
快取：/tmp/tten_cache/<spid>.pdf / .txt / .snippet.txt（snippet含基本學力命中頁文字）
文字不足（圖表為圖片）時：pdftoppm -png -r 130 -f <頁> -l <頁> /tmp/tten_cache/<spid>.pdf /tmp/tten_cache/<spid>_p<頁> 後用 muse.read 看圖讀值。
## 每校每科一列，欄位（CSV表頭照抄）
school_name,public_private,district,subject,metric_name,score_112,score_113,score_114,city_112,city_113,city_114,district_avg_112,district_avg_113,district_avg_114,source_url,source_page,extraction_method,confidence,missing_reason,checked_at,notes
- subject：國語/英語/數學（英語含英語文）
- public_private：校名含「私立」=私立，其餘=公立
- 指標優先序：平均答對率(%) > 量尺分數 > 中級+高級比率(%，由成就水準表加總，notes註明加總)。metric_name寫明實際指標與含/不含特殊生（若文件有註明），不同指標不得混在同一列的三年值中；三年須同指標，否則缺年留空並說明。
- score=本校，city=臺北市，district_avg=行政區；沒有就留空，不得推算（內文寫「高於北市X%」且本校值已知時，可推算city並在notes/extraction_method註明推算，confidence降為medium）。
- source_url=item1下載連結（https://tten.tp.edu.tw/Login/DownloadOSchoolPlan?SPID=<spid>&item=item1）
- source_page=item1 PDF頁碼與章節（如「PDF p.8，一、現況與背景分析 三、(一)國語 圖1」）；圖表讀值extraction_method寫「圖表標籤讀取」或「圖片圖表目視讀取」，confidence=medium（標籤文字層且經差值驗證可high）；表格文字=high；僅敘述約數（如約高4%）不得填精確值，留空並missing_reason說明。
- 查無該科/未公布/圖表無法可靠讀取：仍要有一列，score留空，missing_reason具體寫明，confidence=low。
- checked_at=2026-12-11
- 期間若非112-114（如111-113），照原期間填入對應年份欄位外的值不要硬塞：在notes寫明實際期間與數值，score欄只填112-114對應年。
