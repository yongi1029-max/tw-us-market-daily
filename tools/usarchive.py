"""美股盤後頁：保留歷史交易日。

用法：python3 -I tools/usarchive.py 來源.html 輸出資料夾
做的事：
1. 在頁面加上「交易日選單」小程式（已有就不重複加）。選單會讀同資料夾的 days.json，
   列出所有已存的交易日，選了就切到那一天的頁面（最新一天開 index.html）。
2. 寫出 輸出資料夾/index.html 與 輸出資料夾/YYYY-MM-DD.html（同內容，日期取自選單 <select id="day"> 的選項）。
3. 更新 輸出資料夾/days.json（新到舊，每筆 {"d": 日期, "w": 星期}）。

公開網站：python3 -I tools/usarchive.py us/index.html us
私人頁（Duet 頁面）：先把現有 days.json 放進輸出資料夾，再對讀下來的 index.html 執行。
"""
import json, os, re, sys

MARK = '<!--day-switch-->'
JS = MARK + """<script>{const s=document.getElementById('day');if(s){const m=(s.options[0]&&s.options[0].text||'').match(/\\d{4}-\\d{2}-\\d{2}/),cur=m&&m[0];
fetch('days.json',{cache:'no-store'}).then(r=>r.ok?r.json():[]).then(a=>{if(!Array.isArray(a)||!a.length)return;
if(cur&&!a.some(x=>x.d===cur))a.push({d:cur,w:''});a.sort((x,y)=>x.d<y.d?1:-1);s.textContent='';
for(const x of a){const o=document.createElement('option');o.value=x.d;o.textContent=x.d+(x.w?'（'+x.w+'）':'');if(x.d===cur)o.selected=true;s.appendChild(o)}
s.addEventListener('change',()=>{const d=s.value;if(d&&d!==cur)location.href=d===a[0].d?'index.html':d+'.html'})}).catch(()=>{})}}</script>
"""


def main():
    src, out = sys.argv[1], sys.argv[2]
    s = open(src, encoding='utf-8').read()
    m = re.search(r'<select id="day"><option>(\d{4}-\d{2}-\d{2})（(.)）</option>', s)
    if not m:
        sys.exit('找不到交易日選單 <select id="day"><option>YYYY-MM-DD（X）</option>')
    day, wk = m.group(1), m.group(2)
    if MARK not in s:
        if '</body>' not in s:
            sys.exit('找不到 </body>')
        s = s.replace('</body>', JS + '</body>', 1)
    os.makedirs(out, exist_ok=True)
    for name in ('index.html', f'{day}.html'):
        with open(os.path.join(out, name), 'w', encoding='utf-8') as f:
            f.write(s)
    p = os.path.join(out, 'days.json')
    days = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
    days = [x for x in days if x.get('d') != day] + [{'d': day, 'w': wk}]
    days.sort(key=lambda x: x['d'], reverse=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in days) + '\n]\n')
    print('ok', day, '共', len(days), '天')


if __name__ == '__main__':
    main()
