#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""组合深跌起点回测 + 止盈策略对比 + 情景推演金额"""
import json, statistics as st

B = json.load(open("data/dca/btc_monthly.json"))
G = json.load(open("data/dca/gold_monthly.json"))
bm = [d["m"] for d in B]; bp = [d["close"] for d in B]
gm = [d["m"] for d in G]; gp = [d["close"] for d in G]
bi = {m: i for i, m in enumerate(bm)}; gi = {m: i for i, m in enumerate(gm)}
GOLD_START = gm[0]  # 2010-05

# 用黄金起点对齐（BTC 缺失的月份用黄金单独跑不现实）→ 从 2017-08 起
common = [m for m in bm if m in gi]
print(f"共同月份 {len(common)}: {common[0]} ~ {common[-1]}")

def combo_run(start_i, N, amt=1000.0):
    """每月各 amt 投 BTC 和黄金，返回 (收益率, 投入, 终值, 逐月峰值浮盈)"""
    shares_b = shares_g = 0.0; inv = 0.0; peak = 0.0; series = []
    for k in range(N):
        m = common[start_i + k]
        shares_b += amt / bp[bi[m]]
        shares_g += amt / gp[gi[m]]
        inv += 2 * amt
        val = shares_b * bp[bi[m]] + shares_g * gp[gi[m]]
        gain = (val / inv - 1) * 100
        peak = max(peak, gain)
        series.append(gain)
    me = common[start_i + N]
    final = shares_b * bp[bi[me]] + shares_g * gp[gi[me]]
    return (final / inv - 1) * 100, inv, final, peak, series

# --- 1. 组合在 BTC 深跌起点的表现 ---
print("\n" + "=" * 78)
print("【1】组合(各1000/月) 在 BTC 距ATH回撤>50% 起点的表现")
print("=" * 78)
deep = []
for i, m in enumerate(common):
    rm = max(bp[bi[x]] for x in common[:i + 1])
    if (bp[bi[m]] / rm - 1) <= -0.50:
        if not deep or i - deep[-1] > 3: deep.append(i)
print("深跌起点:", [common[i] for i in deep])
for y in (1, 3, 5):
    rs = []
    for i in deep:
        if i + y * 12 < len(common):
            r = combo_run(i, y * 12)
            rs.append(r)
    if rs:
        rets = sorted(x[0] for x in rs)
        print(f"  {y}年: n={len(rs)} 中位{st.median(rets):6.1f}% 均值{st.mean(rets):6.1f}% "
              f"区间[{rets[0]:.1f},{rets[-1]:.1f}] 胜率{sum(1 for x in rets if x>0)/len(rets)*100:.0f}% "
              f"峰值浮盈中位{st.median([x[3] for x in rs]):.0f}%")

# --- 2. 止盈策略对比：固定期限 vs 移动止盈(从峰值回撤20%离场) ---
print("\n" + "=" * 78)
print("【2】止盈策略：纯持有 vs 移动止盈(峰值回撤20%触发) — BTC 深跌起点")
print("=" * 78)
def btc_deep():
    ds = []
    for i, m in enumerate(bm):
        rm = max(bp[:i + 1])
        if (bp[i] / rm - 1) <= -0.50:
            if not ds or i - ds[-1] > 3: ds.append(i)
    return ds
res_hold = {}; res_trail = {}
for y in (1, 3, 5):
    h, t = [], []
    for i in btc_deep():
        N = y * 12
        if i + N >= len(bp): continue
        # 纯持有
        sh = inv = 0.0; pk = 0.0
        for k in range(N):
            p = bp[i + k]; sh += 1000 / p; inv += 1000
            pk = max(pk, (sh * p / inv - 1) * 100)
        h.append((sh * bp[i + N] / inv - 1) * 100)
        # 移动止盈：浮盈曾>30% 后，从峰值回撤20个百分点即离场
        sh = inv = 0.0; pk = 0.0; exited = None
        for k in range(N):
            p = bp[i + k]; sh += 1000 / p; inv += 1000
            g = (sh * p / inv - 1) * 100
            if g > pk: pk = g
            if pk > 30 and (pk - g) >= 20 and exited is None:
                exited = g
        t.append(exited if exited is not None else (sh * bp[i + N] / inv - 1) * 100)
    if h:
        res_hold[y] = st.median(h); res_trail[y] = st.median(t)
        print(f"  {y}年: 纯持有中位 {st.median(h):7.1f}%   移动止盈中位 {st.median(t):7.1f}%   "
              f"差 {(st.median(t)-st.median(h)):+.1f}pct")

# --- 3. 情景推演金额表 ---
print("\n" + "=" * 78)
print("【3】情景推演：2027-01 起投，各1000/月（合计2000/月）")
print("=" * 78)
SCEN = {
    "乐观(25%)": {"btc_1y": 0.35, "btc_3y": 2.20, "btc_5y": 3.60,
                 "gold_1y": 0.06, "gold_3y": 0.45, "gold_5y": 0.85},
    "基准(45%)": {"btc_1y": 0.10, "btc_3y": 1.10, "btc_5y": 1.90,
                 "gold_1y": 0.02, "gold_3y": 0.25, "gold_5y": 0.55},
    "悲观(25%)": {"btc_1y": -0.28, "btc_3y": 0.20, "btc_5y": 0.75,
                 "gold_1y": -0.05, "gold_3y": 0.12, "gold_5y": 0.30},
    "极端(5%)":  {"btc_1y": -0.45, "btc_3y": -0.35, "btc_5y": 0.10,
                 "gold_1y": -0.10, "gold_3y": 0.05, "gold_5y": 0.15},
}
print(f"{'情景':<12}{'期限':<6}{'投入':>9}{'BTC终值':>11}{'黄金终值':>11}{'合计':>11}{'盈亏':>11}{'收益率':>9}")
for name, s in SCEN.items():
    for y in (1, 3, 5):
        per = 1000 * 12 * y
        btc_f = per * (1 + s[f"btc_{y}y"])
        gold_f = per * (1 + s[f"gold_{y}y"])
        tot = btc_f + gold_f; cost = per * 2
        print(f"{name:<12}{str(y)+'年':<6}{cost:>9,.0f}{btc_f:>11,.0f}{gold_f:>11,.0f}{tot:>11,.0f}{tot-cost:>+11,.0f}{(tot/cost-1)*100:>8.1f}%")
    print()
