#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Build the CM4/CM5 Universal Carrier compatibility matrix and derived artefacts.

Usage:
    python tools/build_matrix.py            # regenerate all derived files
    python tools/build_matrix.py --check    # validate + verify generated files are current
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carrier_common as cc  # noqa: E402

ROOT = cc.ROOT
MATRIX = ROOT / "matrix"
BY_PIN = MATRIX / "by-pin"
NETLIST = ROOT / "hardware" / "netlist"
REPORTS = ROOT / "reports"

WIDE_COLS = ["pin", "connector", "carrier_block", "carrier_net", "population", "compatibility",
             "divergence", "conflict_ids", "conflict_severity", "treatment"]
MOD_COLS = ["signal", "kind", "voltage_v", "direction"]
LONG_COLS = ["pin", "connector", "module", "module_key", "signal", "soc_signal", "kind",
             "voltage_v", "direction", "alt_functions", "boot_function", "reset_state", "notes",
             "source", "carrier_block", "carrier_net", "population", "compatibility",
             "divergence", "conflict_ids", "conflict_severity"]
NET_COLS = ["pin", "connector", "carrier_net", "carrier_block", "population"]


def md_escape(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def trunc(text: str, n: int) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def csv_text(cols, rows) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(cols)
    for r in rows:
        w.writerow([r.get(c, "") for c in cols])
    return buf.getvalue()


def generate(model) -> dict[str, str]:
    modules = model["modules"]
    mod_by_id = {m["id"]: m for m in modules}
    pins = model["pins"]
    contract = model["contract"]
    conflicts = model["conflicts"]
    summary = cc.summarize(model)
    out: dict[str, str] = {}

    # ---- JSON matrix ------------------------------------------------------
    out["matrix/pin-compatibility.json"] = json.dumps(
        {k: v for k, v in model.items() if k not in {"sources", "errors", "warnings"}}, indent=1)
    out["matrix/summary.json"] = json.dumps(
        {**summary, "revision": model["revision"], "errors": model["errors"], "warnings": model["warnings"]},
        indent=1)

    # ---- wide CSV ---------------------------------------------------------
    wide_rows = []
    for p in pins:
        row = {
            "pin": p["pin"], "connector": p["connector"], "carrier_block": p["block"],
            "carrier_net": p["carrier_net"], "population": p["population"],
            "compatibility": p["compatibility"], "divergence": p["divergence"],
            "conflict_ids": ";".join(p["conflict_ids"]), "conflict_severity": p["conflict_severity"],
            "treatment": p["treatment"],
        }
        for mid in cc.MODULE_ORDER:
            mp = p["modules"][mid]
            key = cc.MODULE_KEY[mid]
            row[f"{key}_signal"] = mp["signal"]
            row[f"{key}_kind"] = mp["kind"]
            row[f"{key}_voltage"] = mp["voltage_v"]
            row[f"{key}_direction"] = mp["direction"]
        wide_rows.append(row)
    wide_cols = WIDE_COLS + [f"{cc.MODULE_KEY[m]}_{c}" for m in cc.MODULE_ORDER for c in MOD_COLS]
    out["matrix/pin-compatibility.csv"] = csv_text(wide_cols, wide_rows)

    # ---- long CSV ---------------------------------------------------------
    long_rows = []
    for p in pins:
        for mid in cc.MODULE_ORDER:
            mp = p["modules"][mid]
            long_rows.append({
                "pin": p["pin"], "connector": p["connector"], "module": mod_by_id[mid]["name"],
                "module_key": cc.MODULE_KEY[mid], "signal": mp["signal"], "soc_signal": mp["soc_signal"],
                "kind": mp["kind"], "voltage_v": mp["voltage_v"], "direction": mp["direction"],
                "alt_functions": "; ".join(mp["alt_functions"]), "boot_function": mp["boot_function"],
                "reset_state": mp["reset_state"], "notes": mp["notes"], "source": mp["source"],
                "carrier_block": p["block"], "carrier_net": p["carrier_net"],
                "population": p["population"], "compatibility": p["compatibility"],
                "divergence": p["divergence"], "conflict_ids": ";".join(p["conflict_ids"]),
                "conflict_severity": p["conflict_severity"],
            })
    out["matrix/pin-compatibility-long.csv"] = csv_text(LONG_COLS, long_rows)

    # ---- tabular registers ------------------------------------------------
    conflict_rows = []
    for c in conflicts:
        conflict_rows.append({
            "id": c["id"], "severity": c["severity"], "status": c.get("status", ""),
            "pins": ";".join(str(p) for p in c["pins"]), "third_connector_pins": ";".join(str(p) for p in c.get("third_connector_pins", [])),
            "modules": ";".join(c["modules"]),
            "title": c["title"], "hazard": c["hazard"], "carrier_rule": c["carrier_rule"],
            "sources": ";".join(c.get("sources", [])),
        })
    out["matrix/conflicts.csv"] = csv_text(
        ["id", "severity", "status", "pins", "third_connector_pins", "modules", "title", "hazard", "carrier_rule", "sources"],
        conflict_rows)

    module_rows = []
    for m in modules:
        p = m["power"]
        module_rows.append({
            "id": m["id"], "short_name": m["short_name"], "name": m["name"], "vendor": m["vendor"],
            "soc": m["soc"], "cpu": m["cpu"], "gpu": m.get("gpu") or "", "npu": m.get("npu") or "",
            "arch": m["arch"], "connectors": m["connectors"], "third_connector": str(m["third_connector"]).lower(),
            "recommended_v": p["recommended_v"], "min_v": "" if p["min_v"] is None else p["min_v"],
            "max_v": "" if p["max_v"] is None else p["max_v"], "budget_a": p["budget_a"],
            "profile": p.get("profile", ""), "pinout_revision": m["pinout_revision"], "status": m["status"],
            "sources": ";".join(m.get("sources", [])),
        })
    out["matrix/modules.csv"] = csv_text(
        ["id", "short_name", "name", "vendor", "soc", "cpu", "gpu", "npu", "arch", "connectors",
         "third_connector", "recommended_v", "min_v", "max_v", "budget_a", "profile",
         "pinout_revision", "status", "sources"], module_rows)

    # ---- one-page module quick cards -------------------------------------
    profile_dir = ROOT / "software" / "profiles"
    card_index = ["# Module Quick Cards", "",
                  "Generated from `data/pinout/`, `data/conflicts.yaml`, `data/modules.yaml` and `software/profiles/`. "
                  "Do not edit by hand.", "",
                  "| Module | SoC | Rail profile | Card | Source pinout | Capability profile |", "|---|---|---|---|---|---|"]
    for m in modules:
        mid = m["id"]
        card = f"{mid}.md"
        prof = json.loads((profile_dir / f"{mid}.json").read_text(encoding="utf-8"))
        card_index.append(
            f"| {md_escape(m['short_name'])} | {md_escape(m['soc'])} | {prof['rail_profile']} | "
            f"[{card}]({card}) | [`data/pinout/{mid}.csv`](../../data/pinout/{mid}.csv) | "
            f"[`software/profiles/{mid}.json`](../../software/profiles/{mid}.json) |")
        S = [f"# {m['name']}", "",
             f"**Vendor:** {m['vendor']} · **SoC:** {m['soc']} · **CPU:** {m['cpu']} · "
             f"**GPU:** {m.get('gpu') or '—'} · **NPU:** {m.get('npu') or '—'}", "",
             f"**Connectors:** {m['connectors']}"
             + (" (third connector not populated on carrier)" if m["third_connector"] else "")
             + f" · **Pinout revision:** {m['pinout_revision']} · **Status:** {m['status']}", "",
             f"**Carrier designators:** " + "; ".join(f"{k}: {v}" for k, v in m["connector_designators"].items()), ""]
        # Carrier profile
        p = m["power"]
        j = prof["jumpers"]
        S += ["## Carrier profile", "",
              "| Setting | Value |", "|---|---|",
              f"| Rail profile | `{prof['rail_profile']}` — {p['recommended_v']:.1f} V recommended"
              + (f", range {p['min_v']}–{p['max_v']} V" if p.get("min_v") is not None and p.get("max_v") is not None else "")
              + " |",
              f"| Module power pins | {', '.join(str(x) for x in p['rail_pins'])} (`{p['pin_name']}`) |",
              f"| Carrier rail budget | {p['budget_a']:.1f} A |",
              f"| `VSEL` | `{j['vsel']}` |",
              f"| `RADXA_5V_HDMI` (pin 106) | `{j['radxa_5v_hdmi']}` |",
              f"| `SD_DET_VBAT` (pin 76) | `{j['sd_det_vbat']}` |",
              f"| `VREF_SEL` (pin 78) | `{j.get('vref_sel', '3V3')}` — {md_escape(p.get('io_ref_note',''))} |",
              f"| `USB2_ROLE` | `{j.get('usb2_role', 'host')}` |",
              f"| `USB3_CM5` block | `{j.get('usb3_cm5', 'dnp')}` |", ""]
        if prof.get("notes"):
            S += ["Profile notes:", ""] + [f"- {n}" for n in prof["notes"]] + [""]
        # Feature status
        S += ["## Carrier features", "", "| Feature | Status |", "|---|---|"]
        for k, v in prof["features"].items():
            S.append(f"| `{k}` | {v} |")
        S += ["", "Status values: `yes` (wired, bench verification tracked separately), `optional` (DNP/assembly option), "
              "`verify` (bench-verify before claiming), `lite_only`, `no`.", ""]
        # Special pins: profile-controlled pins for every module, plus curated conflicts that name this module
        profile_pins = {p for b in contract["blocks"] if b["status"] == "profile" for p in b["pins"]}
        pin_conf = {}
        for p_rec in pins:
            relevant = [c for c in conflicts if p_rec["pin"] in c["pins"] and mid in c["modules"]]
            if relevant or p_rec["pin"] in profile_pins:
                pin_conf[p_rec["pin"]] = (p_rec, relevant)
        S += ["## Special pins and carrier rules", ""]
        if pin_conf:
            S += ["| Pin | Signal | Carrier net | Carrier rule / treatment | Conflicts |", "|---|---|---|---|---|"]
            for pin in sorted(pin_conf):
                p_rec, relevant = pin_conf[pin]
                mp = p_rec["modules"][mid]
                if p_rec["block"] != "DNC":
                    rule = p_rec["treatment"]
                elif relevant:
                    top = max(relevant, key=lambda c: cc.SEVERITY_ORDER[c["severity"]])
                    rule = top["carrier_rule"]
                else:
                    rule = p_rec["treatment"]
                cids = [c["id"] for c in relevant]
                S.append(f"| {pin} | `{md_escape(mp['signal'])}` | `{md_escape(p_rec['carrier_net'])}` | "
                         f"{md_escape(trunc(rule, 190))} | {', '.join(cids) or '—'} |")
        else:
            S.append("No profile or conflict pins target this module directly.")
        S.append("")
        # Boot/control pins
        boot_rows = [(p_rec, p_rec["modules"][mid]) for p_rec in pins
                     if p_rec["modules"][mid]["boot_function"]]
        S += ["## Boot, strap and control pins", ""]
        if boot_rows:
            S += ["| Pin | Signal | Boot / strap behavior | Reset / strap state |", "|---|---|---|---|"]
            for p_rec, mp in boot_rows:
                S.append(f"| {p_rec['pin']} | `{md_escape(mp['signal'])}` | {md_escape(mp['boot_function'])} | "
                         f"{md_escape(mp['reset_state'] or '—')} |")
        else:
            S.append("No boot-strap behavior is documented for this module in the reviewed source.")
        S += ["", "Blank or omitted pins are documented in the full matrix. Reset pulls for ordinary GPIOs are in "
              "[`matrix/pin-compatibility-long.csv`](../../matrix/pin-compatibility-long.csv).", ""]
        # Caveats
        if m.get("caveats"):
            S += ["## Module caveats", ""] + [f"- {c}" for c in m["caveats"]] + [""]
        # Sources
        S += ["## Sources", ""]
        for sid in m.get("sources", []):
            src = model["sources"].get(sid, {})
            S.append(f"- `{sid}` — [{src.get('title', sid)}]({src.get('url','')})"
                     + (f" ({src.get('doc_id') or src.get('revision')})" if (src.get('doc_id') or src.get('revision')) else ""))
        S += ["", "See [`docs/REFERENCES.md`](../../docs/REFERENCES.md) for what each source covers.", ""]
        out[f"matrix/module-cards/{card}"] = "\n".join(S)
    out["matrix/module-cards/README.md"] = "\n".join(card_index) + "\n"

    # ---- module selection / support matrix -------------------------------
    support_rows = []
    for m in modules:
        prof = json.loads((profile_dir / f"{m['id']}.json").read_text(encoding="utf-8"))
        row = {"module_id": m["id"], "module": m["short_name"], "soc": m["soc"],
               "npu": m.get("npu") or "—", "rail_profile": prof["rail_profile"]}
        row.update(prof["features"])
        support_rows.append(row)
    feature_order = list(support_rows[0].keys())[5:] if support_rows else []
    support_cols = ["module_id", "module", "soc", "npu", "rail_profile"] + feature_order
    out["matrix/support-matrix.csv"] = csv_text(support_cols, support_rows)
    primary_feats = ["eth0", "hdmi0", "usb2_host", "usb2_device", "usb3_host", "sd", "nvme", "hdmi1", "dsi", "gpio_header"]
    SM = ["# Module Support Matrix", "",
          "Generated from `software/profiles/*.json` and `data/modules.yaml`. `yes` = wired on Rev A; "
          "`optional` = requires a DNP/assembly option; `verify` = bench-verify before claiming; "
          "`lite_only` = only on the Lite (no-eMMC) SKU; `no` = not supported.", "",
          "| Module | SoC | NPU | Rail | " + " | ".join(f"`{f}`" for f in primary_feats) + " |",
          "|---|---|---|---|" + "---|" * len(primary_feats)]
    for row in support_rows:
        SM.append(f"| [{row['module']}](module-cards/{row['module_id']}.md) | {row['soc']} | {row['npu']} | "
                  f"{row['rail_profile']} | " + " | ".join(row[f] for f in primary_feats) + " |")
    SM += ["", "Full per-feature status (including `eth_leds`, `debug_uart`, `aux_i2c`, `boot_recovery`, "
           "`eeprom_wp`, `csi`, `edp`, `fan`, `usb_pd`, `analog_audio`) is in [`support-matrix.csv`](support-matrix.csv).", ""]
    out["matrix/support-matrix.md"] = "\n".join(SM)

    # ---- optional third connector (Radxa J1 -> carrier J3) ----------------
    cm3_j1 = {int(r["pin"]): r for r in cc.load_csv(cc.DATA / "third-connector" / "radxa-cm3-j1.csv")}
    cm5_j1 = {int(r["pin"]): r for r in cc.load_csv(cc.DATA / "third-connector" / "radxa-cm5-j1.csv")}
    gnd_pins = set(contract["third_connector"]["common_ground_pins"])
    usb_net = {int(k): v for k, v in contract["third_connector"]["usb_port"]["pins"].items()}
    never_5v = set(contract["third_connector"]["never_5v_pins"])
    third_rows = []
    for pin in range(1, 101):
        a, b = cm3_j1[pin], cm5_j1[pin]
        if pin in gnd_pins:
            cls, rule = "shared_gnd", "J3 GND"
        elif pin in usb_net:
            cls, rule = "shared_usb_host", f"J3 optional USB3-A: {usb_net[pin]}"
        elif pin in never_5v:
            cls, rule = "never_5v", "J3 NC - NEVER 5V (USB_5V_IN on CM3, GPIO on CM5)"
        elif a["kind"] == "nc" and b["kind"] == "nc":
            cls, rule = "both_nc", "NC"
        elif a["signal"] == b["signal"]:
            cls, rule = "same", "NC in Rev A"
        else:
            cls, rule = "divergent", "NC in Rev A"
        third_rows.append({"pin": pin, "cm3_signal": a["signal"], "cm3_kind": a["kind"],
                           "cm5_signal": b["signal"], "cm5_kind": b["kind"],
                           "classification": cls, "j3_net_or_rule": rule})
    out["matrix/third-connector-compatibility.csv"] = csv_text(
        ["pin", "cm3_signal", "cm3_kind", "cm5_signal", "cm5_kind", "classification", "j3_net_or_rule"], third_rows)
    tc_counts = Counter(r["classification"] for r in third_rows)
    T = ["# Optional Third Connector (Radxa J1 → Carrier J3)", "",
         "Generated from `data/third-connector/radxa-cm3-j1.csv` and `radxa-cm5-j1.csv` and the "
         "`third_connector` section of `data/carrier-contract.yaml`.", "",
         "**J3 is optional and DNP by default.** Populate it only with a Radxa CM3 / CM5 / CM5 Lite "
         "module that has the mating J1 connector. On modules without J1, J3 must remain unpopulated. "
         "Only common GND pins and the common USB host pins are used; pins 94/96/98 are left "
         "unconnected and must never see 5 V.", "",
         "| Class | Pins | Meaning |", "|---|---|---|",
         f"| shared GND | {tc_counts['shared_gnd']} | Bonded to carrier GND; same on both modules |",
         f"| shared USB host | {tc_counts['shared_usb_host']} | Optional J3 USB 3.0/USB 2.0 host port |",
         f"| never 5 V | {tc_counts['never_5v']} | CM3 USB_5V_IN, CM5 GPIO; J3 leaves unconnected |",
         f"| both NC | {tc_counts['both_nc']} | Unconnected |",
         f"| divergent / other | {tc_counts['divergent'] + tc_counts['same']} | Unconnected |", "",
         "| Pin | CM3 J1 signal | CM5 J1 signal | Class | J3 net / rule |", "---:|---|---|---|---|"]
    for r in third_rows:
        T.append(f"| {r['pin']} | `{md_escape(r['cm3_signal'])}` | `{md_escape(r['cm5_signal'])}` | "
                 f"{r['classification']} | {md_escape(r['j3_net_or_rule'])} |")
    T += ["", "J3 USB port pins: 45 D+, 47 D−, 51/53 SuperSpeed TX P/N, 57/59 SuperSpeed RX P/N. "
          "VBUS comes from `5V_SYS` through a 1.5 A current-limited switch with a manual enable jumper. "
          "100 nF AC coupling on TX pairs, 90 Ω differential routing, ESD at the USB-A connector.", ""]
    out["matrix/third-connector-compatibility.md"] = "\n".join(T)
    j3_net_rows = []
    for pin in range(1, 101):
        if pin in gnd_pins:
            net, status = "GND", "J3 GND (if J3 fitted)"
        elif pin in usb_net:
            net, status = usb_net[pin], "optional J3 USB3-A port (J3 + USB port fitted)"
        elif pin in never_5v:
            net, status = "NC_NEVER_5V", "never connect; no 5 V"
        else:
            net, status = "NC", "not connected"
        j3_net_rows.append({"pin": pin, "carrier_net": net, "status": status})
    out["hardware/netlist/third-connector-netlist.csv"] = csv_text(
        ["pin", "carrier_net", "status"], j3_net_rows)

    # ---- interface netlist (schematic source of truth) --------------------
    net_rows = [{"pin": p["pin"], "connector": p["connector"], "carrier_net": p["carrier_net"],
                 "carrier_block": p["block"], "population": p["population"]} for p in pins]
    out["hardware/netlist/interface-netlist.csv"] = csv_text(NET_COLS, net_rows)

    # ---- by-pin readable markdown ----------------------------------------
    files = []
    for start in range(1, 201, 25):
        end = start + 24
        name = f"pins-{start:03d}-{end:03d}.md"
        files.append((name, start, end))
        lines = [f"# Pins {start:03d}-{end:03d}", "",
                 "Generated by `tools/build_matrix.py` from `data/pinout/` and `data/carrier-contract.yaml`.",
                 "Do not edit by hand. Return to [the matrix index](README.md).", ""]
        for p in pins[start - 1:end]:
            lines.append(f"## Pin {p['pin']} · `{p['carrier_net']}` · {p['block_name']}")
            lines.append("")
            lines.append(f"**Carrier:** {p['population']} · **block** `{p['block']}` · "
                         f"**compatibility** {p['compatibility']} · **divergence** {p['divergence']} · "
                         f"**connector** {p['connector']}")
            lines.append("")
            if p["treatment"]:
                lines.append(f"**Treatment:** {p['treatment']}")
                lines.append("")
            if p["note"]:
                lines.append(f"**Note:** {p['note']}")
                lines.append("")
            if p["conflict_ids"]:
                by_id = {c["id"]: c for c in conflicts}
                lines.append("**Conflicts:** " + "; ".join(
                    f"{cid} ({by_id[cid]['severity']}) — {by_id[cid]['title']}" for cid in p["conflict_ids"]))
                lines.append("")
            lines.append("| Module | Signal | Kind | Voltage | Direction | Alternate functions / boot / notes |")
            lines.append("|---|---|---|---|---|---|")
            for mid in cc.MODULE_ORDER:
                mp = p["modules"][mid]
                details = []
                if mp["alt_functions"]:
                    details.append("Alt: " + ", ".join(mp["alt_functions"]))
                if mp["boot_function"]:
                    details.append("Boot: " + mp["boot_function"])
                elif mp["reset_state"]:
                    details.append("Reset: " + mp["reset_state"])
                if mp["notes"]:
                    details.append("Notes: " + mp["notes"])
                if mp["soc_signal"]:
                    details.insert(0, "SoC: " + mp["soc_signal"])
                lines.append("| {} | `{}` | {} | {} | {} | {} |".format(
                    md_escape(mod_by_id[mid]["short_name"]), md_escape(mp["signal"]), mp["kind"],
                    md_escape(mp["voltage_v"]), md_escape(mp["direction"]),
                    md_escape(trunc(" · ".join(details), 300)) or "—"))
            lines.append("")
        out[f"matrix/by-pin/{name}"] = "\n".join(lines).rstrip() + "\n"
    index = ["# Pin-by-pin matrix", "",
             "200 pins × 9 candidate modules. Generated by `tools/build_matrix.py`; do not edit by hand.", "",
             "| Pins | File |", "|---|---|"]
    for name, start, end in files:
        index.append(f"| {start:03d}-{end:03d} | [{name}]({name}) |")
    index += ["", "Machine-readable forms: [`../pin-compatibility.csv`](../pin-compatibility.csv) (wide), "
              "[`../pin-compatibility-long.csv`](../pin-compatibility-long.csv) (one row per pin-module), "
              "[`../pin-compatibility.json`](../pin-compatibility.json) (full), "
              "[`../summary.md`](../summary.md).", ""]
    out["matrix/by-pin/README.md"] = "\n".join(index)

    # ---- summary markdown -------------------------------------------------
    S = []
    S += ["# Compatibility Matrix Summary", "",
          f"Generated by `tools/build_matrix.py` · contract `{model['revision']}` · "
          f"**{summary['pins']} pins × {summary['modules']} modules = {summary['matrix_rows']} pin assignments**.", "",
          "> This is the derived compatibility matrix, not a finished carrier. The Rev A carrier "
          "contract and conflict register below are the inputs to schematic capture.", ""]
    S += ["## At a glance", "",
          "| Metric | Value |", "|---|---|",
          f"| Pins per module | {summary['pins']} (Connector A 1-100, Connector B 101-200) |",
          f"| Candidate modules | {summary['modules']} |",
          f"| Pin assignments transcribed | {summary['matrix_rows']} |",
          f"| Carrier population | " + ", ".join(f"{k}: {v}" for k, v in sorted(summary["population"].items())) + " |",
          f"| Curated conflicts | {summary['conflicts']} (" + ", ".join(
              f"{k}: {v}" for k, v in sorted(summary["conflicts_by_severity"].items(),
                                            key=lambda kv: -cc.SEVERITY_ORDER[kv[0]])) + ") |",
          f"| Pins with a curated conflict | {sum(1 for p in pins if p['conflict_ids'])} |",
          f"| Pins not used by Rev A baseline | {sum(1 for p in pins if p['block'] == 'DNC')} (DNC) |", ""]
    S += ["## Modules", "",
          "| Module | SoC | CPU | NPU | Connectors | Module rail | Carrier budget | Pinout revision |",
          "|---|---|---|---|---:|---|---:|---|"]
    for m in modules:
        rail = f"{m['power']['recommended_v']:.1f} V ({m['power'].get('profile','')})"
        budget = f"{m['power']['budget_a']:.1f} A"
        npu = m.get("npu") or "—"
        S.append(f"| [{m['short_name']}](../data/pinout/{m['id']}.csv) | {md_escape(m['soc'])} | "
                 f"{md_escape(m['cpu'])} | {md_escape(npu)} | {m['connectors']} | {md_escape(rail)} | "
                 f"{budget} | {md_escape(m['pinout_revision'])} |")
    S += ["", "Power details, caveats and sources per module are in [`../data/modules.yaml`](../data/modules.yaml).", ""]
    S += ["## Rev A carrier features", "",
          "| Feature | Status | Pins | Summary |", "|---|---|---|---|"]
    for f in contract["features"]:
        pin_txt = ", ".join(str(p) for p in f.get("pins", [])) or "—"
        S.append(f"| {md_escape(f['name'])} | {f['status']} | {md_escape(trunc(pin_txt, 90))} | {md_escape(f['summary'])} |")
    S += ["", "## Carrier pin allocation", "",
          "| Block | Status | Pins | Nets | Treatment |", "|---|---|---|---|---|"]
    net_by_pin = {p["pin"]: p["carrier_net"] for p in pins}
    for b in contract["blocks"]:
        status = b["status"]
        nets = sorted({net_by_pin[p] for p in b["pins"]})
        S.append(f"| `{b['id']}` {md_escape(b.get('name',''))} | {status} | "
                 f"{md_escape(trunc(', '.join(str(p) for p in b['pins']), 110))} | "
                 f"{md_escape(trunc(', '.join(nets), 110))} | {md_escape(trunc(b.get('treatment',''), 220))} |")
    S += ["", "All pins not listed above are **DNC** (do not connect). See the by-pin files for each pin's per-module function.", ""]
    S += ["## Conflict register", "",
          "| ID | Severity | Pins | Title | Hazard | Carrier rule |", "|---|---|---|---|---|---|"]
    for c in sorted(conflicts, key=lambda c: (-cc.SEVERITY_ORDER[c["severity"]], c["id"])):
        if c["pins"]:
            pin_label = ", ".join(str(p) for p in c["pins"])
        else:
            pin_label = "J1 (third connector): " + ", ".join(str(p) for p in c.get("third_connector_pins", []))
        S.append(f"| {c['id']} | **{c['severity']}** | {md_escape(pin_label)} | "
                 f"{md_escape(c['title'])} | {md_escape(trunc(c['hazard'], 160))} | {md_escape(trunc(c['carrier_rule'], 220))} |")
    S += ["", "Full hazard analysis and sources: [`../data/conflicts.yaml`](../data/conflicts.yaml) and "
          "[`../docs/conflicts.md`](../docs/conflicts.md).", ""]
    # Universal groups
    universal = [p for p in pins if p["compatibility"] == "universal"]
    S += ["## Pins with a universal carrier role", "",
          f"{len(universal)} pins are used by the baseline carrier with the same electrical role on all nine modules "
          "(same broad kind, no curated conflict).", ""]
    group = {}
    for p in universal:
        group.setdefault(p["block"], []).append(p["pin"])
    S += ["| Block | Pins |", "|---|---|"]
    for bid, ps in group.items():
        S.append(f"| `{bid}` | {', '.join(str(x) for x in ps)} |")
    S += ["", "## Divergence", "",
          "| Divergence | Pins |", "|---|---|"]
    for sev in ["critical", "high", "medium", "low", "none"]:
        ps = [p["pin"] for p in pins if p["divergence"] == sev]
        S.append(f"| {sev} | {len(ps)} |")
    S += ["", "Divergence is computed from kind differences across the nine modules, raised by curated conflict "
          "severity. A `low` rating means the pin has the same electrical role but different vendor names or options; "
          "it is not a failure risk by itself.", ""]
    S += ["## How to read the matrix", "",
          "- `matrix/module-cards/<module>.md` — one-page per-module reference: carrier profile, feature status, special pins, boot pins and caveats.",
          "- `matrix/support-matrix.md` / `.csv` — module-selection feature status table.",
          "- `matrix/by-pin/pins-*.md` — human-readable 25-pin slices with all nine modules side by side.",
          "- `matrix/pin-compatibility.csv` — wide table, one row per pin (best for spreadsheets).",
          "- `matrix/pin-compatibility-long.csv` — one row per pin-module (best for filtering/pivoting).",
          "- `matrix/pin-compatibility.json` — full data incl. alternate functions, boot notes and contract metadata.",
          "- `matrix/conflicts.csv` and `matrix/modules.csv` — conflict register and module catalog as flat tables.",
          "- `matrix/third-connector-compatibility.md` / `.csv` — optional Radxa J1 → carrier J3 comparison (100 pins).",
          "- `data/pinout/<module>.csv` — editable source of truth for each module (do not edit generated matrix files).",
          "- `hardware/netlist/interface-netlist.csv` — derived carrier pin → net list for schematic capture.",
          "- `hardware/netlist/third-connector-netlist.csv` — J3 pin → net list (GND, optional USB host, never-5-V, NC).",
          "", "> Blank `boot_function` / `reset_state` means no boot-strap behavior was documented in the reviewed "
          "vendor source for that pin; it is not proof that no strap exists. Electrical `voltage_v` and `direction` "
          "are transcribed where the vendor states them and otherwise derived from the pin's interface class; "
          "verify-signal items are tracked in `docs/verification-plan.md`.", ""]
    out["matrix/summary.md"] = "\n".join(S)

    # ---- validation report ------------------------------------------------
    report = {
        "schema": "fortney.cm-carrier.validation/v1",
        "revision": model["revision"],
        "status": "pass" if not model["errors"] else "fail",
        "errors": model["errors"],
        "warnings": model["warnings"],
        "summary": summary,
        "checks": [
            "200 pins per module, unique and ordered 1-200",
            "connector A = pins 1-100, connector B = pins 101-200",
            "all carrier blocks reference valid, non-overlapping pins",
            "every power/ground/reference mismatch is covered by a curated conflict",
            "pin 167 excluded from ground; pin 76 VBAT/SD-detect selector; pin 78 VREF; pin 106 5V_HDMI",
            "interface netlist covers all 200 pins",
        ],
    }
    out["reports/validation.json"] = json.dumps(report, indent=1) + "\n"

    # ---- browser explorer -------------------------------------------------
    import build_explorer
    out["docs/matrix.html"] = build_explorer.generate(model)
    import render_block_diagram
    out["docs/images/carrier-block-diagram.svg"] = render_block_diagram.generate()
    import generate_interface_schematic
    out.update(generate_interface_schematic.generate(model))
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate and check generated files are current")
    args = parser.parse_args(argv)
    errors, warnings = cc.validate()
    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print("  -", e)
        return 1
    model = cc.build_model()
    outputs = generate(model)
    if args.check:
        stale = []
        for rel, text in outputs.items():
            path = ROOT / rel
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(rel)
        if stale:
            print("Generated files are out of date:")
            for s in stale:
                print("  -", s)
            print("Run: python tools/build_matrix.py")
            return 1
        print(f"OK: {len(outputs)} generated files current, {len(model['pins'])} pins, "
              f"{len(model['conflicts'])} conflicts, 0 errors")
        for w in warnings:
            print("warning:", w)
        return 0
    for rel, text in outputs.items():
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    # remove stale per-pin slices
    expected = {Path(rel).name for rel in outputs if rel.startswith("matrix/by-pin/pins-")}
    if BY_PIN.exists():
        for p in BY_PIN.glob("pins-*.md"):
            if p.name not in expected:
                p.unlink()
    expected_cards = {Path(rel).name for rel in outputs if rel.startswith("matrix/module-cards/")}
    for p in (MATRIX / "module-cards").glob("*.md"):
        if p.name not in expected_cards:
            p.unlink()
    print(f"Wrote {len(outputs)} files. {len(model['pins'])} pins × {len(model['modules'])} modules; "
          f"{len(model['conflicts'])} conflicts; 0 errors.")
    for w in warnings:
        print("warning:", w)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
