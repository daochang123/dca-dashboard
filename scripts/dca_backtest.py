#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
月度定投回测引擎（BTC / 黄金现货）
数据：Binance BTCUSDT 月线 + COMEX 黄金月线（真实数据，非合成）
输出：滚动起点 DCA 收益分布、条件回测、智能定投对比、当前状态定位
"""
import json, statistics as st
from dataclasses import dataclass, asdict

MONTHLY_AMT = 1000.0

def load(path):
    return json.load(open(path))

def irr(cashflows, lo=-0.95, hi=1.0, tol=1e-9):
    """月度 IRR，二分法"""
    def npv(r):
        return sum(cf / ((1 + r) ** i) for i, cf in enumerate(cashflows))
    if npv(lo) * npv(hi) > 0:
        return None
    for _ in range(300):
        mid = (lo + hi) / 2
        v = npv(mid)
        if abs(v) < tol * 1000:
            return mid
        if npv(lo) * v < 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2

@dataclass
class Result:
    start: str
    end: str
    years: int
    invested: float
    final: float
    ret_pct: float
    irr_ann: float
    max_dd_pct: float
    shares: float

def dca_window(prices, start_i, years, amt=MONTHLY_AMT):
    """从 start_i 起定投 years 年：投入 t=0..N-1，估值 t=N"""
    N = years * 12
    if start_i + N >= len(prices):
        return None
    shares = 0.0
    invested = 0.0
    peak_val = -1e18
    max_dd = 0.0
    for k in range(N):
        p = prices[start_i + k]
        shares += amt / p
        invested += amt
        # 逐月盯市浮亏（相对已投入成本）
        val = shares * p
        dd = (val - invested) / invested * 100
        max_dd = min(max_dd, dd)
    end_p = prices[start_i + N]
    final = shares * end_p
    ret = (final / invested - 1) * 100
    cfs = [-amt] * N + [final]
    r = irr(cfs)
    irr_ann = ((1 + r) ** 12 - 1) * 100 if r is not None else None
    return Result(prices_months[start_i], prices_months[start_i + N], years,
                  invested, final, ret, irr_ann, max_dd, shares)

def smart_dca_window(prices, start_i, years, base=MONTHLY_AMT):
    """估值加权定投：按距历史高点回撤深度调整投入额（年均仍为 base）"""
    N = years * 12
    if start_i + N >= len(prices):
        return None
    shares = 0.0
    invested = 0.0
    max_dd = 0.0
    run_max = max(prices[:start_i + 1])
    for k in range(N):
        idx = start_i + k
        p = prices[idx]
        run_max = max(run_max, p)
        dd = (p / run_max - 1) * 100   # 距历史高点回撤
        if dd > -20:
            mult = 0.5
        elif dd > -40:
            mult = 1.0
        elif dd > -60:
            mult = 1.5
        else:
            mult = 2.0
        amt = base * mult
        shares += amt / p
        invested += amt
        val = shares * p
        max_dd = min(max_dd, (val - invested) / invested * 100)
    end_p = prices[start_i + N]
    final = shares * end_p
    ret = (final / invested - 1) * 100
    cfs = []
    # 用逐月现金流算 IRR
    shares2 = 0.0
    run_max2 = max(prices[:start_i + 1])
    for k in range(N):
        idx = start_i + k
        p = prices[idx]
        run_max2 = max(run_max2, p)
        dd = (p / run_max2 - 1) * 100
        mult = 0.5 if dd > -20 else (1.0 if dd > -40 else (1.5 if dd > -60 else 2.0))
        cfs.append(-base * mult)
    cfs.append(final)
    r = irr(cfs)
    irr_ann = ((1 + r) ** 12 - 1) * 100 if r is not None else None
    return Result(prices_months[start_i], prices_months[start_i + N], years,
                  invested, final, ret, irr_ann, max_dd, shares)

def summarize(rs, label):
    if not rs:
        return None
    rets = sorted(r.ret_pct for r in rs)
    irrs = sorted(r.irr_ann for r in rs if r.irr_ann is not None)
    n = len(rets)
    s = {
        "label": label,
        "n": n,
        "ret_median": round(st.median(rets), 2),
        "ret_mean": round(st.mean(rets), 2),
        "ret_min": round(rets[0], 2),
        "ret_max": round(rets[-1], 2),
        "ret_p10": round(rets[max(0, int(n * 0.1) - 1)], 2),
        "ret_p90": round(rets[min(n - 1, int(n * 0.9))], 2),
        "win_rate": round(sum(1 for x in rets if x > 0) / n * 100, 1),
        "irr_median": round(st.median(irrs), 2) if irrs else None,
        "maxdd_median": round(st.median([r.max_dd_pct for r in rs]), 1),
        "maxdd_worst": round(min(r.max_dd_pct for r in rs), 1),
    }
    return s

def analyze(name, path, min_hist=48):
    global prices_months
    data = load(path)
    prices_months = [d["m"] for d in data]
    prices = [d["close"] for d in data]
    n = len(prices)
    out = {"asset": name, "months": n, "range": [prices_months[0], prices_months[-1]],
           "last": prices[-1], "periods": {}, "cond": {}, "smart": {}}

    # 无条件滚动回测
    for y in (1, 3, 5):
        rs = []
        for i in range(0, n - y * 12):
            r = dca_window(prices, i, y)
            if r:
                rs.append(r)
        out["periods"][f"{y}y"] = summarize(rs, f"{name} {y}Y 固定定投")

    # 条件回测：起点时「距历史高点回撤 > 50%」
    for y in (1, 3, 5):
        rs = []
        for i in range(0, n - y * 12):
            run_max = max(prices[:i + 1])
            dd = (prices[i] / run_max - 1) * 100
            if dd <= -50:
                r = dca_window(prices, i, y)
                if r:
                    rs.append(r)
        out["cond"][f"{y}y"] = summarize(rs, f"{name} {y}Y 深跌起点(<-50%)")

    # 智能定投
    for y in (1, 3, 5):
        rs = []
        for i in range(0, n - y * 12):
            r = smart_dca_window(prices, i, y)
            if r:
                rs.append(r)
        out["smart"][f"{y}y"] = summarize(rs, f"{name} {y}Y 估值加权")

    # 当前状态
    cur = prices[-1]
    ath = max(prices)
    out["current"] = {
        "price": cur, "ath": ath,
        "dd_from_ath_pct": round((cur / ath - 1) * 100, 2),
        "ma12": round(sum(prices[-12:]) / 12, 1),
        "vs_ma12_pct": round((cur / (sum(prices[-12:]) / 12) - 1) * 100, 2),
        "ma60": round(sum(prices[-60:]) / 60, 1) if n >= 60 else None,
        "vs_ma60_pct": round((cur / (sum(prices[-60:]) / 60) - 1) * 100, 2) if n >= 60 else None,
    }
    return out

if __name__ == "__main__":
    res = {}
    for nm, p in (("BTC", "data/dca/btc_monthly.json"), ("GOLD", "data/dca/gold_monthly.json")):
        res[nm] = analyze(nm, p)
    json.dump(res, open("data/dca/backtest_result.json", "w"), ensure_ascii=False, indent=1)

    for nm in ("BTC", "GOLD"):
        r = res[nm]
        print(f"\n{'='*70}\n{nm}  区间 {r['range'][0]} ~ {r['range'][1]}  ({r['months']}月)  最新 {r['last']}")
        c = r["current"]
        print(f"  当前距历史高点 {c['dd_from_ath_pct']}%  |  12月均线偏离 {c['vs_ma12_pct']}%  |  60月均线偏离 {c['vs_ma60_pct']}%")
        for tag, key in (("无条件", "periods"), ("深跌起点", "cond"), ("估值加权", "smart")):
            print(f"  -- {tag} --")
            for y in ("1y", "3y", "5y"):
                s = r[key][y]
                if not s:
                    print(f"    {y}: 样本不足")
                    continue
                print(f"    {y}: n={s['n']:3d} 累计收益 中位{s['ret_median']:7.2f}% "
                      f"均值{s['ret_mean']:7.2f}% 区间[{s['ret_min']:7.1f},{s['ret_max']:7.1f}] "
                      f"胜率{s['win_rate']:5.1f}% IRR中位{s['irr_median']}% "
                      f"最深浮亏{s['maxdd_worst']:.1f}%")
