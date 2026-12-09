#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""黄金替代方案：完整对比（带本地缓存，避免限流）"""
import json, os, time, urllib.request, ssl, statistics as st

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
H = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120'}
CACHE = "data/dca"

SRC = {
    "GOLD":  ("101.GC00Y", "gold_monthly.json"),
    "SILVER":("101.SI00Y", None),
    "SPX":   ("100.SPX",   None),
    "NDX":   ("100.NDX",   None),
    "DIV":   ("1.000922",  None),   # 中证红利 价格指数
    "CSI300":("1.000300",  None),
}

def em(sec, lmt=240):
    u = (f"https://push2his.eastmoney.com/api/qt/stock/kline/get?secid={sec}"
         f"&fields1=f1,f2,f3&fields2=f51,f52,f53,f54,f55&klt=103&fqt=0&end=20500101&lmt={lmt}")
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=25, context=ctx) as r:
                j = json.loads(r.read().decode())
            return [{"m": x.split(",")[0][:7], "close": float(x.split(",")[2])} for x in j["data"]["klines"]]
        except Exception:
            time.sleep(2.2)
    return []

def load(name, sec, cache_file):
    path = os.path.join(CACHE, cache_file or f"alt_{name.lower()}.json")
    if cache_file and os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    if os.path.exists(path):
        d = json.load(open(path, encoding="utf-8"))
        if len(d) > 60: return d
    d = em(sec)
    if d:
        json.dump(d, open(path, "w"), ensure_ascii=False)
    return d

def dca(px, i, yrs, amt=1000.0):
    N = yrs * 12
    if i + N >= len(px): return None
    sh = inv = 0.0; worst = 0.0
    for k in range(N):
        p = px[i + k]; sh += amt / p; inv += amt
        worst = min(worst, (sh * p / inv - 1) * 100)
    return {"ret": (sh * px[i + N] / inv - 1) * 100, "worst": worst, "final": sh * px[i + N]}

def corr(a, b):
    n = min(len(a), len(b)); a, b = a[-n:], b[-n:]
    ma, mb = st.mean(a), st.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = sum((x - ma) ** 2 for x in a) ** .5
    db = sum((y - mb) ** 2 for y in b) ** .5
    return num / (da * db)

if __name__ == "__main__":
    D = {"BTC": json.load(open("data/dca/btc_monthly.json", encoding="utf-8"))}
    for k, (sec, cf) in SRC.items():
        d = load(k, sec, cf)
        if d: D[k] = d
        else: print("MISS", k)
        time.sleep(0.8)

    BASE = "2017-08"
    S = {}
    print(f"{'资产':<8}{'月数':>5}{'区间':>19}{'现价':>10}{'距ATH':>9}{'1年波动':>9}")
    print("-" * 62)
    for k, arr in D.items():
        arr = [x for x in arr if x["m"] >= BASE]
        if len(arr) < 36: continue
        S[k] = arr
        px = [x["close"] for x in arr]
        vol = st.pstdev([px[i]/px[i-1]-1 for i in range(1, len(px))]) * (12 ** .5) * 100
        print(f"{k:<8}{len(arr):>5}{arr[0]['m']+'~'+arr[-1]['m']:>19}{px[-1]:>10,.0f}"
              f"{(px[-1]/max(px)-1)*100:>8.1f}%{vol:>8.0f}%")

    print(f"\n{'='*74}\n定投对比 · 每月 1,000 元 · 任意起点滚动（2017-08 起）\n{'='*74}")
    print(f"{'资产':<8}{'期限':>6}{'中位收益':>10}{'最好':>9}{'最差':>9}{'浮亏中位':>10}{'胜率':>7}")
    for k, arr in S.items():
        px = [x["close"] for x in arr]
        for y in (3, 5):
            rs = [r for r in (dca(px, i, y) for i in range(0, len(px) - y * 12)) if r]
            if not rs: continue
            rets = sorted(r["ret"] for r in rs)
            print(f"{k:<8}{y:>5}年{st.median(rets):>9.1f}%{rets[-1]:>8.0f}%{rets[0]:>8.0f}%"
                  f"{st.median([r['worst'] for r in rs]):>9.1f}%"
                  f"{sum(1 for x in rets if x>0)/len(rets)*100:>6.0f}%")
        print()

    print(f"{'='*74}\n与 BTC 月度收益相关性（0=完全无关，1=同步）\n{'='*74}")
    br = [S["BTC"][i]["close"]/S["BTC"][i-1]["close"]-1 for i in range(1, len(S["BTC"]))]
    for k in S:
        if k == "BTC": continue
        r = [S[k][i]["close"]/S[k][i-1]["close"]-1 for i in range(1, len(S[k]))]
        print(f"  {k:<8} {corr(br, r):>7.3f}")

    # 替换测试：BTC + 候选资产 50:50 组合，3年
    print(f"\n{'='*74}\n组合替换测试：BTC 1,000 + 候选 1,000 / 月，3 年\n{'='*74}")
    common = [m for m in [x["m"] for x in S["BTC"]] if all(m in {y["m"] for y in S[k]} for k in S)]
    bidx = {y["m"]: y["close"] for y in S["BTC"]}
    for k in S:
        if k == "BTC": continue
        kidx = {y["m"]: y["close"] for y in S[k]}
        res = []
        for i in range(len(common) - 36):
            sb = sc = inv = 0.0; worst = 0.0
            for j in range(36):
                m = common[i+j]
                sb += 1000/bidx[m]; sc += 1000/kidx[m]; inv += 2000
                v = sb*bidx[m] + sc*kidx[m]
                worst = min(worst, (v/inv-1)*100)
            me = common[i+36]
            fin = sb*bidx[me] + sc*kidx[me]
            res.append((fin/inv-1)*100)
        if res:
            rs = sorted(res)
            print(f"  BTC+{k:<7} 中位 {st.median(rs):>7.1f}%  最差 {rs[0]:>6.0f}%  最好 {rs[-1]:>6.0f}%  n={len(rs)}")
