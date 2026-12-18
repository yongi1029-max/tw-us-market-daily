# 台股・美股盤後分析

靜態網站（GitHub Pages）。台股、美股、ETF、加密貨幣、匯市、債市六區，共用淺色版面與上方選單。

- `index.html`：首頁，六張卡片顯示各區資料日與重點數字
- `tw/`：台股盤後分析（`index.html` 是最新一天；`YYYY-MM-DD.html` 是各交易日，`dates.json` 是日期清單，頁首「交易日」選單可切換）
- `us/`：美股盤後分析
- `etf/`：台股 ETF（讀取同站 `/tw-etf-site/data/` 的資料檔）
- `crypto/`：加密貨幣（讀取同站 `/crypto-tracker/data.json`）
- `fx/`：匯市（讀取 `data/macro.json`）
- `bond/`：債市（讀取 `data/macro.json`）
- `assets/`：共用樣式與程式

每個數字都標註來源與資料日；來源資料過期時頁面會顯示提醒。
內容為 AI 整理的公開資訊與分析研判，不構成投資建議。

## 每日更新

台股、美股：排程更新頁面後，把同一份 HTML 存檔，再執行（會去除個資並加上六區選單）：

```
python3 -I tools/prepare.py tw 台股來源.html tw/index.html
python3 -I tools/prepare.py us 美股來源.html us/index.html
```

台股另外再跑一次（另存當天日期頁並更新所有台股頁的日期選單；同一天再跑會覆蓋）：

```
python3 -I tools/dates.py
```

匯市、債市：照 `tools/MACRO.md` 更新 `data/macro.json`。

ETF、加密貨幣：不用做事，頁面直接讀取各自網站的最新資料。

然後 commit、push 到 main，GitHub Pages 會自動重新部署。
