"""更新匯市與債市頁的資料（data/macro.json）。

用法：python3 -I tools/macro.py data/macro.json input.json

input.json 欄位（抓不到的就不要給，會保留舊值與舊時間）：
{
  "asof": "2026-12-18 08:30（台北）",          # 這次整理時間（必填）
  "fred_csv": "/tmp/mu/fred.csv",              # FRED 殖利率 CSV（DGS1MO,DGS3MO,DGS6MO,DGS1,DGS2,DGS5,DGS10,DGS30）
  "fx_csv": {"twd": "/tmp/mu/twd.csv", "jpy": "/tmp/mu/jpy.csv"},  # 兩欄 timestamp,close（Alpha Vantage FX_DAILY）
  "fx_src": "Alpha Vantage FX_DAILY（國際報價收盤）",
  "quotes": {                                  # 最新報價，每項 v、date、src，可加 chg（漲跌，數字）與 note
    "us10": {...}, "us2": {...}, "dxy": {...}, "usdtwd": {...}, "usdjpy": {...}, "jp10": {...}, "tw10": {...}
  },
  "policy": {"fed": {"lo":4.0,"hi":4.25,"date":"...","src":"..."}, "boj": {"v":1.25,...}, "cbc": {"v":2.125,...}},
  "notes": {"title": "...", "items": [["標籤","內容"], ...], "foot": "..."}
}
抓不到的資料保留舊值與舊時間，絕不編造或推估。
"""
import csv, json, sys

TENORS = ["1M", "3M", "6M", "1Y", "2Y", "5Y", "10Y", "30Y"]
COLS = ["DGS1MO", "DGS3MO", "DGS6MO", "DGS1", "DGS2", "DGS5", "DGS10", "DGS30"]
KEEP = 70  # 保留約三個月的交易日
QKEYS = ["us10", "us2", "dxy", "usdtwd", "usdjpy", "jp10", "tw10"]


def err(msg):
    sys.exit("錯誤：" + msg)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def merge_series(old_dates, old_vals, new):
    """new: {date: [values]}；回傳排序後合併的 dates, vals（新的覆蓋舊的）。"""
    m = dict(zip(old_dates, old_vals))
    m.update(new)
    ds = sorted(m)[-KEEP:]
    return ds, [m[d] for d in ds]


def main():
    path, inp = sys.argv[1], sys.argv[2]
    try:
        d = json.load(open(path, encoding="utf-8"))
    except FileNotFoundError:
        d = {}
    x = json.load(open(inp, encoding="utf-8"))
    if not x.get("asof"):
        err("input.json 缺 asof")
    d["asof"] = x["asof"]

    if x.get("fred_csv"):
        new = {}
        with open(x["fred_csv"], encoding="utf-8") as f:
            for r in csv.DictReader(f):
                vals = [num(r.get(c)) for c in COLS]
                if all(v is None for v in vals):
                    continue  # 假日
                if any(v is None for v in vals):
                    continue
                if not all(0 <= v < 20 for v in vals):
                    err(f"殖利率數值不合理：{r}")
                new[r["observation_date"]] = vals
        if not new:
            err("FRED CSV 沒有任何完整資料列")
        y = d.get("yields", {})
        ds, vs = merge_series(y.get("dates", []), y.get("v", []), new)
        d["yields"] = {"src": "FRED（聯準會 H.15，美國財政部公債殖利率）", "url": "https://fred.stlouisfed.org/",
                       "tenors": TENORS, "dates": ds, "v": vs}

    if x.get("fx_csv"):
        fx = d.get("fx", {})
        for k, p in x["fx_csv"].items():
            new = {}
            with open(p, encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    v = num(r.get("close"))
                    if v is not None:
                        new[r["timestamp"]] = v
            if not new:
                err(f"{k} 匯率 CSV 沒有資料")
            old = fx.get(k, {})
            ds, vs = merge_series(old.get("dates", []), old.get("v", []), new)
            fx[k] = {"dates": ds, "v": vs}
        fx["src"] = x.get("fx_src", fx.get("src", ""))
        d["fx"] = fx

    q = d.get("quotes", {})
    for k, v in (x.get("quotes") or {}).items():
        if k not in QKEYS:
            err(f"未知的報價欄位 {k}")
        if num(v.get("v")) is None or not v.get("date") or not v.get("src"):
            err(f"報價 {k} 需要 v、date、src")
        q[k] = v
    d["quotes"] = q

    if x.get("policy"):
        p = d.get("policy", {})
        p.update(x["policy"])
        d["policy"] = p
    if x.get("notes"):
        d["notes"] = x["notes"]

    # 計算利差（單位：百分點），每項註明用了哪兩個數字與日期
    sp = []
    y = d.get("yields")
    if y and y.get("dates"):
        last = y["v"][-1]
        i10, i2, i3m = TENORS.index("10Y"), TENORS.index("2Y"), TENORS.index("3M")
        sp.append({"k": "10Y−2Y", "v": round(last[i10] - last[i2], 2), "date": y["dates"][-1], "src": "FRED"})
        sp.append({"k": "10Y−3M", "v": round(last[i10] - last[i3m], 2), "date": y["dates"][-1], "src": "FRED"})
    if "us10" in q and "jp10" in q:
        sp.append({"k": "美日 10Y", "v": round(q["us10"]["v"] - q["jp10"]["v"], 2),
                   "date": f'{q["us10"]["date"]}／{q["jp10"]["date"]}', "src": "Trading Economics"})
    if "us10" in q and "tw10" in q:
        sp.append({"k": "美台 10Y", "v": round(q["us10"]["v"] - q["tw10"]["v"], 2),
                   "date": f'{q["us10"]["date"]}／{q["tw10"]["date"]}', "src": "Trading Economics"})
    p = d.get("policy", {})
    if "fed" in p:
        mid = (p["fed"]["lo"] + p["fed"]["hi"]) / 2
        if "boj" in p:
            sp.append({"k": "美日政策利率", "v": round(mid - p["boj"]["v"], 3), "date": "", "src": "Fed 區間中值 − 日銀"})
        if "cbc" in p:
            sp.append({"k": "美台政策利率", "v": round(mid - p["cbc"]["v"], 3), "date": "", "src": "Fed 區間中值 − 台灣央行重貼現率"})
    d["spreads"] = sp

    for k in ("yields", "quotes"):
        if k not in d:
            err(f"data.json 缺 {k}")
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("ok", path, "殖利率至", d["yields"]["dates"][-1], "報價", ",".join(sorted(q)))


main()
