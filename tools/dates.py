"""台股頁的日期選單：把 tw/index.html 另存成當天日期頁，並更新所有台股頁的「交易日」選單。

用法（在 repo 根目錄，prepare.py 產生 tw/index.html 之後）：
    python3 -I tools/dates.py

做的事：
1. 從 tw/index.html 的 <select id="day"> 讀出這一頁的資料日（例如 2026-12-17（四））。
2. 存成 tw/2026-12-17.html（同一天再跑一次就覆蓋，例如 21:45 晚間補齊）。
3. 更新 tw/dates.json（所有日期，新到舊）。
4. 改寫 tw/index.html 與每個 tw/YYYY-MM-DD.html 的選單：列出全部日期，選了就跳到那一天；
   最新一天連到 tw/（即 index.html）。舊日期頁另加「回到最新」連結，導覽列換成 index.html 目前的版本。
"""
import json, os, re, sys

TW = 'tw'
DATE_RE = re.compile(r'(\d{4}-\d{2}-\d{2})（(.)）')
SELECT_RE = re.compile(r'<select id="day"[^>]*>.*?</select>', re.S)
NAV_RE = re.compile(r'<nav class="site"[^>]*>.*?</nav>', re.S)
LATEST_RE = re.compile(r'\s*<a id="tolatest"[^>]*>.*?</a>', re.S)


def read(p):
    return open(p, encoding='utf-8').read()


def write(p, s):
    open(p, 'w', encoding='utf-8').write(s)


def page_date(html):
    m = SELECT_RE.search(html)
    if not m:
        sys.exit('找不到 <select id="day">')
    sel = m.group(0)
    opt = re.search(r'<option[^>]*selected[^>]*>(.*?)</option>', sel) or re.search(r'<option[^>]*>(.*?)</option>', sel)
    d = DATE_RE.search(opt.group(1)) if opt else None
    if not d:
        sys.exit('選單裡讀不到日期')
    return d.group(1), d.group(2)


index_path = os.path.join(TW, 'index.html')
index = read(index_path)
day, wd = page_date(index)

# 1–2. 存當天日期頁（先用 index 的內容）
write(os.path.join(TW, f'{day}.html'), index)

# 3. 收集所有日期頁
pages = {}
for f in os.listdir(TW):
    m = re.fullmatch(r'(\d{4}-\d{2}-\d{2})\.html', f)
    if m:
        pages[m.group(1)] = page_date(read(os.path.join(TW, f)))[1]
dates = sorted(pages, reverse=True)
latest = dates[0]
if day != latest:
    sys.exit(f'tw/index.html 是 {day}，但已有更新的日期頁 {latest}；請確認來源頁日期')
label = {d: f'{d}（{pages[d]}）' for d in dates}
write(os.path.join(TW, 'dates.json'),
      json.dumps({'latest': latest, 'dates': [{'date': d, 'label': label[d]} for d in dates]},
                 ensure_ascii=False, indent=1) + '\n')

nav = NAV_RE.search(index)


def render(html, cur):
    opts = ''.join(
        f'<option value="{"./" if d == latest else d + ".html"}"{" selected" if d == cur else ""}>{label[d]}</option>'
        for d in dates)
    sel = f'<select id="day" onchange="location.href=this.value">{opts}</select>'
    html = SELECT_RE.sub(lambda m: sel, html, count=1)
    html = LATEST_RE.sub('', html)
    if cur != latest:
        link = f'\n  <a id="tolatest" href="./" style="font-size:14px">回到最新（{latest[5:].replace("-", "/")}）</a>'
        html = html.replace('</label>', '</label>' + link, 1) if '</label>' in html else html
    if nav:
        html = NAV_RE.sub(lambda m: nav.group(0), html, count=1)
    for bad in ('yongi', '@gmail', 'Duet', '頻道'):
        if bad in html:
            sys.exit(f'{cur} 頁含有不應公開的字串：{bad}')
    return html


for d in dates:
    p = os.path.join(TW, f'{d}.html')
    write(p, render(read(p), d))
write(index_path, render(read(index_path), latest))
print('ok', latest, '共', len(dates), '天：', ', '.join(dates))
