"""把 Duet 裡的盤後分析頁 HTML 轉成公開網站版本。

用法：python3 -I tools/prepare.py tw|us 來源.html 輸出.html
做的事：移除內部搜尋描述、「預覽版」字樣，加上（或更新）網站導覽列，免責聲明加註「由 AI 整理」。
導覽列連到全站七頁：首頁、台股、美股、ETF、加密貨幣、匯市、債市。已有導覽列時會換成最新版。
"""
import re, sys

market, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
assert market in ("tw", "us")
s = open(src, encoding="utf-8").read()
s = re.sub(r'<meta name="claude:search"[^>]*>\s*\n?', '', s)
s = s.replace('預覽版 · ', '').replace('預覽版', '')
s = s.replace('正式版會直接接官方資料，上面的缺漏都能補齊。', '之後若能接上官方資料，上面的缺漏會再補齊。')
s = s.replace('本頻道台股盤後分析頁', '本站<a href="../tw/">台股盤後分析頁</a>')
if 'nav.site' not in s:
    s = s.replace('</style>', 'nav.site{font-size:15px}nav.site a{display:inline-block;padding:8px 4px}\n</style>', 1)
PAGES = [('home', '首頁', '../'), ('tw', '台股', '../tw/'), ('us', '美股', '../us/'), ('etf', 'ETF', '../etf/'),
         ('crypto', '加密貨幣', '../crypto/'), ('fx', '匯市', '../fx/'), ('bond', '債市', '../bond/')]
navhtml = '<nav class="site" aria-label="網站">' + ' · '.join(
    f'<b>{n}</b>' if k == market else f'<a href="{h}">{n}</a>' for k, n, h in PAGES) + '</nav>'
if 'class="site"' in s:
    s, n = re.subn(r'<nav class="site"[^>]*>.*?</nav>', lambda m: navhtml, s, count=1, flags=re.S)
else:
    s, n = re.subn(r'<div class="brand">(.*?)</div>',
                   lambda m: f'<div class="brand"><a href="../" style="text-decoration:none">{m.group(1)}</a></div>\n  {navhtml}',
                   s, count=1)
if not n:
    sys.exit('找不到 brand 區塊，未加導覽列')
if '由 AI 整理' not in s:
    s = s.replace('分析研判，僅供參考', '分析研判，由 AI 整理，僅供參考', 1)
for bad in ('yongi', '@gmail', 'Duet', '頻道'):
    if bad in s:
        sys.exit(f'輸出含有不應公開的字串：{bad}')
open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
