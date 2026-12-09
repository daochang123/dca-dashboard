#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
事件看板每日摘要
用法：
  python3 scripts/event_digest.py            # 今日 Top5 + 本周日程
  python3 scripts/event_digest.py --push     # 生成并推送到 Server酱
  python3 scripts/event_digest.py --days 3   # 未来 3 天日程
"""
import json, os, sys, argparse, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVT = json.load(open(ROOT / "data/dca/events.json", encoding="utf-8"))

SENDKEY = os.environ.get("SCT_SENDKEY", "")
if not SENDKEY:
    _env = ROOT / ".env"
    if _env.exists():
        for _line in _env.read_text(encoding="utf-8").splitlines():
            if _line.strip().startswith("SCT_SENDKEY="):
                SENDKEY = _line.split("=", 1)[1].strip()

def pdate(s):
    y, m, d = map(int, s.split("-"))
    return dt.date(y, m, d)

def score(e, today):
    d0 = pdate(e["d"])
    dd = (today - d0).days
    if dd < 0:
        return e["s"]
    return round(e["s"] * (0.5 ** (dd / e.get("hl", 14))))

def status(e, today):
    if today < pdate(e["d"]):
        return "pending"
    if today >= pdate(e["decay"]):
        return "expired"
    return "active"

DIR = {1: "▲ 利多", -1: "▼ 利空", 0: "◆ 中性", 2: "▲▲ 强利多", -2: "▼▼ 强利空"}

def build(today=None, horizon=7):
    today = today or dt.date.today()
    live = [e for e in EVT["events"] if status(e, today) != "expired"]
    ranked = sorted(live, key=lambda e: score(e, today), reverse=True)

    n = min(5, len(ranked))
    while n < len(ranked) and n < 8 and score(ranked[n], today) > 65:
        n += 1

    lines = [f"# 定投事件看板 · {today:%Y-%m-%d}", ""]
    lines.append(f"在册 {len(live)} 条 · 展示 {n} 条" + ("（高影响扩展）" if n > 5 else ""))
    lines.append("")
    lines.append(f"## 今日 Top {n}")
    lines.append("")
    for i, e in enumerate(ranked[:n], 1):
        st = status(e, today)
        tag = "待发生" if st == "pending" else "影响中"
        left = (pdate(e["decay"]) - today).days
        lines.append(f"**{i}. {e['t']}**  ")
        lines.append(f"`{DIR.get(e['dir'],'◆')} · {e['cat']} · 影响 {score(e,today)} · {tag}`  ")
        lines.append(f"> {e['core']}  ")
        lines.append(f"{e['chain']}  ")
        lines.append(f"*跟踪：{e['watch']}*")
        if e.get("src"):
            _u = f" [原文]({e['url']})" if e.get("url") else ""
            lines.append(f"*来源：{e['src']}*{_u}")
        if st == "active":
            lines.append(f"*影响至 {e['decay']}（剩 {left} 天）*")
        lines.append("")

    # 未来日程
    end = today + dt.timedelta(days=horizon)
    upcoming = [e for e in EVT["events"] + EVT["long"]
                if today <= pdate(e["d"]) <= end]
    if upcoming:
        lines.append(f"## 未来 {horizon} 天日程")
        lines.append("")
        for e in sorted(upcoming, key=lambda x: x["d"]):
            lines.append(f"- `{e['d']}` {DIR.get(e['dir'],'◆')} {e['t']}")
        lines.append("")

    # 今日消退
    gone = [e for e in EVT["events"] if pdate(e["decay"]) == today]
    if gone:
        lines.append("## 今日下架")
        lines.append("")
        for e in gone:
            lines.append(f"- {e['t']}（影响期结束）")
        lines.append("")

    lines.append("---")
    lines.append("*事实与判断的边界：事件日期、数据均有来源可查；影响方向、强度分、半衰期为分析判断，非事实。*")
    lines.append("*影响分 = 基础强度 × 2^(−已过天数/半衰期)，每日自动重排；到期自动下架。*")
    return "\n".join(lines)

def push(title, body):
    import urllib.request, urllib.parse
    data = urllib.parse.urlencode({"title": title[:32], "desp": body}).encode()
    url = f"https://sctapi.ftqq.com/{SENDKEY}.send"
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=15) as r:
                j = json.loads(r.read().decode())
                if j.get("code") == 0:
                    return True, "推送成功"
                return False, str(j)
        except Exception as ex:
            last = str(ex)[:80]
    return False, last

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--push", action="store_true")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--date", help="指定日期 YYYY-MM-DD")
    a = ap.parse_args()

    tday = pdate(a.date) if a.date else dt.date.today()
    body = build(tday, a.days)
    print(body)
    if a.push:
        ok, msg = push(f"事件看板 {tday:%m-%d}", body)
        print("\n[推送]", msg)
