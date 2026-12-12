# 國小學力與里房價地圖

在專案根目錄執行 `python scripts/build_map.py`，用瀏覽器開啟產出的 index.html。需 Python 3.10 以上。可離線移動、縮放、搜尋校名或里名，連線後點選校卡上的原文按鈕開啟檢測分析。若裝置忽略 PDF 頁碼，請依按鈕標示跳頁。各校指標和特殊生口徑有別，不適合直接排名。

官方預設 115 學年度名冊與專案相符。147 所實校有 146 份背景文件可下載，142 校有可定位的檢測分析（包含分項、質性或較舊年度）。另 7 所實驗國小連至學校或課程入口。房價圖層授權限制見專案 README。

執行 `python scripts/check_plans.py` 核對最新官方名冊。若學年或 SPID 改變，請重新查核年度、科目與頁數後再建置。靜態頁面不會自行更換年度。

執行 `python scripts/audit_pdfs.py /tmp/tten-text` 重新下載與抽取文字，再執行 `python scripts/build_map.py /tmp/tten-text` 驗證頁碼範圍。連線查核需要 curl，抽取文字需要 Poppler。既有 scores_map_ready.csv 為主要資料，另可在本機使用選配的 assessment_details.csv 補充原始分項，欄位見 build_map.py。頁碼範圍驗證不代表已覆核每張圖表的語意。前端使用 Leaflet 1.9.4，授權見 vendor/LICENSE。
