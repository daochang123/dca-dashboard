#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成交互式定投测算表（单文件 HTML，内嵌真实数据）"""
import json

B = json.load(open("data/dca/btc_monthly.json"))
G = json.load(open("data/dca/gold_monthly.json"))
btc = [[d["m"], round(d["close"], 2)] for d in B]
gold = [[d["m"], round(d["close"], 2)] for d in G]

DATA_JS = "const BTC=" + json.dumps(btc, separators=(",", ":")) + ";\nconst GOLD=" + json.dumps(gold, separators=(",", ":")) + ";\n"
DATA_JS += "const SNAP={btc:47122.11,gold:3751.93,fng:5,fed:4.125,dxy:105.09,ust10y:5.06,buy:false};\n"
_evt = json.load(open("data/dca/events.json", encoding="utf-8"))
DATA_JS += "const EVENTS=" + json.dumps(_evt["events"], ensure_ascii=False, separators=(",", ":")) + ";\n"
DATA_JS += "const LONG=" + json.dumps(_evt["long"], ensure_ascii=False, separators=(",", ":")) + ";\n"
DATA_JS += 'const EVT_UPDATED="' + _evt.get("meta", {}).get("updated", "") + '";\n'
_sec = json.load(open("data/dca/sector_stats.json", encoding="utf-8"))
DATA_JS += "const SECTORS=" + json.dumps(_sec, ensure_ascii=False, separators=(",", ":")) + ";\n"

# 收益演化（深跌起点后，卖出时点口径）：[月, 平均%, 中位%]
EVO = [[6,14.6,15.0],[9,47.4,34.4],[12,102.7,63.8],[15,58.1,51.8],[18,80.2,68.3],
       [21,95.1,76.8],[24,143.1,109.8],[27,155.7,122.9],[30,226.6,173.8],[33,235.1,168.4],
       [36,198.4,181.3],[39,156.8,116.3],[42,119.6,61.7],[48,94.8,77.2],[54,89.9,80.7],[60,214.9,196.1]]
DATA_JS += "const EVO=" + json.dumps(EVO) + ";\n"

# 历史滚动分布（固定定投，无条件）
HIST = {
 "btc":{"1":[-53.2,24.58,65.3,372.1,48.27,-49.6],"3":[-36.5,96.53,90.9,671.4,49.16,-51.3],"5":[9.0,163.56,100.0,340.7,39.94,-51.3]},
 "btc_deep":{"1":[-16.1,47.50,96.2,372.1,97.81,-33.7],"3":[-2.8,164.94,96.2,567.5,74.71,-33.7],"5":[120.9,206.17,100.0,338.7,46.53,-33.7]},
 "gold":{"1":[-23.9,2.81,61.7,47.0,5.22,-21.9],"3":[-21.4,8.62,72.0,109.9,5.44,-24.0],"5":[-23.6,21.46,77.9,143.8,7.71,-24.0]},
 "gold_deep":{"1":[-7.7,0.30,53.0,12.5,None,-12.0],"3":[-3.0,7.00,93.0,34.0,None,-18.0],"5":[-1.5,21.90,93.0,49.3,None,-22.0]},
 "combo":{"1":[-27.1,19.7,73.0,183.2,None,-30.0],"3":[-7.9,66.6,95.0,343.6,None,-32.0],"5":[31.2,107.6,100.0,191.2,None,-32.0]},
 "combo_deep":{"1":[16.7,38.5,100.0,183.2,None,-22.0],"3":[21.5,122.6,100.0,290.2,None,-24.0],"5":[92.4,118.1,100.0,159.7,None,-28.0]},
}
DATA_JS += "const HIST=" + json.dumps(HIST) + ";\n"

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>BTC + 黄金 定投测算与周期决策台</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
:root{
  --bg:#080b12; --surface:#0e131e; --surface2:#141c2b; --border:#212b40;
  --text:#e9eef8; --dim:#8b96ad; --dim2:#5d6880;
  --btc:#f7931a; --gold:#e8b339; --up:#e5484d; --dn:#30a46c; --accent:#5b8def;
}
body{background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Helvetica Neue",Arial,sans-serif;
  -webkit-font-smoothing:antialiased;line-height:1.55;padding:0 0 60px}
.wrap{max-width:1240px;margin:0 auto;padding:0 20px}
header{padding:32px 0 24px;border-bottom:1px solid var(--border);margin-bottom:28px}
.h-top{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap}
h1{font-size:22px;font-weight:650;letter-spacing:-.3px}
h1 span{color:var(--dim);font-weight:400;font-size:13px;display:block;margin-top:6px;letter-spacing:0}
.tag{display:inline-flex;align-items:center;gap:6px;font-size:11px;padding:4px 10px;border-radius:20px;
  border:1px solid var(--border);color:var(--dim);background:var(--surface)}
.dot{width:6px;height:6px;border-radius:50%;background:var(--dn);box-shadow:0 0 8px var(--dn)}
.btn{background:var(--surface2);border:1px solid var(--border);color:var(--text);font-size:12px;
  padding:7px 14px;border-radius:8px;cursor:pointer;transition:.15s;font-family:inherit}
.btn:hover{background:#1c2638;border-color:#33415f}
.btn:active{transform:scale(.97)}

.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin-bottom:30px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:16px 18px;position:relative;overflow:hidden}
.card::after{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--c,transparent)}
.card .lbl{font-size:11px;color:var(--dim);letter-spacing:.4px;text-transform:uppercase;margin-bottom:8px;display:flex;justify-content:space-between}
.card .val{font-size:23px;font-weight:600;font-variant-numeric:tabular-nums;letter-spacing:-.5px}
.card .sub{font-size:11.5px;color:var(--dim);margin-top:6px}
.up{color:var(--up)}.dn{color:var(--dn)}

h2{font-size:14px;font-weight:600;margin:34px 0 14px;display:flex;align-items:center;gap:9px;letter-spacing:.2px}
h2::before{content:"";width:2px;height:14px;background:var(--accent);border-radius:2px}
h2 em{font-style:normal;color:var(--dim2);font-size:11.5px;font-weight:400}

.panel{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:20px}
.calc{display:grid;grid-template-columns:300px 1fr;gap:22px}
@media(max-width:820px){.calc{grid-template-columns:1fr}}
.field{margin-bottom:15px}
.field label{display:block;font-size:11.5px;color:var(--dim);margin-bottom:6px}
.field .row{display:flex;gap:8px;align-items:center}
input[type=number]{background:var(--bg);border:1px solid var(--border);color:var(--text);border-radius:8px;
  padding:8px 11px;font-size:13px;width:100%;font-family:inherit;font-variant-numeric:tabular-nums}
input[type=number]:focus{outline:none;border-color:var(--accent)}
input[type=range]{width:100%;accent-color:var(--accent);margin-top:4px}
.seg{display:flex;background:var(--bg);border:1px solid var(--border);border-radius:8px;padding:3px;gap:2px}
.seg button{flex:1;background:transparent;border:none;color:var(--dim);font-size:12px;padding:6px;border-radius:6px;
  cursor:pointer;font-family:inherit;transition:.15s}
.seg button.on{background:var(--surface2);color:var(--text);box-shadow:0 1px 3px rgba(0,0,0,.4)}

.result{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:600px){.result{grid-template-columns:1fr}}
.big{background:var(--surface2);border-radius:12px;padding:18px 20px}
.big .k{font-size:11px;color:var(--dim);margin-bottom:8px}
.big .v{font-size:31px;font-weight:650;letter-spacing:-1px;font-variant-numeric:tabular-nums;line-height:1.1}
.big .n{font-size:11.5px;color:var(--dim);margin-top:7px}
.rng{margin-top:14px;padding:14px 16px;background:rgba(91,141,239,.06);border:1px solid rgba(91,141,239,.18);border-radius:10px}
.rng .t{font-size:11px;color:var(--dim);margin-bottom:12px}
.dist{display:grid;grid-template-columns:1fr 1fr 1fr;gap:1px;background:var(--border);border-radius:8px;overflow:hidden}
.dist>div{background:var(--bg);padding:11px 8px;text-align:center}
.dist .h{font-size:10px;color:var(--dim2);letter-spacing:.4px}
.dist .n{font-size:17px;font-weight:600;margin-top:4px;font-variant-numeric:tabular-nums;letter-spacing:-.3px}
.dist .s{font-size:10px;color:var(--dim2);margin-top:2px}

canvas{width:100%;display:block}
.legend{display:flex;gap:18px;font-size:11px;color:var(--dim);margin-top:10px;flex-wrap:wrap}
.legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px;vertical-align:-1px}

table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{padding:11px 12px;text-align:right;border-bottom:1px solid var(--border);font-variant-numeric:tabular-nums}
th{color:var(--dim);font-weight:500;font-size:11px;text-transform:uppercase;letter-spacing:.4px;text-align:right}
th:first-child,td:first-child{text-align:left}
tbody tr:hover{background:rgba(255,255,255,.015)}
tr.hl{background:rgba(232,179,57,.055)}

.sc-tbl td.pos{color:var(--up)}
.sc-tbl td.neg{color:var(--dn)}
.sc-tbl tr.best td:first-child{box-shadow:inset 2px 0 0 var(--gold);padding-left:10px}
.sc-tbl tr.bad td{opacity:.6}
.tagq{font-size:9.5px;padding:1px 6px;border-radius:4px;margin-left:6px;white-space:nowrap}
.tagq.g{background:rgba(232,179,57,.14);color:var(--gold);border:1px solid rgba(232,179,57,.28)}
.tagq.b{background:rgba(139,150,173,.1);color:var(--dim2);border:1px solid var(--border)}

.tl{position:relative;padding-left:26px;margin-top:8px}
.tl::before{content:"";position:absolute;left:6px;top:8px;bottom:8px;width:1px;background:var(--border)}
.tl-item{position:relative;padding:0 0 22px}
.tl-item::before{content:"";position:absolute;left:-24px;top:6px;width:9px;height:9px;border-radius:50%;
  background:var(--bg);border:2px solid var(--dim2)}
.tl-item.now::before{border-color:var(--gold);box-shadow:0 0 0 3px rgba(232,179,57,.15)}
.tl-item.peak::before{border-color:var(--up);box-shadow:0 0 0 3px rgba(229,72,77,.15)}
.tl-item .when{font-size:11px;color:var(--dim2);letter-spacing:.5px}
.tl-item .what{font-size:13px;margin-top:2px}
.tl-item .why{font-size:11.5px;color:var(--dim);margin-top:3px}

.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:820px){.grid2{grid-template-columns:1fr}}

/* ===== 事件看板 ===== */
.tabs{display:flex;gap:2px;background:var(--bg);border:1px solid var(--border);border-radius:9px;padding:3px;width:fit-content;margin-bottom:18px;flex-wrap:wrap}
.tabs button{background:transparent;border:none;color:var(--dim);font-size:12px;padding:6px 15px;border-radius:6px;cursor:pointer;font-family:inherit;transition:.15s}
.tabs button.on{background:var(--surface2);color:var(--text);box-shadow:0 1px 3px rgba(0,0,0,.4)}
.evt-list{display:flex;flex-direction:column;gap:10px}
.evt{background:var(--surface2);border:1px solid var(--border);border-radius:11px;padding:15px 18px;position:relative;overflow:hidden}
.evt::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--dc,var(--dim2))}
.evt-top{display:flex;align-items:center;gap:9px;flex-wrap:wrap;margin-bottom:8px}
.evt-date{font-size:11px;color:var(--dim2);font-variant-numeric:tabular-nums}
.evt-badge{font-size:10px;padding:1.5px 7px;border-radius:5px;border:1px solid;letter-spacing:.3px;white-space:nowrap}
.b-up{color:#e5484d;border-color:rgba(229,72,77,.35);background:rgba(229,72,77,.08)}
.b-dn{color:#30a46c;border-color:rgba(48,164,108,.35);background:rgba(48,164,108,.08)}
.b-mid{color:#8b96ad;border-color:var(--border);background:rgba(139,150,173,.06)}
.evt-title{font-size:13.5px;font-weight:600;line-height:1.45;letter-spacing:.1px}
.evt-score{margin-left:auto;font-size:10.5px;color:var(--dim2);font-variant-numeric:tabular-nums;white-space:nowrap}
.evt-core{font-size:12.5px;color:var(--text);background:rgba(91,141,239,.055);border-left:2px solid var(--accent);
  padding:8px 12px;border-radius:0 6px 6px 0;margin:9px 0;line-height:1.6}
.evt-chain{font-size:11.5px;color:var(--dim);line-height:1.75}
.evt-src{font-size:10.5px;color:var(--dim2);margin-top:9px;padding-top:9px;border-top:1px dashed rgba(33,43,64,.85);line-height:1.5}
.evt-src a{color:var(--accent);text-decoration:none;margin-left:4px}
.evt-src a:hover{text-decoration:underline}
.est{color:#c9a227;font-size:9px;border:1px solid rgba(201,162,39,.32);padding:0 4px;border-radius:3px;margin-left:5px;vertical-align:1px}
.evt-foot{display:flex;justify-content:space-between;align-items:center;margin-top:11px;padding-top:10px;
  border-top:1px solid rgba(33,43,64,.8);gap:12px;flex-wrap:wrap}
.evt-watch{font-size:11px;color:var(--dim2);flex:1;min-width:200px}
.evt-watch b{color:var(--dim);font-weight:500}
.evt-life{display:flex;align-items:center;gap:7px;font-size:10.5px;color:var(--dim2);white-space:nowrap}
.life-track{width:64px;height:4px;background:var(--bg);border-radius:2px;overflow:hidden}
.life-fill{height:100%;border-radius:2px;background:var(--dc,var(--accent));opacity:.8}

.cal{display:grid;grid-template-columns:repeat(7,1fr);gap:6px;margin-top:4px}
.cal-h{font-size:10.5px;color:var(--dim2);text-align:center;padding:3px 0;letter-spacing:.4px}
.cal-d{background:var(--surface2);border:1px solid var(--border);border-radius:8px;min-height:78px;padding:6px 7px}
.cal-d.today{border-color:var(--gold);box-shadow:0 0 0 1px rgba(232,179,57,.22)}
.cal-d.off{background:transparent;border-color:transparent;opacity:.28}
.cal-n{font-size:10.5px;color:var(--dim2);margin-bottom:3px;font-variant-numeric:tabular-nums}
.cal-d.today .cal-n{color:var(--gold);font-weight:700}
.cal-e{font-size:9.5px;line-height:1.3;padding:2px 4px;border-radius:3px;margin-bottom:2px;display:block;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;border-left:2px solid}
.cal-e.up{color:#f0a6a8;background:rgba(229,72,77,.13);border-color:#e5484d}
.cal-e.dn{color:#7fd3a8;background:rgba(48,164,108,.13);border-color:#30a46c}
.cal-e.mid{color:#b3bccf;background:rgba(139,150,173,.13);border-color:#8b96ad}
.cal-e.sched{color:#8fa8d8;background:rgba(91,141,239,.10);border-color:#5b8def;border-left-style:dashed}
.cal-more{font-size:9px;color:var(--dim2);padding-left:2px}
.cal-nav{display:flex;align-items:center;gap:12px;margin-bottom:14px}
.cal-nav .m{font-size:13px;font-weight:600;min-width:90px}
.cal-nav button{background:var(--surface2);border:1px solid var(--border);color:var(--dim);width:26px;height:26px;
  border-radius:6px;cursor:pointer;font-size:12px;line-height:1;font-family:inherit}
.cal-nav button:hover{color:var(--text);border-color:#33415f}
.wk-day{display:grid;grid-template-columns:52px 1fr;gap:12px;padding:11px 0;border-bottom:1px solid rgba(33,43,64,.7)}
.wk-day:last-child{border-bottom:none}
.wk-d{font-size:10.5px;color:var(--dim2);line-height:1.4}
.wk-d b{display:block;font-size:15px;color:var(--text);font-weight:600;font-variant-numeric:tabular-nums}
.wk-d.now b{color:var(--gold)}
.wk-ev{font-size:12px;padding:3px 0;display:flex;gap:8px;align-items:baseline}
.wk-ev i{font-style:normal;font-size:9.5px;padding:1px 6px;border-radius:4px;flex-shrink:0}
.wk-ev .dc{color:#e5484d;background:rgba(229,72,77,.1)}
.wk-ev .sc{color:#30a46c;background:rgba(48,164,108,.1)}
.wk-empty{font-size:11px;color:var(--dim2);padding:3px 0}
.note{font-size:12px;color:var(--dim);line-height:1.75}
.note b{color:var(--text);font-weight:600}
.warn{background:rgba(229,72,77,.06);border:1px solid rgba(229,72,77,.2);border-radius:10px;padding:14px 16px;
  font-size:12px;color:#f0b7b9;line-height:1.7}
footer{margin-top:44px;padding-top:20px;border-top:1px solid var(--border);font-size:11px;color:var(--dim2);line-height:1.8}
.pill{display:inline-block;font-size:10.5px;padding:2px 8px;border-radius:5px;background:var(--surface2);
  border:1px solid var(--border);color:var(--dim);margin-left:6px;vertical-align:1px}
</style>
</head>
<body>
<div class="wrap">

<header>
  <div class="h-top">
    <div>
      <h1>BTC + 黄金 月度定投 · 测算与周期决策台
        <span>数据截至 <b id="asof">2026-12-09</b> · 历史样本 BTC 113 个月 / 黄金 200 个月（真实行情，非合成）</span>
      </h1>
    </div>
    <div style="display:flex;gap:8px;align-items:center">
      <span class="tag"><span class="dot"></span>引擎就绪</span>
      <button class="btn" onclick="refresh()">↻ 抓取实时价</button>
    </div>
  </div>
</header>

<div class="kpi">
  <div class="card" style="--c:var(--btc)">
    <div class="lbl">BTC / USDT <span id="btc-chg" class="up">▲ +0.96%</span></div>
    <div class="val" id="btc-px">47,122</div>
    <div class="sub" id="btc-sub">距历史高点 −62.7% · 极度超卖</div>
  </div>
  <div class="card" style="--c:var(--gold)">
    <div class="lbl">黄金 / USD·oz <span id="gold-chg" class="dn">▼ −0.32%</span></div>
    <div class="val" id="gold-px">3,752</div>
    <div class="sub" id="gold-sub">距历史高点 −32.9% · 中期调整</div>
  </div>
  <div class="card" style="--c:#8b5cf6">
    <div class="lbl">恐惧贪婪指数</div>
    <div class="val" id="fng-v">5</div>
    <div class="sub">极端恐惧 · 历史底部区</div>
  </div>
  <div class="card" style="--c:#5b8def">
    <div class="lbl">联邦基金利率</div>
    <div class="val" style="font-size:20px">3.75–4.00%</div>
    <div class="sub">12/10 待决议 · 预期 +25bp → 4.00–4.25%</div>
  </div>
</div>

<h2>① 核心测算器 <em>调整参数，实时重算</em></h2>
<div class="panel">
  <div class="calc">
    <div>
      <div class="field">
        <label>每月投入 · 每个资产（元）</label>
        <input type="number" id="amt" value="1000" min="100" step="100">
      </div>
      <div class="field">
        <label>定投期限</label>
        <div class="seg" id="seg-y">
          <button data-y="1">1 年</button>
          <button data-y="3" class="on">3 年</button>
          <button data-y="5">5 年</button>
        </div>
      </div>
      <div class="field">
        <label>BTC 配置占比 <span id="wv" style="color:var(--text)">50%</span></label>
        <input type="range" id="w" min="0" max="100" value="50" step="10">
      </div>
      <div class="field">
        <label>定投模式</label>
        <div class="seg" id="seg-m">
          <button data-m="fixed" class="on">固定金额</button>
          <button data-m="smart">估值加权</button>
        </div>
      </div>
      <div class="field">
        <label>测算口径</label>
        <div class="seg" id="seg-s">
          <button data-s="deep" class="on">当前状态类比</button>
          <button data-s="all">全历史平均</button>
        </div>
      </div>
      <div class="note" style="font-size:11px;color:var(--dim2);margin-top:14px">
        「当前状态类比」= 仅统计历史上 BTC 自高点回撤 &gt;50% 的入场时点（n=8），与 2027-01 所处位置同构。
      </div>
    </div>
    <div>
      <div class="result">
        <div class="big">
          <div class="k">累计投入</div>
          <div class="v" id="r-cost">72,000</div>
          <div class="n" id="r-months">36 期 × 2,000 元</div>
        </div>
        <div class="big">
          <div class="k">期末估值（中位情景）</div>
          <div class="v" id="r-final">160,272</div>
          <div class="n" id="r-profit">浮盈 +88,272</div>
        </div>
      </div>
      <div class="rng">
        <div class="t">历史同类入场点的收益分布（概率刻度）</div>
        <div class="dist">
          <div><div class="h">P10 悲观</div><div class="n" id="lb-lo">−12%</div><div class="s">10 分位</div></div>
          <div><div class="h">P50 中位</div><div class="n" id="lb-mid" style="color:var(--gold)">+87%</div><div class="s">基准情景</div></div>
          <div><div class="h">P90 乐观</div><div class="n" id="lb-hi">+339%</div><div class="s">90 分位</div></div>
        </div>
      </div>
      <div class="legend" style="margin-top:12px">
        <span>最深浮亏中位 <b id="r-dd" style="color:var(--text)">−24%</b></span>
        <span>正收益概率 <b id="r-win" style="color:var(--up)">96%</b></span>
      </div>
    </div>
  </div>
</div>

<h2>② 事件看板 <em>每日 Top 5 · 周/月挂历 · 到期自动下架</em></h2>
<div class="panel">
  <div class="tabs" id="evt-tabs">
    <button data-v="day" class="on">每日 Top 5</button>
    <button data-v="week">本周</button>
    <button data-v="month">月度挂历</button>
    <button data-v="arch">已消退</button>
  </div>
  <div id="evt-body"></div>
  <div class="note" style="margin-top:18px">
    <b>排序逻辑：</b>影响分 = 基础强度 × 2<sup>(−已过天数 / 半衰期)</sup>。半衰期按事件性质分档：情绪类 4–6 天、资金流 9–10 天、宏观 14 天、技术/制度类 21–30 天——结构性事件衰减慢，情绪事件退潮快，每天自动重排。
    <b>扩展规则：</b>默认展示 5 条；若第 6 条影响分仍 &gt;65，自动展开，最多 8 条——即「特殊情况按实际影响程度增加」。
    <b>下架机制：</b>每条事件带「影响消退日」，到期自动从主看板移入「已消退」归档，不再占用注意力。
    议题与日期均取自公开信源，每条附原文链接；2027 年 FOMC 日程依据美联储官网 2026-11-12 公告。<br><b>事实与判断的边界：</b>事件日期、数据、事实陈述均有来源可查（标 <span style="color:#c9a227">日期推定</span> 者除外，表示该日期为惯例推算而非官方公告）；而<b>影响方向、强度分、半衰期、传导逻辑均为分析判断，不是事实</b>——它们会错，请当作假设而非结论。<br><b>更新方式：</b>编辑 <code style="font-size:11px;color:var(--gold)">data/dca/events.json</code> 后运行 <code style="font-size:11px;color:var(--gold)">python3 scripts/gen_dca_dashboard.py</code> 重新生成页面；或用 <code style="font-size:11px;color:var(--gold)">scripts/event_digest.py --push</code> 直接推送到微信。
  </div>
</div>

<h2>③ 收益最大化窗口 <em>BTC 深跌起点后，持有 N 个月卖出的收益</em></h2>
<div class="panel">
  <canvas id="c-evo" height="300"></canvas>
  <div class="legend">
    <span><i style="background:var(--up)"></i>平均收益</span>
    <span><i style="background:var(--gold)"></i>中位收益</span>
    <span style="color:var(--accent)">▎标蓝区 = 第 30–36 个月，收益峰值区</span>
    <span style="color:var(--dim2)">虚线 = 样本仅 4–6 个，波动不代表规律</span>
  </div>
  <div class="note" style="margin-top:14px">
    样本为 8 个「BTC 自高点回撤超 50%」的入场点（2018-06 / 2018-10 / 2019-02 / 2020-03 / 2022-06 / 2022-10 / 2023-02 / 2023-06）。
    <b>收益在第 30–36 个月见顶（平均 +226% ~ +235%），第 39 个月起快速衰减，第 42 个月中位数腰斩至 +62%。</b>
    这不是巧合——它对应「熊底入场 → 约 24 个月后减半 → 再 12 个月见牛市顶」的周期结构。
  </div>
</div>

<h2>④ 行业定投对比 <em>十类行业 ETF · 3 年定投实测 · 前复权含分红</em></h2>
<div class="panel">
  <canvas id="c-sec" height="360"></canvas>
  <div class="legend">
    <span><i style="background:#e8b339"></i>高收益 · 低回撤</span>
    <span><i style="background:#f7931a"></i>高收益 · 高回撤</span>
    <span><i style="background:#5b8def"></i>低收益 · 低回撤</span>
    <span><i style="background:#5d6880"></i>低收益 · 高回撤</span>
    <span style="color:var(--dim2)">气泡大小 = 样本数 · 虚线为象限分界（收益 10% / 浮亏 −15%）</span>
  </div>
  <table class="sc-tbl" style="margin-top:18px">
    <thead><tr><th>行业 ETF</th><th>距高点</th><th>1 年</th><th>3 年</th><th>3 年浮亏</th><th>性价比</th><th>5 年</th><th>样本</th></tr></thead>
    <tbody id="tb-sec"></tbody>
  </table>
  <div class="note" style="margin-top:16px">
    <b>性价比 = 3 年收益 ÷ |3 年浮亏|</b>，衡量「承受一单位浮亏换来多少收益」。
    SOXX 孤悬右上（43.2% 收益 / −8.3% 浮亏）是唯一同时满足高收益与低回撤的标的；
    光伏、医疗、创新药全部落在左下——<b>跌了 65% 之后 3 年定投仍是负收益，这是价值陷阱的实证样本，不是抄底机会</b>。
    电力 ETF 靠最右侧（浮亏仅 −4.0%）但收益也低，定位是防守不是进攻。
    样本数 &lt;30 的标的（电力、机器人）结论仅供参考。
  </div>
</div>

<h2>⑤ 情景矩阵 <em>2027-01 起投 · 每月各 1,000 元</em></h2>
<div class="panel">
  <table>
    <thead><tr><th>情景 / 概率</th><th>期限</th><th>总投入</th><th>BTC 终值</th><th>黄金终值</th><th>合计</th><th>盈亏</th><th>收益率</th></tr></thead>
    <tbody id="tb-scen"></tbody>
  </table>
  <div class="note" style="margin-top:16px">
    概率权重：乐观 25% / 基准 45% / 悲观 25% / 极端 5%。<b>5 年期四个情景全部为正</b>，
    唯一亏损出现在 1–3 年期的悲观与极端路径。<br>
    注意本表数字<b>刻意低于</b>上方「历史统计」结果（3 年历史中位 +86% vs 本表基准 +67.5%）——
    差额是对量子计算叙事、ETF 持续流出等<b>本轮新增风险</b>的折价。历史统计告诉你「过去怎样」，
    情景判断回答「这次可能不同在哪」。
  </div>
</div>

<h2>⑥ 周期定位 <em>你正站在哪一格</em></h2>
<div class="grid2">
  <div class="panel">
    <div class="tl">
      <div class="tl-item now">
        <div class="when">2026-12 · 现在</div>
        <div class="what">熊市深水区 / 恐慌极值</div>
        <div class="why">BTC −62.7%，F&G=5，RSI 11.5，ETF 单月流出 57.8 亿美元，已跌破全市场实现价格</div>
      </div>
      <div class="tl-item">
        <div class="when">2027 H1</div>
        <div class="what">磨底 / 二次探底风险期</div>
        <div class="why">美联储仍将加息 2 次至 4.625%，流动性最紧；历史上熊底后 6 个月常有回踩</div>
      </div>
      <div class="tl-item">
        <div class="when">2027 H2</div>
        <div class="what">政策转向预期发酵</div>
        <div class="why">就业失速（11 月非农 −6,000）→ 加息停止 → 风险资产估值修复启动</div>
      </div>
      <div class="tl-item">
        <div class="when">2028-04</div>
        <div class="what">第四次减半</div>
        <div class="why">供给冲击 + 流动性转向共振，历史上减半后 6 个月开始主升</div>
      </div>
      <div class="tl-item peak">
        <div class="when">2029 H2 – 2030 H1</div>
        <div class="what">★ 收益峰值兑现窗口</div>
        <div class="why">距 2027-01 起投第 30–36 个月，历史同类样本平均收益 +226%~235%，应分批止盈</div>
      </div>
      <div class="tl-item">
        <div class="when">2030 H2 之后</div>
        <div class="what">新周期衰退 / 收益回吐</div>
        <div class="why">历史第 39–42 个月收益断崖，继续满仓持有的期望收益转负</div>
      </div>
    </div>
  </div>
  <div class="panel">
    <div class="note" style="margin-bottom:16px"><b>当前五项状态读数</b></div>
    <table>
      <thead><tr><th>指标</th><th>读数</th><th>位置</th><th>含义</th></tr></thead>
      <tbody>
        <tr><td>BTC 距 ATH</td><td class="dn">−62.7%</td><td>深跌区</td><td class="dn" style="text-align:left">历史 8 次同类，5 年胜率 100%</td></tr>
        <tr><td>恐惧贪婪</td><td class="dn">5</td><td>极端恐惧</td><td class="dn" style="text-align:left">底部区域信号</td></tr>
        <tr><td>BTC 12M 均线偏离</td><td class="dn">−32.1%</td><td>深度破位</td><td class="dn" style="text-align:left">超卖，均值回归压力大</td></tr>
        <tr><td>黄金距 ATH</td><td class="dn">−32.9%</td><td>中期调整</td><td style="text-align:left">长期趋势线之上 34%</td></tr>
        <tr><td>联邦基金利率</td><td class="up">4.125%</td><td>紧缩末段</td><td class="up" style="text-align:left">压制估值，但已近顶</td></tr>
        <tr><td>10Y 美债</td><td class="up">5.06%</td><td>高位</td><td class="up" style="text-align:left">实际利率高，压制无息资产</td></tr>
      </tbody>
    </table>
  </div>
</div>

<h2>⑦ 怎么投 · 执行规则</h2>
<div class="grid2">
  <div class="panel">
    <div class="note">
      <b style="color:var(--btc)">BTC 侧 —— 三段式</b><br><br>
      <b>第一段 2027-01 ~ 2027-12（累计期）：</b>每月 1,000 元固定投。此阶段价格大概率仍在 40,000–65,000 区间，
      浮亏是常态，<b>不要停投、不要看账户</b>。定投的价值全部来自这一段低位筹码。<br><br>
      <b>第二段 2028-01 ~ 2029-06（加速期）：</b>若价格仍低于 12 月均线，追加 50%（每月 1,500）；
      若已站上均线且减半临近，回到 1,000 基准。<br><br>
      <b>第三段 2029-07 ~ 2030-03（兑现期）：</b>累计收益 &gt;+150% 时，<b>分 4 批、每批卖出 25%</b>，
      间隔 2 个月。此阶段的目标不是赚最后一个铜板，而是把纸面财富变成现金。
    </div>
  </div>
  <div class="panel">
    <div class="note">
      <b style="color:var(--gold)">黄金侧 —— 单一规则</b><br><br>
      每月 1,000 元固定投，<b>不择时、不止盈</b>。黄金的定投逻辑与 BTC 完全不同：它不提供暴利（5 年 IRR 中位 7.7%），
      提供的是<b>组合的波动缓冲与尾部保险</b>。当 BTC 因量子叙事或监管冲击单月腰斩时，黄金往往是资金避风港——
      2026 年 12 月这一周就是活生生的例子。<br><br>
      <b>唯一调整条件：</b>若实际利率（10Y 美债 − 通胀预期）回落至 1.5% 以下，可将黄金月投额提到 1,300 元；
      若实际利率 &gt;3%，维持 1,000 元不加。<br><br>
      <b>不要做的：</b>不要因为黄金短期跑输 BTC 就砍掉它，那是 2021 年最常见的错误。
    </div>
  </div>
</div>

<h2>⑧ 信号触发器 <em>把「什么时候做什么」写成硬规则，避免临场情绪化</em></h2>
<div class="panel">
  <table>
    <thead><tr><th>信号</th><th>触发条件</th><th>对应动作</th><th>当前</th></tr></thead>
    <tbody>
      <tr><td><b>恐慌加仓</b></td><td>F&amp;G &lt; 15 且 BTC 距 ATH &lt; −55%</td><td>当月投入 ×1.5（上限 1.5 万/月）</td><td style="color:var(--up)">● 已触发</td></tr>
      <tr><td><b>加息见顶</b></td><td>美联储停止加息 / 首次降息</td><td>恢复基准 1,000 元，禁用杠杆</td><td style="color:var(--dim)">○ 未触发</td></tr>
      <tr><td><b>减半临近</b></td><td>距 2028-04 减半 &lt; 6 个月</td><td>投入 ×1.2，锁定不为短期波动减仓</td><td style="color:var(--dim)">○ 未触发</td></tr>
      <tr class="hl"><td><b>顶部止盈</b></td><td>定投累计收益 &gt; +150%</td><td>分 4 批卖出 25%/批，间隔 2 个月</td><td style="color:var(--dim)">○ 未触发</td></tr>
      <tr><td><b>趋势破坏</b></td><td>月线连续 3 月收于 12 月均线下方，且已进入兑现期</td><td>清剩余仓位，转黄金/现金</td><td style="color:var(--dim)">○ 未触发</td></tr>
      <tr><td><b>黑天鹅</b></td><td>单月跌幅 &gt; 35% 或交易所暴雷</td><td>暂停 1 期，先验证资产安全再恢复</td><td style="color:var(--dim)">○ 未触发</td></tr>
    </tbody>
  </table>
  <div class="note" style="margin-top:14px">
    <b>为什么要有这张表：</b>回测显示，深跌起点定投的<b>峰值浮盈中位数达 +277%</b>，但实际到 36 个月的收益中位只有 +181%——
    差额 96 个百分点，全部来自「没有兑现」。规则的价值不在于预测，而在于把「该走的时候走」变成不需要判断的机械动作。
  </div>
</div>

<h2>⑨ 关键风险 <em>必须先接受，再开始</em></h2>
<div class="panel">
  <div class="warn">
    <b>1. 量子叙事是这轮熊市的新变量，历史样本无法覆盖。</b>渣打已把 2027/2028/2029/2030 目标价全部下调 50%。
    若后量子迁移失败或引发信任危机，BTC 可能长期停留在 20,000–30,000，5 年情景将落入「极端」分支（概率约 5%）。<br><br>
    <b>2. 定投期间必然经历大幅浮亏。</b>历史深跌起点定投，最深浮亏中位 −24%，极端 −34%。
    以每月 2,000 元、投 3 年计，中途账户曾出现 −2.4 万元的浮亏是<b>正常现象</b>，不是失败信号。<br><br>
    <b>3. 「定投 5 年一定赚」是幸存者偏差。</b>历史 5 年期胜率 100%（n=53），但样本高度重叠且完整覆盖了两轮超级牛市。
    真实未来只有一次。<br><br>
    <b>4. 汇率是隐藏变量。</b>本表以美元计价测算，未计汇率。人民币若继续贬值，美元资产会额外增厚收益；反之则侵蚀。
  </div>
</div>

<footer>
  数据源：BTCUSDT 月线（Binance Vision API）· COMEX 黄金月线（东方财富）· 恐惧贪婪指数（alternative.me）· 联邦基金利率与美债收益率（公开报道）<br>
  回测方法：月度收盘价买入，滚动起点，共 101/77/53 个样本（1/3/5 年）。IRR 为月度现金流内部收益率年化。所有收益率为累计口径，非年化。<br>
  <b>本表为研究工具，不构成投资建议。</b>加密资产波动极大，历史表现不代表未来。请依据自身风险承受能力决策，盈亏自负。
</footer>
</div>

<script>
""" + DATA_JS + r"""
const money=n=>n.toLocaleString('zh-CN',{maximumFractionDigits:0});
let state={y:3,amt:1000,w:50,mode:'fixed',scope:'deep'};
const GFX={btc:47122.11,gold:3751.93};

function fmtPct(v){return (v>0?'+':'')+v.toFixed(1)+'%';}

// ---- 核心：按配置估算（历史分布插值 + 加权） ----
// ---- 核心：分段线性插值，50% 权重锚定真实联合回测 ----
function lerp(w,vG,vA,vB){ return w<=0.5 ? vG+(vA-vG)*(w/0.5) : vA+(vB-vA)*((w-0.5)/0.5); }
function estimate(){
  const y=String(state.y), w=state.w/100;
  const sc=state.scope==='deep'?'_deep':'';
  const mode_adj=state.mode==='smart'?1.15:1.0;
  const b=HIST['btc'+sc][y], g=HIST['gold'+sc][y], a=HIST['combo'+sc][y];
  const med=lerp(w,g[1],a[1],b[1])*mode_adj;
  const lo=lerp(w,g[0],a[0],b[0]);
  const hi=lerp(w,g[3],a[3],b[3]);
  const dd=lerp(w,g[5],a[5],b[5]);
  const win=lerp(w,g[2],a[2],b[2]);
  const per=state.amt*12*state.y;
  const cost=per*2;
  return {cost, per, med, lo, hi, dd, win, final:cost*(1+med/100)};
}

function render(){
  const e=estimate();
  document.getElementById('r-cost').textContent=money(e.cost);
  document.getElementById('r-months').textContent=state.y*12+' 期 × '+money(state.amt*2)+' 元';
  document.getElementById('r-final').textContent=money(e.final);
  const p=e.final-e.cost;
  const pe=document.getElementById('r-profit');
  pe.textContent=(p>=0?'浮盈 +':'浮亏 ')+money(p);
  pe.style.color=p>=0?'var(--up)':'var(--dn)';
  document.getElementById('r-dd').textContent=e.dd.toFixed(0)+'%';
  document.getElementById('r-win').textContent=e.win.toFixed(0)+'%';
  document.getElementById('lb-lo').textContent=fmtPct(e.lo);
  document.getElementById('lb-mid').textContent=fmtPct(e.med);
  document.getElementById('lb-hi').textContent=fmtPct(e.hi);
  document.getElementById('lb-lo').style.color=e.lo>=0?'var(--up)':'var(--dn)';
  document.getElementById('lb-hi').style.color='var(--up)';
}

// ---- 情景表 ----
const SCEN=[
 ['乐观 25%','+35%','+220%','+360%','+6%','+45%','+85%'],
 ['基准 45%','+10%','+110%','+190%','+2%','+25%','+55%'],
 ['悲观 25%','−28%','+20%','+75%','−5%','+12%','+30%'],
 ['极端 5%','−45%','−35%','+10%','−10%','+5%','+15%'],
];
(function(){
  const tb=document.getElementById('tb-scen');
  const yrs=[1,3,5];
  SCEN.forEach((row,i)=>{
    yrs.forEach((y,j)=>{
      const per=1000*12*y, cost=per*2;
      const bv=per*(1+parseFloat(row[1+j].replace('+','').replace('−','-'))/100);
      const gv=per*(1+parseFloat(row[4+j].replace('+','').replace('−','-'))/100);
      const tot=bv+gv, pl=tot-cost, ret=(tot/cost-1)*100;
      const tr=document.createElement('tr');
      if(i===1&&y===3) tr.className='hl';
      tr.innerHTML='<td>'+(j===0?row[0]:'')+'</td><td>'+y+' 年</td><td>'+money(cost)+'</td><td>'+money(bv)+'</td><td>'+money(gv)+'</td><td><b>'+money(tot)+'</b></td><td style="color:'+(pl>=0?'var(--up)':'var(--dn)')+'">'+(pl>=0?'+':'')+money(pl)+'</td><td style="color:'+(ret>=0?'var(--up)':'var(--dn)')+'">'+(ret>=0?'+':'')+ret.toFixed(1)+'%</td>';
      tb.appendChild(tr);
    });
  });
})();

// ---- 演化曲线 ----
function drawEvo(){
  const cv=document.getElementById('c-evo');
  const dpr=window.devicePixelRatio||1;
  const W=cv.clientWidth, H=300;
  cv.width=W*dpr; cv.height=H*dpr;
  const c=cv.getContext('2d'); c.scale(dpr,dpr);
  const pad={l:52,r:16,t:18,b:34};
  const pw=W-pad.l-pad.r, ph=H-pad.t-pad.b;
  const maxY=260, minY=-10;
  const X=m=>pad.l+(m-0)/60*pw;
  const Y=v=>pad.t+(maxY-v)/(maxY-minY)*ph;
  // grid
  c.strokeStyle='#1b2436'; c.lineWidth=1;
  c.font='10px -apple-system,sans-serif'; c.fillStyle='#5d6880';
  for(let v=0;v<=250;v+=50){
    const y=Y(v); c.beginPath(); c.moveTo(pad.l,y); c.lineTo(W-pad.r,y); c.stroke();
    c.textAlign='right'; c.fillText(v+'%',pad.l-8,y+3);
  }
  [0,6,12,18,24,30,36,42,48,54,60].forEach(m=>{
    const x=X(m); c.textAlign='center'; c.fillText(m+'月',x,H-14);
  });
  // peak zone
  c.fillStyle='rgba(91,141,239,.10)';
  c.fillRect(X(30),pad.t,X(36)-X(30),ph);
  // lines
  const drawLine=(idx,color)=>{
    const solid=EVO.filter(p=>p[0]<=42), dash=EVO.filter(p=>p[0]>=42);
    c.strokeStyle=color; c.lineWidth=2; c.lineJoin='round';
    c.setLineDash([]);
    c.beginPath(); solid.forEach((p,i)=>{ const x=X(p[0]),y=Y(p[idx]); i?c.lineTo(x,y):c.moveTo(x,y); }); c.stroke();
    c.setLineDash([4,4]);
    c.beginPath(); dash.forEach((p,i)=>{ const x=X(p[0]),y=Y(p[idx]); i?c.lineTo(x,y):c.moveTo(x,y); }); c.stroke();
    c.setLineDash([]);
    c.fillStyle=color;
    EVO.forEach(p=>{ c.globalAlpha=p[0]>42?0.55:1; c.beginPath(); c.arc(X(p[0]),Y(p[idx]),p[0]>42?2.2:2.6,0,7); c.fill(); c.globalAlpha=1; });
  };
  drawLine(1,'#e5484d');
  drawLine(2,'#e8b339');
  // peak labels
  c.fillStyle='#5b8def'; c.font='600 10px -apple-system,sans-serif'; c.textAlign='center';
  c.fillText('峰值区',X(33),pad.t-4);
  c.fillStyle='#5d6880'; c.font='9px -apple-system,sans-serif'; c.textAlign='right';
  c.fillText('n≤6，参考性下降',W-pad.r-4,pad.t+12);
}

// ---- 实时抓取 ----
async function refresh(){
  const btn=event.target; const old=btn.textContent; btn.textContent='抓取中…';
  try{
    const r1=await fetch('https://data-api.binance.vision/api/v3/ticker/24hr?symbol=BTCUSDT').then(r=>r.json());
    const r2=await fetch('https://data-api.binance.vision/api/v3/ticker/24hr?symbol=PAXGUSDT').then(r=>r.json());
    applyLive(parseFloat(r1.lastPrice),parseFloat(r1.priceChangePercent),parseFloat(r2.lastPrice),parseFloat(r2.priceChangePercent));
    btn.textContent='✓ 已更新';
  }catch(e){
    btn.textContent='⚠ 需 http 访问，用快照';
  }
  setTimeout(()=>btn.textContent=old,2200);
}
function applyLive(bp,bc,gp,gc){
  GFX.btc=bp; GFX.gold=gp;
  document.getElementById('btc-px').textContent=money(bp);
  document.getElementById('gold-px').textContent=money(gp);
  const b1=document.getElementById('btc-chg'), b2=document.getElementById('gold-chg');
  b1.textContent=(bc>=0?'▲ +':'▼ ')+bc.toFixed(2)+'%';
  b1.style.color=bc>=0?'var(--up)':'var(--dn)';
  b2.textContent=(gc>=0?'▲ +':'▼ ')+gc.toFixed(2)+'%';
  b2.style.color=gc>=0?'var(--up)':'var(--dn)';
  const athB=126200;
  document.getElementById('btc-sub').textContent='距历史高点 '+((bp/athB-1)*100).toFixed(1)+'% · 极端超卖';
  document.getElementById('gold-sub').textContent='距历史高点 '+((gp/5595-1)*100).toFixed(1)+'% · 中期调整';
  document.getElementById('asof').textContent=new Date().toLocaleString('zh-CN',{hour12:false});
}

// ================= 事件看板 =================
const DAY=864e5;
const D=s=>{const[a,b,c]=s.split("-").map(Number);return new Date(a,b-1,c);};
const NOW=()=>{const n=new Date();return new Date(n.getFullYear(),n.getMonth(),n.getDate());};
const fmt=s=>s.slice(5).replace("-","/");

// s=基础强度(0-100) hl=影响半衰期(天) decay=消退日 dir:1利多 -1利空 0中性
/* events injected from data/dca/events.json */

// 长期日程（仅在月历中显示，不占每日看板）
/* long schedule injected */

function evtScore(e){
  const dd=(NOW()-D(e.d))/DAY;
  if(dd<0) return e.s;
  return Math.round(e.s*Math.pow(0.5,dd/e.hl));
}
function evtStat(e){
  const n=NOW();
  if(n<D(e.d)) return "pending";
  if(n>=D(e.decay)) return "expired";
  return "active";
}
function evtCard(e){
  const s=evtStat(e), sc=evtScore(e);
  const col=e.dir>0?"#e5484d":(e.dir<0?"#30a46c":"#8b96ad");
  const badge=e.dir>0?'<span class="evt-badge b-up">▲ 利多</span>'
             :e.dir<0?'<span class="evt-badge b-dn">▼ 利空</span>'
             :'<span class="evt-badge b-mid">◆ 中性</span>';
  const total=Math.max(1,(D(e.decay)-D(e.d))/DAY);
  const passed=Math.max(0,Math.min(total,(NOW()-D(e.d))/DAY));
  const pct=s==="expired"?100:Math.round(passed/total*100);
  const left=Math.ceil((D(e.decay)-NOW())/DAY);
  const life = s==="expired" ? `已于 ${fmt(e.decay)} 消退`
             : s==="pending" ? `待发生 · ${Math.ceil((D(e.d)-NOW())/DAY)} 天后`
             : `影响至 ${fmt(e.decay)} · 剩 ${left} 天`;
  return `<div class="evt" style="--dc:${col}">
    <div class="evt-top">
      <span class="evt-date">${fmt(e.d)}</span>${badge}
      <span class="evt-badge b-mid">${e.cat}</span>${e.est?'<span class="est">日期推定</span>':''}
      <span class="evt-score">影响 ${sc}</span>
    </div>
    <div class="evt-title">${e.t}</div>
    <div class="evt-core">${e.core}</div>
    <div class="evt-chain">${e.chain}</div>
    <div class="evt-src">来源：${e.src||'—'}${e.url?'<a href="'+e.url+'" target="_blank" rel="noopener">原文 ↗</a>':''}</div>
    <div class="evt-foot">
      <div class="evt-watch"><b>跟踪</b> ${e.watch}</div>
      <div class="evt-life">${life}<div class="life-track"><div class="life-fill" style="width:${pct}%"></div></div></div>
    </div>
  </div>`;
}

function viewDay(){
  const list=EVENTS.filter(e=>evtStat(e)!=="expired")
    .map(e=>({e,s:evtScore(e)})).sort((a,b)=>b.s-a.s);
  let n=Math.min(5,list.length);
  while(n<list.length&&n<8&&list[n].s>65) n++;
  const tip=`<div class="note" style="margin-bottom:14px;font-size:11.5px">事件库更新 ${EVT_UPDATED} · 在册 ${list.length} 条 · 展示 ${n} 条${
    n>5?'（第 6 条影响分仍 >65，自动扩展）':''} · 数据时点 ${new Date().toLocaleString('zh-CN',{hour12:false})}</div>`;
  document.getElementById("evt-body").innerHTML=tip+
    `<div class="evt-list">${list.slice(0,n).map(x=>evtCard(x.e)).join("")}</div>`;
}
function viewWeek(){
  const n=NOW(), dow=(n.getDay()+6)%7, mon=new Date(n.getTime()-dow*DAY);
  let h='<div>';
  for(let i=0;i<7;i++){
    const d=new Date(mon.getTime()+i*DAY);
    const ds=`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`;
    const evs=EVENTS.filter(e=>e.d===ds);
    const isNow=d.getTime()===n.getTime();
    h+=`<div class="wk-day"><div class="wk-d${isNow?' now':''}">${"一二三四五六日"[i]}<b>${String(d.getDate()).padStart(2,"0")}</b></div><div>`;
    if(!evs.length) h+='<div class="wk-empty">—</div>';
    evs.forEach(e=>{h+=`<div class="wk-ev"><i class="${e.dir>0?'dc':'sc'}">${e.dir>0?'利多':'利空'}</i><span>${e.t}</span></div>`;});
    h+='</div></div>';
  }
  document.getElementById("evt-body").innerHTML=h+'</div>';
}
let calY,calM;
function viewMonth(){
  const first=new Date(calY,calM,1), off=(first.getDay()+6)%7;
  const days=new Date(calY,calM+1,0).getDate(), n=NOW();
  let h=`<div class="cal-nav"><button onclick="calShift(-1)">‹</button><span class="m">${calY} 年 ${calM+1} 月</span><button onclick="calShift(1)">›</button></div><div class="cal">`;
  "一二三四五六日".split("").forEach(x=>h+=`<div class="cal-h">${x}</div>`);
  for(let i=0;i<off;i++) h+='<div class="cal-d off"></div>';
  for(let d=1;d<=days;d++){
    const ds=`${calY}-${String(calM+1).padStart(2,"0")}-${String(d).padStart(2,"0")}`;
    const isNow=(calY===n.getFullYear()&&calM===n.getMonth()&&d===n.getDate());
    const evs=EVENTS.filter(e=>e.d===ds), sc=LONG.filter(e=>e.d===ds);
    h+=`<div class="cal-d${isNow?' today':''}"><div class="cal-n">${d}</div>`;
    evs.slice(0,2).forEach(e=>{
      const cls=e.dir>0?'up':(e.dir<0?'dn':'mid');
      h+=`<span class="cal-e ${cls}" title="${e.t}">${e.a||e.t.slice(0,8)}</span>`;
    });
    sc.slice(0,1).forEach(e=>h+=`<span class="cal-e sched">${e.t}</span>`);
    if(evs.length>2) h+=`<span class="cal-more">+${evs.length-2} 条</span>`;
    h+='</div>';
  }
  h+='</div>';
  // 本月持续影响甘特条
  const mStart=new Date(calY,calM,1), mEnd=new Date(calY,calM+1,0), daysIn=days;
  const act=EVENTS.filter(e=>{const a=D(e.d),z=D(e.decay);return z>=mStart&&a<=mEnd&&evtStat(e)!=="expired";})
                  .map(e=>({e,s:evtScore(e)}))
                  .sort((a,b)=>b.s-a.s).slice(0,10);
  if(act.length){
    h+='<div style="margin-top:20px"><div class="note" style="font-size:11px;margin-bottom:10px"><b>本月影响区间</b>（横条 = 该事件仍在影响的时间跨度，右端即下架日 · 按影响分排序前 10 · 跨月事件在本月右边界截断，剩余天数按实际消退日计）</div>';
    act.forEach(x=>{
      const e=x.e;
      const a=new Date(Math.max(D(e.d).getTime(),mStart.getTime()));
      const z=new Date(Math.min(D(e.decay).getTime(),mEnd.getTime()));
      const left=((a-mStart)/DAY)/daysIn*100;
      const w=Math.max(2,(((z-a)/DAY)+1)/daysIn*100);
      const col=e.dir>0?'#e5484d':(e.dir<0?'#30a46c':'#8b96ad');
      const mark=e.dir>0?'▲':(e.dir<0?'▼':'◆');
      const leftDays=Math.ceil((D(e.decay)-NOW())/DAY);
      h+=`<div style="display:flex;align-items:center;gap:10px;margin-bottom:7px">
        <div style="width:118px;font-size:10.5px;color:${col};white-space:nowrap;overflow:hidden;text-overflow:ellipsis" title="${e.t}">${mark} ${e.a||e.t}</div>
        <div style="flex:1;height:7px;background:var(--bg);border-radius:4px;position:relative">
          <div style="position:absolute;left:${left}%;width:${w}%;top:0;bottom:0;background:${col};opacity:.5;border-radius:4px"></div>
        </div>
        <div style="width:62px;font-size:10px;color:var(--dim2);text-align:right">${leftDays>0?leftDays+' 天':'已消退'}</div>
      </div>`;
    });
    h+='</div>';
  }
  document.getElementById("evt-body").innerHTML=h;
}
function calShift(k){calM+=k;if(calM>11){calM=0;calY++;}if(calM<0){calM=11;calY--;}viewMonth();}
function viewArch(){
  const list=EVENTS.filter(e=>evtStat(e)==="expired").sort((a,b)=>D(b.decay)-D(a.decay));
  if(!list.length){
    document.getElementById("evt-body").innerHTML='<div class="note" style="color:var(--dim2)">暂无已消退事件。每条事件到期后会自动归档到这里，不占主看板。</div>';
    return;
  }
  document.getElementById("evt-body").innerHTML=
    `<div class="note" style="margin-bottom:14px;font-size:11.5px">${list.length} 条已消退 · 按消退日倒序</div>`+
    `<div class="evt-list">${list.map(e=>evtCard(e)).join("")}</div>`;
}
document.querySelectorAll("#evt-tabs button").forEach(b=>b.onclick=()=>{
  document.querySelectorAll("#evt-tabs button").forEach(x=>x.classList.remove("on"));
  b.classList.add("on");
  const v=b.dataset.v;
  if(v==="day")viewDay(); else if(v==="week")viewWeek(); else if(v==="month")viewMonth(); else viewArch();
});
(function(){const n=NOW();calY=n.getFullYear();calM=n.getMonth();viewDay();})();

// ================= 行业定投对比 =================
function drawSec(){
  const cv=document.getElementById('c-sec');
  if(!cv||!SECTORS) return;
  const dpr=window.devicePixelRatio||1, W=cv.clientWidth, H=360;
  cv.width=W*dpr; cv.height=H*dpr;
  const c=cv.getContext('2d'); c.setTransform(dpr,0,0,dpr,0,0);
  const pad={l:54,r:20,t:26,b:46};
  const pw=W-pad.l-pad.r, ph=H-pad.t-pad.b;
  const X0=-40,X1=3, Y0=-28,Y1=48;
  const X=v=>pad.l+(v-X0)/(X1-X0)*pw;
  const Y=v=>pad.t+(Y1-v)/(Y1-Y0)*ph;

  // 象限底色（右上：高收益低回撤）
  c.fillStyle='rgba(232,179,57,.05)';
  c.fillRect(X(-15),Y(Y1),X(X1)-X(-15),Y(10)-Y(Y1));

  // 网格
  c.strokeStyle='#1b2436'; c.lineWidth=1;
  c.font='10px -apple-system,sans-serif'; c.fillStyle='#5d6880';
  [-40,-30,-20,-10,0].forEach(v=>{
    const x=X(v); c.beginPath(); c.moveTo(x,pad.t); c.lineTo(x,pad.t+ph); c.stroke();
    c.textAlign='center'; c.fillText(v+'%',x,H-28);
  });
  [-20,-10,0,10,20,30,40].forEach(v=>{
    const y=Y(v); c.beginPath(); c.moveTo(pad.l,y); c.lineTo(W-pad.r,y); c.stroke();
    c.textAlign='right'; c.fillText(v+'%',pad.l-8,y+3);
  });

  // 象限分界
  c.strokeStyle='#33415f'; c.setLineDash([3,4]);
  c.beginPath(); c.moveTo(X(-15),pad.t); c.lineTo(X(-15),pad.t+ph); c.stroke();
  c.beginPath(); c.moveTo(pad.l,Y(10)); c.lineTo(W-pad.r,Y(10)); c.stroke();
  c.setLineDash([]);

  // 轴标题
  c.fillStyle='#8b96ad'; c.font='10.5px -apple-system,sans-serif';
  c.textAlign='center'; c.fillText('3 年定投最深浮亏  → 越靠右越稳', pad.l+pw/2, H-8);
  c.save(); c.translate(15,pad.t+ph/2); c.rotate(-Math.PI/2);
  c.fillText('3 年定投收益  → 越靠上越赚',0,0); c.restore();

  // 点位
  const placed=[];
  SECTORS.forEach(sc=>{
    if(sc.r3==null||sc.d3==null) return;
    const x=X(sc.d3), y=Y(sc.r3);
    const good=sc.r3>10&&sc.d3>-15, lowRisk=sc.d3>-15, hiRet=sc.r3>10;
    const col= good?'#e8b339' : (hiRet?'#f7931a' : (lowRisk?'#5b8def':'#5d6880'));
    const r=Math.max(4.5,Math.min(11,Math.sqrt(sc.c3||20)*0.82));
    c.beginPath(); c.arc(x,y,r,0,7); c.fillStyle=col; c.globalAlpha=.22; c.fill();
    c.globalAlpha=1; c.strokeStyle=col; c.lineWidth=1.6; c.stroke();

    // 标签防重叠
    let lx=x+r+5, ly=y+3.5;
    for(let i=0;i<placed.length;i++){
      const q=placed[i];
      if(Math.abs(q.x-lx)<36 && Math.abs(q.y-ly)<12.5) ly=q.y+13;
    }
    placed.push({x:lx,y:ly});
    c.fillStyle= good?'#e8b339' : (col==='#5d6880'?'#8b96ad':'#b3bccf');
    c.font=(good?'600 ':'')+'10px -apple-system,sans-serif';
    c.textAlign='left'; c.fillText(sc.ab,lx,ly);
  });
}

function renderSecTable(){
  const tb=document.getElementById('tb-sec');
  if(!tb||!SECTORS) return;
  tb.innerHTML='';
  SECTORS.forEach(sc=>{
    const good=sc.r3>10&&sc.d3>-15, bad=sc.r3<0;
    const q=(sc.r3!=null&&sc.d3)?(sc.r3/Math.abs(sc.d3)).toFixed(1):'—';
    const cell=v=>{
      if(v==null) return '<td style="color:var(--dim2)">—</td>';
      const cls=v>0?'pos':(v<0?'neg':'');
      return `<td class="${cls}">${v>0?'+':''}${v.toFixed(1)}%</td>`;
    };
    const tr=document.createElement('tr');
    if(good) tr.className='best'; else if(bad) tr.className='bad';
    tr.innerHTML=`<td>${sc.n}${good?'<span class="tagq g">最优</span>':(bad?'<span class="tagq b">回避</span>':'')}</td>`+
      `<td class="neg">${sc.dd.toFixed(0)}%</td>${cell(sc.r1)}${cell(sc.r3)}${cell(sc.d3)}`+
      `<td>${q}</td>${cell(sc.r5)}<td style="color:var(--dim2)">${sc.c3||0}</td>`;
    tb.appendChild(tr);
  });
}

// ---- 绑定 ----
document.querySelectorAll('#seg-y button').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('#seg-y button').forEach(x=>x.classList.remove('on'));
  b.classList.add('on'); state.y=+b.dataset.y; render();
});
document.querySelectorAll('#seg-m button').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('#seg-m button').forEach(x=>x.classList.remove('on'));
  b.classList.add('on'); state.mode=b.dataset.m; render();
});
document.querySelectorAll('#seg-s button').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('#seg-s button').forEach(x=>x.classList.remove('on'));
  b.classList.add('on'); state.scope=b.dataset.s; render();
});
document.getElementById('amt').oninput=e=>{state.amt=+e.target.value||1000;render();};
document.getElementById('w').oninput=e=>{
  state.w=+e.target.value;
  document.getElementById('wv').textContent=state.w+'%';
  render();
};
window.addEventListener('resize',()=>{drawEvo();drawSec();});
render(); drawEvo(); drawSec(); renderSecTable();
</script>
</body>
</html>
"""

open("reports/定投测算台_BTC_黄金.html", "w", encoding="utf-8").write(HTML)
print("written:", len(HTML), "bytes")
