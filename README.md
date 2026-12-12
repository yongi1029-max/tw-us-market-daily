# 台股・美股盤後分析

靜態網站（GitHub Pages）。每個交易日收盤後更新。

- `index.html`：首頁，切換台股、美股
- `tw/index.html`：台股盤後分析
- `us/index.html`：美股盤後分析

內容為 AI 整理的公開資訊與分析研判，不構成投資建議。

## 每日更新

排程更新 Duet 裡的頁面後，把同一份 HTML 存檔，再執行：

```
python3 -I tools/prepare.py tw 台股來源.html tw/index.html
python3 -I tools/prepare.py us 美股來源.html us/index.html
```

然後 commit、push 到 main，GitHub Pages 會自動重新部署。
