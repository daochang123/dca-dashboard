#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""深度分析：收益演化曲线、黄金条件回测、组合测算、情景推演"""
import json, statistics as st

def load(p): return json.load(open(p))

B = load("data/dca/btc_monthly.json")
G = load("data/dca/gold_monthly.json")
bm = [d["m"] for d in B]; bp = [d["close"] for d in B]
gm = [d["m"] for d in G]; gp = [d["close"] for d in G]

def dca_series(prices, i, maxm=72, amt=1000.0):
    """从 i 起定投，返回持有 k 个月的 (累计收益率, 峰值浮盈) 序列"""
    out = {}
    shares = 0.0; invested = 0.0; peak = 0.0
    for k in range(1, maxm + 1):
        idx = i + k - 1
        if idx >= len(prices): break
        p = prices[idx]
        shares += amt / p; invested += amt
        val = shares * p
        gain = (val / invested - 1) * 100
        peak = max(peak, gain)
        out[k] = (gain, peak)
    return out

def deep_starts(prices, thr=-0.50):
    idxs = []
    for i in range(len(prices)):
        rm = max(prices[:i + 1])
        if (prices[i] / rm - 1) <= thr:
            idxs.append(i)
    # 去重：连续区间只取第一个
    ded = []
    for i in idxs:
        if not ded or i - ded[-1] > 3:
            ded.append(i)
    return ded

print("=" * 78)
print("【一】BTC 深跌起点(距ATH回撤>50%)后，定投收益的时间演化（月均价）")
print("=" * 78)
ds = deep_starts(bp, -0.50)
print(f"识别到深跌起点 {len(ds)} 个（去重后）：{[bm[i] for i in ds]}")
rows = {}
for k in (6, 9, 12, 15, 18, 21, 24, 30, 36, 42, 48, 60):
    vals = []
    for i in ds:
        s = dca_series(bp, i, k)
        if k in s: vals.append(s[k][0])
    if vals:
        rows[k] = (round(st.mean(vals), 1), round(st.median(vals), 1), len(vals))
print(f"{'持有月数':<8}{'平均收益%':>12}{'中位收益%':>12}{'样本':>6}")
for k, (a, m, n) in rows.items():
    print(f"{k:<8}{a:>12.1f}{m:>12.1f}{n:>6}")

print("\n" + "=" * 78)
print("【二】BTC 深跌起点：定投期间「曾经达到的最高浮盈」")
print("=" * 78)
for k in (12, 24, 36, 60):
    peaks = []
    for i in ds:
        s = dca_series(bp, i, k)
        if k in s: peaks.append(s[k][1])
    if peaks:
        print(f"  持有{k:>2}月内最高浮盈：中位 {st.median(peaks):6.1f}%  最高 {max(peaks):6.1f}%  (n={len(peaks)})")

print("\n" + "=" * 78)
print("【三】黄金：回撤>30% 起点的定投表现（黄金很少跌超50%）")
print("=" * 78)
gs = deep_starts(gp, -0.30)
print(f"识别到回撤>30% 起点 {len(gs)} 个：{[gm[i] for i in gs]}")
for y in (1, 3, 5):
    rs = []
    for i in gs:
        s = dca_series(gp, i, y * 12)
        if y * 12 in s: rs.append((s[y*12][0], s[y*12][1]))
    if rs:
        print(f"  {y}年: n={len(rs)} 收益中位 {st.median([x[0] for x in rs]):6.1f}%  "
              f"区间[{min(x[0] for x in rs):.1f},{max(x[0] for x in rs):.1f}]  "
              f"胜率{sum(1 for x in rs if x[0]>0)/len(rs)*100:.0f}%")

print("\n" + "=" * 78)
print("【四】黄金：无条件定投收益的时间演化（月均价）")
print("=" * 78)
allstarts = list(range(0, len(gp) - 60))
for k in (12, 24, 36, 48, 60):
    vals = []
    for i in allstarts:
        s = dca_series(gp, i, k)
        if k in s: vals.append(s[k][0])
    print(f"  持有{k:>2}月：中位 {st.median(vals):6.1f}%  均值 {st.mean(vals):6.1f}%  n={len(vals)}")

print("\n" + "=" * 78)
print("【五】组合测算：每月各1000元（合计2000/月）BTC+黄金等权")
print("=" * 78)
# 对齐月份
common = [m for m in bm if m in set(gm)]
bi = {m: i for i, m in enumerate(bm)}
gi = {m: i for i, m in enumerate(gm)}
def combo(start_m, years):
    amt_m = 2_000
    N = years * 12
    i0 = common.index(start_m)
    if i0 + N >= len(common): return None
    bs = 0.0; gs_ = 0.0; inv = 0.0
    for k in range(N):
        m = common[i0 + k]
        bs += 1000 / bp[bi[m]]; gs_ += 1000 / gp[gi[m]]; inv += amt_m
    me = common[i0 + N]
    final = bs * bp[bi[me]] + gs_ * gp[gi[me]]
    return (final / inv - 1) * 100, final, inv
for y in (1, 3, 5):
    rs = []
    for i in range(0, len(common) - y * 12):
        r = combo(common[i], y)
        if r: rs.append(r)
    if rs:
        print(f"  {y}年: n={len(rs)} 累计收益 中位{st.median([x[0] for x in rs]):6.1f}% "
              f"均值{st.mean([x[0] for x in rs]):6.1f}% "
              f"区间[{min(x[0] for x in rs):.1f},{max(x[0] for x in rs):.1f}] "
              f"胜率{sum(1 for x in rs if x[0]>0)/len(rs)*100:.0f}%")

print("\n" + "=" * 78)
print("【六】当前快照")
print("=" * 78)
for nm, ps, ms in (("BTC", bp, bm), ("GOLD", gp, gm)):
    cur = ps[-1]; ath = max(ps)
    print(f"  {nm}: 现价 {cur:,.1f}  ATH {ath:,.1f}  回撤 {(cur/ath-1)*100:.2f}%  "
          f"12M均线 {sum(ps[-12:])/12:,.1f} ({((cur/(sum(ps[-12:])/12))-1)*100:+.1f}%)")
