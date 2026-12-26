# SPDX-License-Identifier: GPL-3.0-only
"""Render the self-contained pin compatibility explorer used for GitHub Pages."""
from __future__ import annotations

import json

import carrier_common as cc

MODULE_COLORS = {
    "raspberry-pi-cm4": "#f4a261",
    "raspberry-pi-cm5": "#e76f51",
    "radxa-cm5": "#4cc9f0",
    "radxa-cm5-lite": "#48b3d3",
    "radxa-cm3": "#9b8cff",
    "armsom-cm5": "#5dd39e",
    "libre-alta": "#ffd166",
    "libre-solitude": "#f7b267",
    "pine64-soquartz": "#c7a4ff",
}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="assets/agopennexus-favicon.svg">
<title>CM4 / CM5 Universal Carrier · Pin Matrix Explorer | AgOpenNexus</title>
<meta name="description" content="Pin-by-pin compatibility matrix for a universal dual 100-pin carrier supporting Raspberry Pi CM4/CM5, Radxa CM3/CM5, ArmSoM CM5, Libre Alta/Solitude and Pine64 SOQuartz.">
<style>
:root{--bg:#081a30;--bg2:#0c2443;--panel:#102d52;--panel2:#143761;--line:#264b78;--text:#eaf2fb;--muted:#9db4cd;--faint:#6f8aab;--accent:#4cc9f0;--orange:#ffb454;--red:#ff6b6b;--green:#5dd39e;--yellow:#ffd166;--radius:14px}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:radial-gradient(1200px 700px at 75% -10%,#173f70 0%,transparent 60%),linear-gradient(180deg,var(--bg) 0%,#071628 100%);color:var(--text);font-family:"Segoe UI",system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif;line-height:1.5;min-height:100vh}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
button,input,select{font:inherit;color:inherit}
.top{display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:1rem clamp(1rem,3vw,2.5rem);border-bottom:1px solid rgba(76,201,240,.16);background:rgba(8,26,48,.82);backdrop-filter:blur(10px);position:sticky;top:0;z-index:30}
.brand{display:flex;align-items:center;gap:.9rem;min-width:0}
.brand img{height:28px;width:auto;display:block}
.brand .divider{width:1px;height:26px;background:var(--line)}
.brand .tag{font-size:.78rem;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);white-space:nowrap}
.top nav{display:flex;gap:1rem;flex-wrap:wrap;justify-content:flex-end;font-size:.88rem}
.top nav a{color:var(--muted)}
.top nav a:hover{color:var(--text)}
main{max-width:1560px;margin:0 auto;padding:0 clamp(1rem,3vw,2.5rem) 4rem}
.hero{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(300px,.7fr);gap:2.2rem;align-items:end;padding:3rem 0 2rem}
.eyebrow{display:flex;gap:.5rem;flex-wrap:wrap;margin-bottom:1.1rem}
.pill{display:inline-flex;align-items:center;gap:.35rem;padding:.26rem .65rem;border:1px solid var(--line);border-radius:999px;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);background:rgba(16,45,82,.55)}
.pill.accent{border-color:rgba(76,201,240,.5);color:var(--accent)}
.pill.warn{border-color:rgba(255,107,107,.55);color:#ff9c9c}
h1{font-size:clamp(2.1rem,4.6vw,4rem);line-height:1.04;letter-spacing:-.03em;margin:0 0 1rem;font-weight:750}
h1 span{color:var(--accent)}
.lede{font-size:clamp(1rem,1.5vw,1.18rem);color:#c9d9eb;max-width:62ch;margin:0}
.stats{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem}
.stat{background:linear-gradient(160deg,rgba(20,55,97,.95),rgba(13,37,68,.95));border:1px solid var(--line);border-radius:var(--radius);padding:1rem 1.1rem}
.stat b{display:block;font-size:1.7rem;line-height:1.1;letter-spacing:-.02em}
.stat small{display:block;color:var(--muted);font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;margin-top:.35rem}
.callout{display:flex;gap:.9rem;align-items:flex-start;background:linear-gradient(120deg,rgba(255,107,107,.12),rgba(255,180,84,.06));border:1px solid rgba(255,107,107,.35);border-radius:var(--radius);padding:1rem 1.15rem;margin:0 0 1.6rem;color:#ffe2e2;font-size:.92rem}
.callout strong{color:#fff}
.callout svg{flex:0 0 auto;margin-top:.15rem}
.controls{position:sticky;top:66px;z-index:20;background:rgba(8,26,48,.92);backdrop-filter:blur(10px);border:1px solid var(--line);border-radius:var(--radius);padding:.85rem;margin-bottom:1rem;display:flex;flex-wrap:wrap;gap:.65rem;align-items:center;box-shadow:0 14px 40px rgba(0,0,0,.25)}
.controls input[type=search]{flex:1 1 260px;min-width:220px;background:#0a203b;border:1px solid var(--line);border-radius:10px;padding:.62rem .8rem;outline:none}
.controls input[type=search]:focus{border-color:var(--accent);box-shadow:0 0 0 3px rgba(76,201,240,.15)}
.controls select{background:#0a203b;border:1px solid var(--line);border-radius:10px;padding:.62rem .7rem}
.controls label.check{display:flex;align-items:center;gap:.45rem;font-size:.86rem;color:var(--muted);padding:.35rem .45rem;cursor:pointer;user-select:none}
.controls label.check input{accent-color:var(--accent);width:16px;height:16px}
.count{margin-left:auto;color:var(--muted);font-size:.82rem;white-space:nowrap}
.table-wrap{border:1px solid var(--line);border-radius:var(--radius);overflow:auto;background:rgba(9,29,54,.78);max-height:76vh}
table.matrix{border-collapse:separate;border-spacing:0;width:100%;min-width:1750px;font-size:.78rem}
table.matrix thead th{position:sticky;top:0;z-index:5;background:#0d2949;color:#cfe0f2;text-align:left;font-size:.7rem;letter-spacing:.07em;text-transform:uppercase;padding:.7rem .6rem;border-bottom:1px solid var(--line);white-space:nowrap}
table.matrix thead th.mod{border-left:3px solid var(--mc,#4cc9f0)}
table.matrix tbody tr{cursor:pointer;transition:background .12s}
table.matrix tbody tr:hover{background:rgba(76,201,240,.07)}
table.matrix tbody tr.sel{background:rgba(76,201,240,.13);box-shadow:inset 3px 0 0 var(--accent)}
table.matrix tbody tr.sev-critical{box-shadow:inset 3px 0 0 var(--red)}
table.matrix tbody tr.sev-high{box-shadow:inset 3px 0 0 var(--orange)}
table.matrix tbody tr.sev-medium{box-shadow:inset 3px 0 0 var(--yellow)}
table.matrix td{padding:.55rem .6rem;border-bottom:1px solid rgba(38,75,120,.55);vertical-align:top}
table.matrix td.pin{font-variant-numeric:tabular-nums;font-weight:700;color:#fff;white-space:nowrap}
table.matrix td.pin small{display:block;font-weight:400;color:var(--faint);font-size:.66rem}
table.matrix td.carrier{white-space:normal;min-width:160px;max-width:220px}
.net{font-family:ui-monospace,Consolas,monospace;font-size:.72rem;color:#b9e8ff;word-break:break-all}
.blockname{color:var(--muted);font-size:.68rem;display:block;margin-top:.15rem}
.badge{display:inline-flex;align-items:center;border-radius:999px;padding:.12rem .46rem;font-size:.64rem;letter-spacing:.03em;white-space:nowrap;border:1px solid transparent;line-height:1.35}
.baseline{background:rgba(93,211,158,.13);color:#8ce7bd;border-color:rgba(93,211,158,.3)}
.optional{background:rgba(76,201,240,.12);color:#8fdcf5;border-color:rgba(76,201,240,.3)}
.profile{background:rgba(255,180,84,.13);color:#ffc978;border-color:rgba(255,180,84,.32)}
.dnc{background:rgba(157,180,205,.1);color:#a9bdd3;border-color:rgba(157,180,205,.22)}
.sev{font-weight:700}
.sev-critical{color:#ff9c9c}.sev-high{color:#ffc978}.sev-medium{color:#ffe39a}.sev-low{color:#a9bdd3}.sev-none{color:var(--faint)}
td.mod{border-left:1px solid rgba(38,75,120,.45);min-width:126px;max-width:158px}
td.mod .sig{display:block;font-weight:650;color:#f3f8ff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:145px}
td.mod .meta{display:flex;gap:.3rem;align-items:center;margin-top:.22rem;color:var(--faint);font-size:.65rem;white-space:nowrap}
.kind{display:inline-block;border-radius:4px;padding:.04rem .28rem;background:rgba(38,75,120,.55);color:#bfd4e9;font-size:.62rem;font-family:ui-monospace,Consolas,monospace}
td.mod.is-gnd .sig{color:#a8bdd4;font-weight:500}
td.mod.is-nc .sig{color:#6f8aab;font-weight:400}
.empty{padding:2.5rem 1rem;text-align:center;color:var(--muted)}
.section-head{display:flex;align-items:flex-end;justify-content:space-between;gap:1rem;margin:3rem 0 1rem;flex-wrap:wrap}
.section-head h2{font-size:clamp(1.5rem,2.6vw,2.1rem);margin:0;letter-spacing:-.02em}
.section-head p{margin:.35rem 0 0;color:var(--muted);max-width:78ch}
.conflict-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:.9rem}
.conflict{background:rgba(13,41,73,.86);border:1px solid var(--line);border-radius:var(--radius);padding:1rem 1.05rem;cursor:pointer;transition:transform .12s,border-color .12s}
.conflict:hover{transform:translateY(-2px);border-color:rgba(76,201,240,.55)}
.conflict .cid{font-family:ui-monospace,Consolas,monospace;font-size:.72rem;color:var(--muted)}
.conflict h3{font-size:.98rem;line-height:1.3;margin:.35rem 0 .45rem}
.conflict p{margin:0;color:#c4d6e9;font-size:.82rem}
.conflict .rule{margin-top:.65rem;padding-top:.65rem;border-top:1px dashed rgba(38,75,120,.7);color:#dce9f7;font-size:.78rem}
.conflict .pinchips{display:flex;gap:.3rem;flex-wrap:wrap;margin-top:.65rem}
.pinchip{border:1px solid var(--line);border-radius:6px;padding:.05rem .35rem;font-size:.68rem;color:#b9e8ff;background:rgba(8,26,48,.6);cursor:pointer;font-family:ui-monospace,Consolas,monospace}
.pinchip:hover{border-color:var(--accent)}
.notes-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:.9rem;margin-top:1rem}
.note-card{background:rgba(13,41,73,.6);border:1px solid var(--line);border-radius:var(--radius);padding:1rem 1.05rem}
.note-card h3{margin:.1rem 0 .4rem;font-size:.95rem}
.note-card p{margin:0;color:var(--muted);font-size:.84rem}
footer{border-top:1px solid var(--line);margin-top:3rem;padding:1.4rem clamp(1rem,3vw,2.5rem);color:var(--muted);font-size:.8rem;display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap}
.drawer-overlay{position:fixed;inset:0;background:rgba(3,12,24,.6);backdrop-filter:blur(2px);opacity:0;pointer-events:none;transition:opacity .18s;z-index:40}
.drawer{position:fixed;top:0;right:0;height:100vh;width:min(580px,100vw);background:linear-gradient(180deg,#0d2949,#0a203b);border-left:1px solid var(--line);box-shadow:-25px 0 60px rgba(0,0,0,.45);transform:translateX(102%);transition:transform .22s ease;z-index:50;display:flex;flex-direction:column}
body.drawer-open .drawer{transform:translateX(0)}
body.drawer-open .drawer-overlay{opacity:1;pointer-events:auto}
.drawer header{display:flex;align-items:flex-start;justify-content:space-between;gap:1rem;padding:1.15rem 1.25rem;border-bottom:1px solid var(--line);background:rgba(8,26,48,.65)}
.drawer header h2{margin:.1rem 0 .25rem;font-size:1.45rem;letter-spacing:-.02em}
.drawer header .sub{color:var(--muted);font-size:.82rem}
.close{background:transparent;border:1px solid var(--line);border-radius:9px;width:36px;height:36px;cursor:pointer;font-size:1.15rem;line-height:1;color:var(--muted);flex:0 0 auto}
.close:hover{border-color:var(--accent);color:#fff}
.drawer .body{overflow:auto;padding:1.1rem 1.25rem 2rem}
.drawer .kv{display:grid;grid-template-columns:110px 1fr;gap:.35rem .7rem;font-size:.82rem;margin-bottom:.2rem}
.drawer .kv dt{color:var(--faint)}
.drawer .kv dd{margin:0;color:#dce9f7}
.treatment-box{background:rgba(76,201,240,.08);border:1px solid rgba(76,201,240,.28);border-radius:12px;padding:.85rem .95rem;margin:.9rem 0;font-size:.86rem;color:#d8effb}
.treatment-box strong{display:block;color:var(--accent);font-size:.7rem;letter-spacing:.1em;text-transform:uppercase;margin-bottom:.3rem}
.note-box{background:rgba(255,180,84,.07);border:1px solid rgba(255,180,84,.25);border-radius:12px;padding:.8rem .95rem;margin:.7rem 0;font-size:.83rem;color:#ffe2b8}
.drawer h3.sec{font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;color:var(--faint);margin:1.3rem 0 .6rem}
.mcard{border:1px solid var(--line);border-left:3px solid var(--mc,#4cc9f0);border-radius:11px;background:rgba(8,26,48,.5);padding:.75rem .85rem;margin-bottom:.55rem}
.mcard .mhead{display:flex;align-items:center;justify-content:space-between;gap:.5rem;flex-wrap:wrap;margin-bottom:.3rem}
.mcard .mname{font-weight:700;font-size:.86rem}
.mcard .msig{font-family:ui-monospace,Consolas,monospace;color:#d9f1ff;font-size:.8rem;word-break:break-word}
.mcard dl{display:grid;grid-template-columns:88px 1fr;gap:.18rem .55rem;margin:.5rem 0 0;font-size:.77rem}
.mcard dt{color:var(--faint)}
.mcard dd{margin:0;color:#cbdcf0;word-break:break-word}
.cbox{border:1px solid rgba(255,107,107,.35);background:rgba(255,107,107,.07);border-radius:11px;padding:.75rem .85rem;margin-bottom:.55rem}
.cbox.high{border-color:rgba(255,180,84,.4);background:rgba(255,180,84,.07)}
.cbox.medium{border-color:rgba(255,209,102,.35);background:rgba(255,209,102,.06)}
.cbox .ct{font-weight:700;font-size:.86rem;margin:.2rem 0 .25rem}
.cbox p{margin:.25rem 0 0;font-size:.79rem;color:#dbe7f5}
.cbox p b{color:#fff}
@media(max-width:900px){.hero{grid-template-columns:1fr;gap:1.4rem;padding-top:2rem}.top{position:static}.controls{top:0}.top .tag{display:none}}
@media print{.controls,.top nav,.drawer,.drawer-overlay,.conflict{display:none}body{background:#fff;color:#000}.table-wrap{max-height:none}}
</style>
</head>
<body>
<header class="top">
  <div class="brand">
    <img src="assets/agopennexus-wordmark.svg" alt="AgOpenNexus">
    <span class="divider"></span>
    <span class="tag">Open hardware · Rev A matrix</span>
  </div>
  <nav aria-label="Primary">
    <a href="index.html">3D viewer</a>
    <a href="#matrix">Matrix</a>
    <a href="#conflicts">Conflicts</a>
    <a href="https://github.com/NexusCommons/CM4-CM5-Universal-Carrier">GitHub</a>
    <a href="https://github.com/NexusCommons/CM4-CM5-Universal-Carrier/blob/main/matrix/summary.md">Summary</a>
  </nav>
</header>
<main>
  <section class="hero">
    <div>
      <div class="eyebrow">
        <span class="pill accent">Dual 100-pin interface</span>
        <span class="pill">Matrix-first</span>
        <span class="pill warn">No fab files yet</span>
      </div>
      <h1>Nine modules. <span>One pin matrix.</span></h1>
      <p class="lede">Every pin of the dual 100-pin CM4/CM5 interface, transcribed from vendor pinouts for nine ARM64 compute modules and resolved against one carrier contract. Search any pin for its per-module function, carrier treatment, boot notes and conflicts.</p>
    </div>
    <div class="stats" aria-label="Matrix statistics">
      <div class="stat"><b>200</b><small>pins per module</small></div>
      <div class="stat"><b>9</b><small>candidate modules</small></div>
      <div class="stat"><b>1,800</b><small>pin assignments</small></div>
      <div class="stat"><b>__CONFLICTS__</b><small>curated conflicts</small></div>
    </div>
  </section>

  <div class="callout" role="note">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#ff9c9c" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 9v4"/><path d="M12 17h.01"/><path d="M10.3 3.9 2.4 17.5A2 2 0 0 0 4.1 20.5h15.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/></svg>
    <div><strong>Read this first:</strong> the carrier is an architecture baseline (<code>rev-a-seed</code>), not a fabricated board. Pin 167 is <strong>not ground</strong> (Libre GPIOX_9). Pin 76 is Pi CM5 RTC battery, not SD detect. Pin 106 must never see 5&nbsp;V on ArmSoM CM5. Optional J3 is DNP by default, Radxa-only, and must never route 5&nbsp;V to J3 pins 94/96/98. <a href="#conflicts">See all conflicts</a>.</div>
  </div>

  <section id="matrix" aria-labelledby="matrix-title">
    <div class="section-head">
      <div>
        <h2 id="matrix-title">Pin matrix</h2>
        <p>Click any row for carrier treatment, source notes and each module's alternate functions and boot behavior. Connector A = pins 1–100, connector B = pins 101–200.</p>
      </div>
    </div>
    <div class="controls">
      <input id="q" type="search" placeholder="Search pin, signal, net, block, note, conflict…" aria-label="Search matrix">
      <select id="pop" aria-label="Filter by carrier population">
        <option value="all">All population</option>
        <option value="baseline">Baseline</option>
        <option value="optional">Optional (DNP)</option>
        <option value="profile">Profile selector</option>
        <option value="dnc">Not fitted (DNC)</option>
      </select>
      <select id="div" aria-label="Filter by divergence">
        <option value="all">All divergence</option>
        <option value="conflict">Curated conflicts only</option>
        <option value="high">High + critical</option>
        <option value="medium">Medium or higher</option>
        <option value="low">Low only</option>
        <option value="none">No divergence</option>
      </select>
      <label class="check"><input id="used" type="checkbox"> Baseline pins only</label>
      <span class="count" id="count" aria-live="polite"></span>
    </div>
    <div class="table-wrap">
      <table class="matrix" id="table">
        <thead><tr id="head"></tr></thead>
        <tbody id="rows"></tbody>
      </table>
      <div class="empty" id="empty" hidden>No pins match these filters.</div>
    </div>
  </section>

  <section id="conflicts" aria-labelledby="conflicts-title">
    <div class="section-head">
      <div>
        <h2 id="conflicts-title">Conflict register</h2>
        <p>Curated hazards from the matrix. “Critical” means a plausible path to module damage or an unbootable board; each has a carrier rule that removes the conflict by design or sends it to bench verification.</p>
      </div>
    </div>
    <div class="conflict-grid" id="conflictGrid"></div>
  </section>

  <section aria-labelledby="basis-title">
    <div class="section-head">
      <div>
        <h2 id="basis-title">How the baseline was derived</h2>
        <p>The carrier only commits to functions that are electrically common or can be isolated with a documented jumper. Everything else is deliberately left unconnected.</p>
      </div>
    </div>
    <div class="notes-grid">
      <div class="note-card"><h3>Baseline I/O</h3><p>Gigabit Ethernet (pins 3–12), HDMI 0 (151/153/170–190/199/200), USB 2.0 OTG host (101/103/105), microSD 4-bit (57/61–63/67/69/75) and M.2 PCIe x1 NVMe (102/109/110/112/116/118/122/124).</p></div>
      <div class="note-card"><h3>Power without back-feed</h3><p>One 12&nbsp;V input, a dedicated VSYS_CM buck (5.0&nbsp;V or 4.0&nbsp;V profile), carrier 5&nbsp;V/3.3&nbsp;V rails, and load switches gated by the module's own 3.3&nbsp;V output. Module 3.3&nbsp;V/1.8&nbsp;V outputs are sense/reference only.</p></div>
      <div class="note-card"><h3>Profile jumpers, not firmware trust</h3><p>VSEL (OFF/5V0/4V0), RADXA_5V_HDMI, SD_DET_VBAT, VREF_SEL, BOOT_RECOVERY, EEPROM_WP and USB2_ROLE are physical selections made when a module is installed.</p></div>
      <div class="note-card"><h3>Deliberately excluded</h3><p>Second HDMI, MIPI DSI, eDP, raw 40-pin GPIO, HAT EEPROM, USB-C PD, analog/I2S audio, fan tachometer and pin 19 fan PWM. They are not portable across these nine modules.</p></div>
      <div class="note-card"><h3>Optional / DNP</h3><p>An optional third 100-pin socket J3 with one USB 3.0 host port (Radxa CM3/CM5/Lite only; never 5&nbsp;V on J3 94/96/98), a CM5-only USB 3.0 host port on pins 111/128/130/134/136/140/142, DNP USB-C device option, Ethernet LEDs, debug UART links and an auxiliary I2C header. None load the baseline.</p></div>
      <div class="note-card"><h3>Evidence policy</h3><p>Signal assignments and alternate functions come from vendor pin tables. Voltages and directions are transcribed where the vendor states them and otherwise derived from the interface class; “verify” items are tracked in the repository's verification plan.</p></div>
    </div>
  </section>
</main>

<div class="drawer-overlay" id="overlay"></div>
<aside class="drawer" id="drawer" aria-hidden="true" aria-label="Pin details">
  <header>
    <div>
      <div class="sub" id="dsub"></div>
      <h2 id="dtitle"></h2>
    </div>
    <button class="close" id="dclose" aria-label="Close details">×</button>
  </header>
  <div class="body" id="dbody"></div>
</aside>

<footer>
  <span>Generated by <code>tools/build_matrix.py</code> · __REVISION__ · data updated 2026-12-23</span>
  <span>Supported by <a href="https://fortneymfg.com">FortneyMFG</a></span>
  <span>Hardware CERN-OHL-S-2.0 · tools GPL-3.0-only · docs CC-BY-SA-4.0 · Fortney Manufacturing LLC</span>
</footer>

<script id="data" type="application/json">__DATA_JSON__</script>
<script>
(function(){
  const DATA = JSON.parse(document.getElementById('data').textContent);
  const MODULES = DATA.module_order;
  const SHORT = {}; DATA.modules.forEach(m => SHORT[m.id] = m.short_name);
  const COLORS = __COLORS__;
  const SEV_ORDER = {none:0, low:1, medium:2, high:3, critical:4};
  const state = {q:'', pop:'all', div:'all', used:false, selected:null};
  const $ = s => document.querySelector(s);
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const confById = {}; DATA.conflicts.forEach(c => confById[c.id] = c);

  // header
  const head = $('#head');
  head.innerHTML = '<th>Pin</th><th>Carrier net / block</th><th>Status</th><th>Divergence</th>' +
    MODULES.map(m => `<th class="mod" style="--mc:${COLORS[m]}" title="${esc(SHORT[m])} · ${esc(DATA.modules.find(x=>x.id===m).soc)}">${esc(SHORT[m])}</th>`).join('');

  function sortVal(p){ return SEV_ORDER[p.conflict_ids.length ? p.conflict_severity : p.divergence] || 0; }

  function match(p){
    if(state.pop !== 'all' && p.status !== state.pop) return false;
    if(state.used && p.status !== 'baseline') return false;
    if(state.div === 'conflict' && !p.conflict_ids.length) return false;
    if(state.div === 'high' && sortVal(p) < 3) return false;
    if(state.div === 'medium' && sortVal(p) < 2) return false;
    if(state.div === 'low' && p.divergence !== 'low') return false;
    if(state.div === 'none' && p.divergence !== 'none') return false;
    if(state.q){
      const hay = [p.pin, p.carrier_net, p.block, p.block_name, p.treatment, p.note, ...p.conflict_ids,
        ...MODULES.flatMap(m => { const x = p.modules[m]; return [x.signal, x.soc_signal, x.kind, x.voltage_v, x.direction, x.boot_function, x.reset_state, x.notes, ...x.alt_functions]; })].join(' ').toLowerCase();
      if(!hay.includes(state.q)) return false;
    }
    return true;
  }

  function badge(p){
    if(p.conflict_ids.length) return `<span class="badge conflict sev-${p.conflict_severity}" style="border-color:currentColor;background:rgba(255,107,107,.08)">${esc(p.conflict_severity)} conflict</span>`;
    const cls = p.status === 'baseline' ? 'baseline' : p.status === 'optional' ? 'optional' : p.status === 'profile' ? 'profile' : 'dnc';
    return `<span class="badge ${cls}">${esc(p.compatibility === 'universal' ? 'universal' : p.population)}</span>`;
  }

  function rowHTML(p){
    const sev = p.conflict_ids.length ? p.conflict_severity : (p.divergence === 'high' ? 'high' : '');
    const mods = MODULES.map(m => {
      const x = p.modules[m], lower = x.signal.toLowerCase();
      const cls = lower === 'gnd' ? 'is-gnd' : (lower === 'nc' || lower === 'reserved' ? 'is-nc' : '');
      return `<td class="mod ${cls}" style="--mc:${COLORS[m]}"><span class="sig" title="${esc(x.signal)}">${esc(x.signal)}</span><span class="meta"><span class="kind">${esc(x.kind)}</span>${esc(x.voltage_v)}</span></td>`;
    }).join('');
    return `<tr data-pin="${p.pin}" class="sev-${esc(sev)} ${state.selected === p.pin ? 'sel' : ''}">
      <td class="pin">${p.pin}<small>${p.connector}</small></td>
      <td class="carrier"><span class="net">${esc(p.carrier_net)}</span><span class="blockname">${esc(p.block)} · ${esc(p.block_name)}</span></td>
      <td>${badge(p)}</td>
      <td><span class="sev sev-${esc(p.divergence)}">${esc(p.divergence)}</span></td>${mods}</tr>`;
  }

  function render(){
    const list = DATA.pins.filter(match);
    $('#rows').innerHTML = list.map(rowHTML).join('');
    $('#empty').hidden = list.length > 0;
    $('#count').textContent = `${list.length} of ${DATA.pins.length} pins · ${list.length * MODULES.length} assignments`;
  }

  function detailHTML(p){
    const conflictHTML = p.conflict_ids.length ? `<h3 class="sec">Conflicts on this pin</h3>` + p.conflict_ids.map(id => {
      const c = confById[id];
      return `<div class="cbox ${esc(c.severity)}"><div class="cid">${esc(c.id)} · <span class="sev sev-${esc(c.severity)}">${esc(c.severity)}</span></div><div class="ct">${esc(c.title)}</div><p><b>Hazard:</b> ${esc(c.hazard)}</p><p><b>Carrier rule:</b> ${esc(c.carrier_rule)}</p></div>`;
    }).join('') : '';
    const cards = MODULES.map(m => {
      const x = p.modules[m];
      const rows = [];
      if(x.soc_signal && x.soc_signal !== x.signal) rows.push(['SoC signal', x.soc_signal]);
      rows.push(['Kind', x.kind]);
      rows.push(['Voltage', x.voltage_v]);
      rows.push(['Direction', x.direction]);
      if(x.alt_functions.length) rows.push(['Alternates', x.alt_functions.join(' · ')]);
      if(x.boot_function) rows.push(['Boot / strap', x.boot_function]);
      if(x.reset_state) rows.push(['Reset state', x.reset_state]);
      if(x.notes) rows.push(['Notes', x.notes]);
      rows.push(['Source', x.source]);
      return `<div class="mcard" style="--mc:${COLORS[m]}"><div class="mhead"><span class="mname">${esc(SHORT[m])}</span><span class="kind">${esc(x.kind)}</span></div><div class="msig">${esc(x.signal)}</div><dl>${rows.map(r => `<dt>${esc(r[0])}</dt><dd>${esc(r[1])}</dd>`).join('')}</dl></div>`;
    }).join('');
    return `<dl class="kv">
        <dt>Carrier block</dt><dd>${esc(p.block)} · ${esc(p.block_name)}</dd>
        <dt>Carrier net</dt><dd class="net">${esc(p.carrier_net)}</dd>
        <dt>Population</dt><dd>${esc(p.population)}</dd>
        <dt>Compatibility</dt><dd>${esc(p.compatibility)}</dd>
        <dt>Divergence</dt><dd><span class="sev sev-${esc(p.divergence)}">${esc(p.divergence)}</span></dd>
        <dt>Connector</dt><dd>${p.connector} (${p.pin <= 100 ? 'pins 1–100' : 'pins 101–200'})</dd>
      </dl>
      ${p.treatment ? `<div class="treatment-box"><strong>Carrier treatment</strong>${esc(p.treatment)}</div>` : ''}
      ${p.note ? `<div class="note-box">${esc(p.note)}</div>` : ''}
      ${conflictHTML}
      <h3 class="sec">Per-module assignments</h3>${cards}`;
  }

  function openPin(pin){
    const p = DATA.pins.find(x => x.pin === pin); if(!p) return;
    state.selected = pin;
    $('#dsub').textContent = `Pin ${p.pin} · Connector ${p.connector} · ${p.block}`;
    $('#dtitle').textContent = p.carrier_net === 'NC' ? 'Do not connect' : p.carrier_net;
    $('#dbody').innerHTML = detailHTML(p);
    document.body.classList.add('drawer-open');
    $('#drawer').setAttribute('aria-hidden','false');
    $('#drawer .body').scrollTop = 0;
    render();
    try{ history.replaceState(null, '', '#pin-' + pin); }catch(e){}
  }
  function closeDrawer(){
    state.selected = null;
    document.body.classList.remove('drawer-open');
    $('#drawer').setAttribute('aria-hidden','true');
    if(location.hash.startsWith('#pin-')){ try{ history.replaceState(null, '', location.pathname + location.search); }catch(e){} }
    render();
  }

  $('#rows').addEventListener('click', e => { const tr = e.target.closest('tr[data-pin]'); if(tr) openPin(Number(tr.dataset.pin)); });
  $('#dclose').addEventListener('click', closeDrawer);
  $('#overlay').addEventListener('click', closeDrawer);
  document.addEventListener('keydown', e => { if(e.key === 'Escape' && document.body.classList.contains('drawer-open')) closeDrawer(); });
  $('#q').addEventListener('input', e => { state.q = e.target.value.trim().toLowerCase(); render(); });
  $('#pop').addEventListener('change', e => { state.pop = e.target.value; render(); });
  $('#div').addEventListener('change', e => { state.div = e.target.value; render(); });
  $('#used').addEventListener('change', e => { state.used = e.target.checked; render(); });

  // Conflict cards
  const cg = $('#conflictGrid');
  cg.innerHTML = DATA.conflicts.slice().sort((a,b) => (SEV_ORDER[b.severity]-SEV_ORDER[a.severity]) || a.id.localeCompare(b.id)).map(c =>
    `<article class="conflict" data-pin="${c.pins.length ? c.pins[0] : ''}">
      <div class="cid">${esc(c.id)} · <span class="sev sev-${esc(c.severity)}">${esc(c.severity)}</span> · ${esc(c.status || '')}</div>
      <h3>${esc(c.title)}</h3>
      <p>${esc(c.hazard)}</p>
      <div class="rule"><b>Carrier rule:</b> ${esc(c.carrier_rule)}</div>
      <div class="pinchips">${c.pins.map(p => `<span class="pinchip" data-jump="${p}">pin ${p}</span>`).join('')}${(c.third_connector_pins || []).map(p => `<span class="pinchip" title="Radxa third connector J1, not part of the dual 200-pin interface">J1-${p}</span>`).join('')}</div>
    </article>`).join('');
  cg.addEventListener('click', e => {
    const jump = e.target.closest('[data-jump]');
    if(jump){ e.stopPropagation(); openPin(Number(jump.dataset.jump)); return; }
    const card = e.target.closest('.conflict'); if(card && card.dataset.pin) openPin(Number(card.dataset.pin));
  });

  render();
  const m = /^#pin-(\d+)$/.exec(location.hash);
  if(m) openPin(Number(m[1]));
})();
</script>
</body>
</html>
"""


def generate(model) -> str:
    payload = {
        "module_order": model["module_order"],
        "modules": [
            {"id": m["id"], "name": m["name"], "short_name": m["short_name"], "soc": m["soc"]}
            for m in model["modules"]
        ],
        "conflicts": [
            {k: c[k] for k in ("id", "severity", "title", "pins", "third_connector_pins", "hazard", "carrier_rule", "status") if k in c}
            for c in model["conflicts"]
        ],
        "pins": model["pins"],
    }
    data_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (TEMPLATE
            .replace("__CONFLICTS__", str(len(model["conflicts"])))
            .replace("__REVISION__", str(model["revision"]))
            .replace("__COLORS__", json.dumps(MODULE_COLORS))
            .replace("__DATA_JSON__", data_json))
    return html
