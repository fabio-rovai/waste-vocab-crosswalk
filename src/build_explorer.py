"""Generate a self-contained explorer for the crosswalk.

No network, no libraries: charts are inline SVG built from data embedded at build time,
so the file works from disk and inside a strict content security policy. Regenerate
whenever the vocabularies, mappings or metrics change.
"""
from __future__ import annotations

import json
import os
from collections import defaultdict

from report_engine import CHANNELS, read_sssom, report, demo_composition

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(HERE, "results")
OUT_DIR = os.path.join(HERE, "explorer")

CHANNEL_LABELS = {
    "ewc": "EWC / List of Waste",
    "epr": "pEPR categories",
    "ram": "RAM 2027 groups",
    "simpler": "Simpler Recycling",
}


def per_class_table() -> list[dict]:
    """One row per perception class: what each channel would record for it."""
    align = {ch: defaultdict(list) for ch in CHANNELS}
    labels: dict[str, str] = {}
    obj_labels: dict[str, str] = {}
    for ch in CHANNELS:
        for r in read_sssom(ch):
            align[ch][r["subject_id"]].append(r)
            labels[r["subject_id"]] = r["subject_label"]
            if r["object_id"]:
                obj_labels[r["object_id"]] = r["object_label"]

    comp = demo_composition()
    rows = []
    for sid, label in sorted(labels.items(), key=lambda kv: int(kv[0].split(":")[1])):
        row = {"id": sid, "label": label, "count": int(comp.get(sid, 0)), "channels": {}}
        for ch in CHANNELS:
            real = [r for r in align[ch][sid] if r["predicate_id"] != "sssom:NoMapping"]
            if not real:
                row["channels"][ch] = {"state": "out-of-scope", "values": [],
                                       "note": align[ch][sid][0]["comment"]}
            elif len(real) == 1:
                row["channels"][ch] = {
                    "state": "determined",
                    "values": [real[0]["object_label"]],
                    "note": real[0]["comment"],
                    "lexical": real[0]["mapping_justification"] == "semapv:LexicalMatching"}
            else:
                row["channels"][ch] = {
                    "state": "undetermined",
                    "values": [r["object_label"] for r in real],
                    "note": real[0]["comment"], "lexical": False}
        rows.append(row)
    return rows


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    cross = json.load(open(os.path.join(RESULTS, "crosswalk_report.json")))
    comp = demo_composition()
    reports = {ch: report(comp, ch) for ch in CHANNELS}

    data = {
        "channels": [
            {
                "key": ch,
                "label": CHANNEL_LABELS[ch],
                "targets": cross["channels"][ch]["target_concepts_available"],
                "values_used": cross["channels"][ch]["uniform_weighting"]["distinct_reported_values"],
                "fan_in": cross["channels"][ch]["uniform_weighting"]["max_fan_in"],
                "retained": cross["channels"][ch]["uniform_weighting"]["retained_fraction"],
                "retained_weighted": cross["channels"][ch]["annotation_weighting"]["retained_fraction"],
                "bits_lost": cross["channels"][ch]["uniform_weighting"]["h_conditional_bits"],
                "oos": cross["channels"][ch]["out_of_scope_classes"],
                "undet": cross["channels"][ch]["underdetermined_classes"],
                "lexical": cross["channels"][ch]["lexically_supported_rows"],
                "rows": cross["channels"][ch]["mapping_rows"],
            }
            for ch in CHANNELS
        ],
        "h_source": cross["channels"]["ewc"]["uniform_weighting"]["h_source_bits"],
        "answerability": cross["answerability"],
        "classes": per_class_table(),
        "epr_report": reports["epr"],
        "reports_summary": {
            ch: {"lines": reports[ch]["reported_categories"],
                 "unrep": reports[ch]["share_not_representable"],
                 "undet": reports[ch]["share_in_undetermined_classes"]}
            for ch in CHANNELS},
    }

    html = TEMPLATE.replace("__DATA__", json.dumps(data, separators=(",", ":")))
    path = os.path.join(OUT_DIR, "index.html")
    with open(path, "w") as fh:
        fh.write(html)
    print(f"wrote {path} ({len(html):,} bytes)")


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>What UK waste reporting throws away</title>
<style>
  :root {
    color-scheme: light;
    --page: #f9f9f7; --surface-1: #fcfcfb; --border: #e3e3df;
    --text-primary: #0b0b0b; --text-secondary: #52514e; --text-muted: #77766f;
    --series-1: #2a78d6; --series-2: #eb6834; --series-3: #1baf7a;
    --good: #0ca30c; --warning: #fab219; --serious: #ec835a; --critical: #d03b3b;
    --grid: #ebebe7;
  }
  @media (prefers-color-scheme: dark) {
    :root:where(:not([data-theme="light"])) {
      color-scheme: dark;
      --page: #0d0d0d; --surface-1: #1a1a19; --border: #333330;
      --text-primary: #ffffff; --text-secondary: #c3c2b7; --text-muted: #928f85;
      --series-1: #3987e5; --series-2: #d95926; --series-3: #199e70;
      --grid: #2a2a28;
    }
  }
  :root[data-theme="dark"] {
    color-scheme: dark;
    --page: #0d0d0d; --surface-1: #1a1a19; --border: #333330;
    --text-primary: #ffffff; --text-secondary: #c3c2b7; --text-muted: #928f85;
    --series-1: #3987e5; --series-2: #d95926; --series-3: #199e70;
    --grid: #2a2a28;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; background: var(--page); color: var(--text-primary);
    font: 15px/1.55 ui-sans-serif, system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  .wrap { max-width: 1080px; margin: 0 auto; padding: 40px 20px 80px; }
  h1 { font-size: 30px; line-height: 1.2; margin: 0 0 12px; letter-spacing: -0.015em; }
  h2 { font-size: 19px; margin: 44px 0 6px; letter-spacing: -0.01em; }
  p { color: var(--text-secondary); margin: 0 0 14px; max-width: 74ch; }
  .lede { font-size: 17px; color: var(--text-primary); max-width: 70ch; }
  .card {
    background: var(--surface-1); border: 1px solid var(--border);
    border-radius: 10px; padding: 20px; margin: 18px 0;
  }
  .tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin: 22px 0; }
  .tile { background: var(--surface-1); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }
  .tile .n { font-size: 26px; font-weight: 600; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
  .tile .k { font-size: 12px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.06em; margin-top: 3px; }
  table { border-collapse: collapse; width: 100%; font-size: 14px; }
  th, td { text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }
  th { color: var(--text-muted); font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: 0.05em; }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
  .scroll { overflow-x: auto; }
  .pill { display: inline-flex; align-items: center; gap: 5px; padding: 2px 8px; border-radius: 999px;
          font-size: 12px; font-weight: 600; border: 1px solid var(--border); white-space: nowrap; }
  .pill i { font-style: normal; }
  .s-yes    { color: var(--good); }
  .s-part   { color: var(--warning); }
  .s-undet  { color: var(--serious); }
  .s-coll   { color: var(--critical); }
  .s-oos    { color: var(--text-muted); }
  .muted { color: var(--text-muted); font-size: 13px; }
  .tip {
    position: fixed; pointer-events: none; opacity: 0; transition: opacity .12s;
    background: var(--surface-1); border: 1px solid var(--border); border-radius: 8px;
    padding: 8px 10px; font-size: 13px; max-width: 300px; z-index: 50;
    box-shadow: 0 6px 22px rgba(0,0,0,.14); color: var(--text-primary);
  }
  select, button {
    font: inherit; background: var(--surface-1); color: var(--text-primary);
    border: 1px solid var(--border); border-radius: 8px; padding: 7px 10px;
  }
  .controls { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 14px 0 4px; }
  svg { display: block; max-width: 100%; overflow: visible; }
  .bar-label { font-size: 12px; fill: var(--text-secondary); font-variant-numeric: tabular-nums; }
  .bar-value { font-size: 12px; font-weight: 600; fill: var(--text-primary); font-variant-numeric: tabular-nums; }
  .axis line { stroke: var(--grid); }
  footer { margin-top: 56px; padding-top: 18px; border-top: 1px solid var(--border); }
  a { color: var(--series-1); }
  .legend { display: flex; flex-wrap: wrap; gap: 14px; margin: 10px 0 2px; font-size: 13px; color: var(--text-secondary); }
  .swatch { width: 11px; height: 11px; border-radius: 3px; display: inline-block; margin-right: 5px; vertical-align: -1px; }
</style>
</head>
<body>
<div class="wrap">

<h1>What UK waste reporting throws away</h1>
<p class="lede">AI waste analytics classify material at the belt in over a hundred categories.
Every UK channel that consumes composition data accepts between 7 and 47. This is what
survives the journey, measured, and which operational questions stop being answerable.</p>

<div class="tiles" id="tiles"></div>

<h2>Detail retained, by reporting channel</h2>
<p>Mutual information between the perception class and the value the channel records, as a
share of perception-class entropy. The source vocabulary carries
<span id="hsrc"></span> bits of composition detail.</p>
<div class="card">
  <div id="chart-retained"></div>
  <p class="muted">Bars are an upper bound: a class whose value is undetermined is credited
  with its whole candidate set.</p>
</div>

<h2>The alignment is not a function, in either direction</h2>
<p>Collapse is only one of three failure modes, and the other two are invisible to
conventional mapping quality measures.</p>
<div class="card scroll">
  <table id="tbl-modes"></table>
</div>

<h2>Which operational questions survive</h2>
<p>Each question needs two groups of perception classes to stay distinguishable.
<b>Collapsed</b> means the channel gives them the same value. <b>Undetermined</b> means a class
does not fix its own value, so the distinction survives only if whoever completes the
return happens to guess consistently. <b>Partial</b> means one group is not recorded at all.</p>
<div class="legend">
  <span><i class="swatch" style="background:var(--good)"></i>yes, answerable</span>
  <span><i class="swatch" style="background:var(--warning)"></i>partial</span>
  <span><i class="swatch" style="background:var(--serious)"></i>undetermined</span>
  <span><i class="swatch" style="background:var(--critical)"></i>collapsed</span>
</div>
<div class="card scroll">
  <table id="tbl-answer"></table>
</div>

<h2>A return with its uncertainty shown</h2>
<p>The same composition put through the pEPR categories. Because some perception classes do
not determine their category, each line is an interval rather than a number. The solid part
is mass that can only be that category; the outlined extension is mass that might be.</p>
<div class="card">
  <div id="chart-interval"></div>
  <div class="legend">
    <span><i class="swatch" style="background:var(--series-1)"></i>certain</span>
    <span><i class="swatch" style="border:1.5px dashed var(--series-2);background:transparent"></i>possible additional</span>
  </div>
  <p class="muted" id="interval-note"></p>
</div>

<h2>Every perception class, and what each channel records</h2>
<div class="controls">
  <label>Show
    <select id="filter">
      <option value="all">all classes</option>
      <option value="undetermined">only undetermined somewhere</option>
      <option value="out-of-scope">only out of scope somewhere</option>
      <option value="lexical">only mappings grounded in the regulator's own words</option>
    </select>
  </label>
  <span class="muted" id="filter-count"></span>
</div>
<div class="card scroll">
  <table id="tbl-classes"></table>
</div>

<footer>
  <p class="muted">Source vocabulary: TACO (60 classes, 4,784 annotations, MIT). Targets
  transcribed from PackUK, RAM 2027 guidance, Simpler Recycling guidance and the Defra
  digital waste tracking receipt definitions (all Open Government Licence v3.0); EWC reused
  from ewc-onto (CC BY 4.0). Counts shown are TACO annotation counts, which are item counts
  from litter photography and not belt tonnages. Full method, limits and release gate:
  <a href="https://github.com/fabio-rovai/waste-vocab-crosswalk">github.com/fabio-rovai/waste-vocab-crosswalk</a>.</p>
</footer>
</div>

<div class="tip" id="tip"></div>

<script>
const DATA = __DATA__;
const tip = document.getElementById('tip');
function showTip(html, ev) {
  tip.innerHTML = html; tip.style.opacity = 1;
  const pad = 14, w = 300;
  let x = ev.clientX + pad, y = ev.clientY + pad;
  if (x + w > window.innerWidth) x = ev.clientX - w - pad;
  if (y + 130 > window.innerHeight) y = ev.clientY - 130;
  tip.style.left = x + 'px'; tip.style.top = y + 'px';
}
function hideTip() { tip.style.opacity = 0; }
const pct = v => (v * 100).toFixed(1) + '%';
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

/* ---- stat tiles ---- */
(function () {
  const worst = DATA.channels.reduce((a, b) => a.retained < b.retained ? a : b);
  const anyNone = DATA.answerability.filter(q =>
    Object.values(q.channels).every(v => v !== 'yes')).length;
  const tiles = [
    ['bits of detail in', DATA.h_source.toFixed(3), 'the perception vocabulary'],
    ['worst channel', pct(worst.retained), worst.label + ' retains'],
    ['questions answerable nowhere', anyNone + ' of ' + DATA.answerability.length, 'of the operational set'],
    ['EWC codes reached', DATA.channels[0].values_used + ' of ' + DATA.channels[0].targets, 'granularity left unused'],
  ];
  document.getElementById('tiles').innerHTML = tiles.map(t =>
    `<div class="tile"><div class="n">${esc(t[1])}</div><div class="k">${esc(t[0])}</div>
     <div class="muted">${esc(t[2])}</div></div>`).join('');
  document.getElementById('hsrc').textContent = DATA.h_source.toFixed(3);
})();

/* ---- retained bars: single series, direct-labelled, no legend ---- */
(function () {
  const rows = DATA.channels.slice().sort((a, b) => b.retained - a.retained);
  const W = 720, rowH = 44, padL = 168, padR = 96, H = rows.length * rowH + 26;
  const plotW = W - padL - padR;
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Detail retained by channel">`;
  for (let g = 0; g <= 1.0001; g += 0.25) {
    const x = padL + g * plotW;
    s += `<g class="axis"><line x1="${x}" y1="14" x2="${x}" y2="${H - 16}"/></g>`;
    s += `<text class="bar-label" x="${x}" y="${H - 3}" text-anchor="middle">${g * 100}%</text>`;
  }
  rows.forEach((r, i) => {
    const y = 18 + i * rowH, h = 18, w = Math.max(2, r.retained * plotW);
    s += `<text class="bar-label" x="${padL - 12}" y="${y + h - 4}" text-anchor="end">${esc(r.label)}</text>`;
    s += `<rect x="${padL}" y="${y}" width="${w}" height="${h}" rx="4"
            fill="var(--series-1)" data-i="${i}" class="hv" style="cursor:default"/>`;
    s += `<text class="bar-value" x="${padL + w + 8}" y="${y + h - 4}">${pct(r.retained)}</text>`;
  });
  s += `</svg>`;
  const el = document.getElementById('chart-retained');
  el.innerHTML = s;
  el.querySelectorAll('.hv').forEach(n => {
    n.addEventListener('mousemove', ev => {
      const r = rows[+n.dataset.i];
      showTip(`<b>${esc(r.label)}</b><br>retains ${pct(r.retained)} uniform,
        ${pct(r.retained_weighted)} annotation-weighted<br>
        destroys ${r.bits_lost.toFixed(3)} of ${DATA.h_source.toFixed(3)} bits<br>
        ${r.values_used} distinct values used of ${r.targets} available<br>
        worst fan-in ${r.fan_in} classes on one value`, ev);
    });
    n.addEventListener('mouseleave', hideTip);
  });
})();

/* ---- failure-mode table ---- */
(function () {
  const c = DATA.channels;
  const head = `<thead><tr><th>channel</th><th class="num">target concepts</th>
    <th class="num">values actually used</th><th class="num">worst fan-in</th>
    <th class="num">undetermined classes</th><th class="num">out of scope</th>
    <th class="num">grounded in publisher's words</th></tr></thead>`;
  const body = c.map(r => `<tr><td>${esc(r.label)}</td><td class="num">${r.targets}</td>
    <td class="num">${r.values_used}</td><td class="num">${r.fan_in}</td>
    <td class="num">${r.undet} of 60</td><td class="num">${r.oos} of 60</td>
    <td class="num">${r.lexical} of ${r.rows} rows</td></tr>`).join('');
  document.getElementById('tbl-modes').innerHTML = head + `<tbody>${body}</tbody>`;
})();

/* ---- answerability matrix: status colour plus icon plus label, never colour alone ---- */
(function () {
  const cls = { 'yes': ['s-yes', '●', 'yes'],
                'partial: one group not recorded by this channel': ['s-part', '◐', 'partial'],
                'no: undetermined': ['s-undet', '▲', 'undetermined'],
                'no: collapsed': ['s-coll', '✕', 'collapsed'],
                'no: neither group recorded': ['s-oos', '–', 'not recorded'] };
  const head = `<thead><tr><th>question</th>${DATA.channels.map(c =>
    `<th>${esc(c.label)}</th>`).join('')}</tr></thead>`;
  const body = DATA.answerability.map((q, qi) => {
    const cells = DATA.channels.map(c => {
      const v = q.channels[c.key], k = cls[v] || ['s-oos', '?', v];
      return `<td><span class="pill ${k[0]}" data-q="${qi}" data-c="${c.key}">
        <i>${k[1]}</i>${k[2]}</span></td>`;
    }).join('');
    return `<tr><td>${esc(q.question)}</td>${cells}</tr>`;
  }).join('');
  const t = document.getElementById('tbl-answer');
  t.innerHTML = head + `<tbody>${body}</tbody>`;
  t.querySelectorAll('.pill[data-q]').forEach(n => {
    n.addEventListener('mousemove', ev => {
      const q = DATA.answerability[+n.dataset.q];
      showTip(`<b>${esc(q.question)}</b><br>${esc(q.rationale)}<br><br>
        <b>Group A:</b> ${esc(q.group_a.join(', '))}<br>
        <b>Group B:</b> ${esc(q.group_b.join(', '))}<br><br>
        verdict: ${esc(q.channels[n.dataset.c])}`, ev);
    });
    n.addEventListener('mouseleave', hideTip);
  });
})();

/* ---- interval bars ---- */
(function () {
  const lines = DATA.epr_report.lines.slice(0, 10);
  const maxV = Math.max(...lines.map(l => l.interval[1]));
  const W = 720, rowH = 40, padL = 168, padR = 118, H = lines.length * rowH + 26;
  const plotW = W - padL - padR;
  const sx = v => (v / maxV) * plotW;
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="pEPR return with uncertainty intervals">`;
  lines.forEach((l, i) => {
    const y = 16 + i * rowH, h = 18;
    const wc = Math.max(1, sx(l.certain));
    const wp = sx(l.possible_additional);
    s += `<text class="bar-label" x="${padL - 12}" y="${y + h - 4}" text-anchor="end">${esc(l.label)}</text>`;
    s += `<rect x="${padL}" y="${y}" width="${wc}" height="${h}" rx="4" fill="var(--series-1)"/>`;
    if (wp > 0) {
      /* 2px surface gap so the two fills never touch */
      s += `<rect x="${padL + wc + 2}" y="${y}" width="${Math.max(2, wp - 2)}" height="${h}" rx="4"
              fill="none" stroke="var(--series-2)" stroke-width="1.5" stroke-dasharray="4 3"/>`;
    }
    const lbl = wp > 0 ? `${l.interval[0].toLocaleString()} to ${l.interval[1].toLocaleString()}`
                       : l.interval[0].toLocaleString();
    s += `<text class="bar-value" x="${padL + wc + Math.max(wp, 0) + 8}" y="${y + h - 4}">${lbl}</text>`;
    s += `<rect x="${padL}" y="${y - 6}" width="${plotW}" height="${h + 12}" fill="transparent"
            class="iv" data-i="${i}" style="cursor:default"/>`;
  });
  s += `</svg>`;
  const el = document.getElementById('chart-interval');
  el.innerHTML = s;
  el.querySelectorAll('.iv').forEach(n => {
    n.addEventListener('mousemove', ev => {
      const l = lines[+n.dataset.i];
      const drivers = [...new Set(l.provenance.filter(p => p.determinacy === 'undetermined')
        .map(p => p.subject_label))];
      showTip(`<b>${esc(l.label)}</b><br>certain ${l.certain.toLocaleString()},
        possible additional ${l.possible_additional.toLocaleString()}<br>
        band is ${pct(l.width_as_share_of_total)} of the whole input<br>
        ${drivers.length ? '<br><b>undetermined drivers:</b> ' + esc(drivers.join(', ')) : ''}`, ev);
    });
    n.addEventListener('mouseleave', hideTip);
  });
  const r = DATA.epr_report;
  document.getElementById('interval-note').textContent =
    `${pct(r.share_not_representable)} of the input cannot be represented in this channel at all, ` +
    `and ${pct(r.share_in_undetermined_classes)} sits in classes that do not determine their own category. ` +
    `Composition is TACO annotation counts, not tonnages.`;
})();

/* ---- per-class table ---- */
(function () {
  const sel = document.getElementById('filter');
  const t = document.getElementById('tbl-classes');
  const count = document.getElementById('filter-count');
  const icon = { 'determined': '', 'undetermined': '▲ ', 'out-of-scope': '– ' };
  const klass = { 'determined': '', 'undetermined': 's-undet', 'out-of-scope': 's-oos' };

  function render() {
    const mode = sel.value;
    const rows = DATA.classes.filter(r => {
      const st = Object.values(r.channels);
      if (mode === 'undetermined') return st.some(c => c.state === 'undetermined');
      if (mode === 'out-of-scope') return st.some(c => c.state === 'out-of-scope');
      if (mode === 'lexical') return st.some(c => c.lexical);
      return true;
    });
    const head = `<thead><tr><th>perception class</th><th class="num">annotations</th>${
      DATA.channels.map(c => `<th>${esc(c.label)}</th>`).join('')}</tr></thead>`;
    const body = rows.map(r => {
      const cells = DATA.channels.map(c => {
        const v = r.channels[c.key];
        const txt = v.state === 'out-of-scope' ? 'not recorded'
          : v.values.join(' <span class="muted">or</span> ');
        const star = v.lexical ? ' <span class="muted" title="grounded in the publisher\'s own format list">✓</span>' : '';
        return `<td class="${klass[v.state]}">${icon[v.state]}${txt}${star}</td>`;
      }).join('');
      return `<tr><td>${esc(r.label)}</td><td class="num">${r.count.toLocaleString()}</td>${cells}</tr>`;
    }).join('');
    t.innerHTML = head + `<tbody>${body}</tbody>`;
    count.textContent = `${rows.length} of ${DATA.classes.length} classes. ▲ undetermined, ✓ grounded in the regulator's own words.`;
  }
  sel.addEventListener('change', render);
  render();
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
