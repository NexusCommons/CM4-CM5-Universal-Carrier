# SPDX-License-Identifier: GPL-3.0-only
"""Shared loader, validator and model builder for the CM4/CM5 Universal Carrier matrix."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MODULE_ORDER = [
    "raspberry-pi-cm4", "raspberry-pi-cm5", "radxa-cm5", "radxa-cm5-lite", "radxa-cm3",
    "armsom-cm5", "libre-alta", "libre-solitude", "pine64-soquartz",
]
MODULE_KEY = {
    "raspberry-pi-cm4": "pi_cm4",
    "raspberry-pi-cm5": "pi_cm5",
    "radxa-cm5": "radxa_cm5",
    "radxa-cm5-lite": "radxa_cm5_lite",
    "radxa-cm3": "radxa_cm3",
    "armsom-cm5": "armsom_cm5",
    "libre-alta": "libre_alta",
    "libre-solitude": "libre_solitude",
    "pine64-soquartz": "soquartz",
}
ALLOWED_KINDS = {
    "gnd", "nc", "power_in", "power_out_3v3", "power_out_1v8", "io_ref", "rtc_bat",
    "power_out_flash", "power_in_aux5v", "eth", "eth_led", "hdmi_tx", "hdmi_ctrl",
    "pcie_data", "pcie_clk", "pcie_ctrl", "usb2", "usb3", "usb_ctrl", "usb_cc", "usb_aux",
    "dsi", "csi", "lcd_ctrl", "spi", "sd", "sd_ctrl", "boot", "i2c", "uart", "audio",
    "analog", "pwm", "ctrl", "led", "gpio", "edp_audio", "can", "other",
}
ALLOWED_DIRECTIONS = {
    "bidir", "in", "out", "out (from module)", "power_in", "power_out", "passive", "diff",
    "depends", "analog", "nc", "i/o", "verify", "out_od",
}
POWER_KINDS = {"gnd", "power_in", "power_out_3v3", "power_out_1v8", "io_ref", "rtc_bat",
               "power_out_flash", "power_in_aux5v"}
POWER_GROUPS = [
    {"gnd"}, {"power_in"}, {"power_out_3v3"}, {"power_out_1v8"},
]
LOW_SPEED_KINDS = {"gpio", "ctrl", "led", "i2c", "spi", "uart", "audio", "pwm", "boot",
                   "sd_ctrl", "lcd_ctrl", "can", "usb_ctrl", "analog", "other"}
SEVERITY_ORDER = {"none": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}
POPULATION = {
    "baseline": "baseline",
    "optional": "optional (DNP)",
    "profile": "profile selector",
    "dnc": "not fitted (DNC)",
}
PIN_COLS = ["pin", "connector", "signal", "soc_signal", "kind", "voltage_v", "direction",
            "alt_functions", "boot_function", "reset_state", "notes", "source"]


def load_yaml(name: str):
    with open(DATA / name, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_raw():
    modules_doc = load_yaml("modules.yaml")
    sources_doc = load_yaml("sources.yaml")
    contract = load_yaml("carrier-contract.yaml")
    conflicts_doc = load_yaml("conflicts.yaml")
    pinouts = {}
    for m in MODULE_ORDER:
        path = DATA / "pinout" / f"{m}.csv"
        pinouts[m] = load_csv(path) if path.exists() else []
    return modules_doc, sources_doc, contract, conflicts_doc, pinouts


def validate():
    """Return (errors, warnings). Raises nothing so --check can report all problems."""
    errors, warnings = [], []
    modules_doc, sources_doc, contract, conflicts_doc, pinouts = load_raw()
    modules = modules_doc.get("modules", [])
    mod_ids = [m["id"] for m in modules]
    source_ids = {s["id"] for s in sources_doc.get("sources", [])}

    if mod_ids != MODULE_ORDER:
        errors.append(f"modules.yaml order/ids {mod_ids} != expected {MODULE_ORDER}")
    if set(pinouts) != set(mod_ids):
        errors.append("pinout files do not match modules.yaml")

    # --- Pinout files ------------------------------------------------------
    for mid in MODULE_ORDER:
        rows = pinouts.get(mid, [])
        if len(rows) != 200:
            errors.append(f"{mid}: expected 200 pins, found {len(rows)}")
            continue
        seen = set()
        for idx, row in enumerate(rows, start=1):
            pin = int(row["pin"])
            seen.add(pin)
            if pin != idx:
                errors.append(f"{mid}: row {idx} has pin {pin}")
            if row["connector"] != ("A" if pin <= 100 else "B"):
                errors.append(f"{mid} pin {pin}: connector {row['connector']}")
            if row["kind"] not in ALLOWED_KINDS:
                errors.append(f"{mid} pin {pin}: unknown kind {row['kind']!r}")
            if row["direction"] not in ALLOWED_DIRECTIONS:
                errors.append(f"{mid} pin {pin}: unknown direction {row['direction']!r}")
            for col in ("signal", "voltage_v", "source"):
                if not row.get(col):
                    errors.append(f"{mid} pin {pin}: empty {col}")
            if row.get("source") not in source_ids:
                errors.append(f"{mid} pin {pin}: unknown source {row.get('source')!r}")
        if seen != set(range(1, 201)):
            errors.append(f"{mid}: pin set mismatch")
    # --- Contract blocks ---------------------------------------------------
    blocks = contract.get("blocks", [])
    block_ids = [b["id"] for b in blocks]
    if len(block_ids) != len(set(block_ids)):
        errors.append("duplicate block ids in carrier-contract.yaml")
    pin_block = {}
    for b in blocks:
        if b.get("status") not in {"baseline", "optional", "profile"}:
            errors.append(f"block {b['id']}: bad status {b.get('status')!r}")
        for p in b.get("pins", []):
            if not isinstance(p, int) or not 1 <= p <= 200:
                errors.append(f"block {b['id']}: bad pin {p!r}")
            elif p in pin_block:
                errors.append(f"pin {p}: in both {pin_block[p]} and {b['id']}")
            else:
                pin_block[p] = b["id"]
    net_map = {int(k): v for k, v in (contract.get("net_map") or {}).items()}
    for p, net in net_map.items():
        if p not in pin_block:
            errors.append(f"net_map pin {p}: not in any block")
        if not net:
            errors.append(f"net_map pin {p}: empty net")
    for b in blocks:
        pins = b.get("pins", [])
        if not b.get("net") and len(pins) > 1:
            for p in pins:
                if p not in net_map:
                    errors.append(f"block {b['id']} pin {p}: no net and missing from net_map")
        if not b.get("net") and len(pins) == 1 and pins[0] not in net_map:
            errors.append(f"block {b['id']} pin {pins[0]}: single-pin block without net/net_map")
    # Required safety pins in the right blocks.
    def pins_of(bid):
        b = next((x for x in blocks if x["id"] == bid), None)
        return set(b["pins"]) if b else set()
    if pins_of("PWR_GND") != {p for p in range(1, 201) if p != 167 and all(
            next(r for r in pinouts[m] if int(r["pin"]) == p)["kind"] == "gnd" for m in MODULE_ORDER)}:
        errors.append("PWR_GND does not exactly match pins that are GND on every module (pin 167 must be excluded)")
    if 167 in pin_block:
        errors.append("pin 167 must stay unconnected (Libre GPIOX_9)")
    if pins_of("MODULE_PWR") != {77, 79, 81, 83, 85, 87}:
        errors.append("MODULE_PWR block must be pins 77,79,81,83,85,87")
    if pins_of("MODULE_VREF") != {78} or pins_of("MODULE_3V3") != {84, 86} or pins_of("MODULE_1V8") != {88, 90}:
        errors.append("module reference / output power block pins changed")

    # --- Features / profiles ----------------------------------------------
    valid_feature_status = {"baseline", "optional", "deferred", "excluded"}
    for f in contract.get("features", []):
        if f.get("status") not in valid_feature_status:
            errors.append(f"feature {f.get('id')}: bad status {f.get('status')!r}")
        for p in f.get("pins", []):
            if not isinstance(p, int) or not 1 <= p <= 200:
                errors.append(f"feature {f.get('id')}: bad pin {p!r}")
    for prof in contract.get("profiles", []):
        for mid in prof.get("modules", []):
            if mid not in mod_ids:
                errors.append(f"profile {prof.get('id')}: unknown module {mid!r}")
    for ctl in contract.get("profile_controls", []):
        for p in ctl.get("pins", []):
            if p not in pin_block:
                errors.append(f"profile control {ctl.get('id')}: pin {p} not in any block")

    # --- Conflicts ---------------------------------------------------------
    conflicts = conflicts_doc.get("conflicts", [])
    cids = [c["id"] for c in conflicts]
    if len(cids) != len(set(cids)):
        errors.append("duplicate conflict ids")
    covered_pins = set()
    for c in conflicts:
        if c.get("severity") not in SEVERITY_ORDER:
            errors.append(f"conflict {c['id']}: bad severity {c.get('severity')!r}")
        for mid in c.get("modules", []):
            if mid not in mod_ids:
                errors.append(f"conflict {c['id']}: unknown module {mid!r}")
        for p in c.get("third_connector_pins", []):
            if not isinstance(p, int) or not 1 <= p <= 100:
                errors.append(f"conflict {c['id']}: bad third_connector_pin {p!r}")
        for p in c.get("pins", []):
            if not isinstance(p, int) or not 1 <= p <= 200:
                errors.append(f"conflict {c['id']}: bad pin {p!r}")
            else:
                covered_pins.add(p)
        for sid in c.get("sources", []):
            if sid not in source_ids:
                errors.append(f"conflict {c['id']}: unknown source {sid!r}")
        for key in ("title", "summary", "hazard", "carrier_rule"):
            if not c.get(key):
                errors.append(f"conflict {c['id']}: missing {key}")

    # Safety net: power/ground/reference mismatches must be captured by a conflict.
    for pin in range(1, 201):
        kinds = [next(r for r in pinouts[m] if int(r["pin"]) == pin)["kind"] for m in MODULE_ORDER]
        if any(k in POWER_KINDS for k in kinds):
            if not any(set(kinds) <= g for g in POWER_GROUPS) and pin not in covered_pins:
                errors.append(f"pin {pin}: power/ground/reference kind mismatch not covered by data/conflicts.yaml ({kinds})")
    # Pin 78 is io_ref on 8 modules and nc on ArmSoM; captured by C-004.
    # Pin 167 is gnd on 8 modules and gpio on Libre; captured by C-002.

    # --- Cross-check special facts ----------------------------------------
    def cell(mid, pin, col):
        return next(r for r in pinouts[mid] if int(r["pin"]) == pin)[col]
    must = [
        ("libre-alta", 167, "kind", "gpio"),
        ("libre-solitude", 167, "kind", "gpio"),
        ("raspberry-pi-cm5", 76, "kind", "rtc_bat"),
        ("armsom-cm5", 78, "kind", "nc"),
        ("radxa-cm5", 106, "kind", "power_in_aux5v"),
        ("armsom-cm5", 106, "kind", "usb3"),
        ("raspberry-pi-cm5", 106, "kind", "pcie_ctrl"),
        ("radxa-cm5", 92, "kind", "ctrl"),
        ("libre-solitude", 144, "kind", "gnd"),
    ]
    for mid, pin, col, want in must:
        try:
            got = cell(mid, pin, col)
        except StopIteration:
            errors.append(f"missing row {mid} pin {pin}")
            continue
        if got != want:
            errors.append(f"fact check failed: {mid} pin {pin} {col}={got!r}, expected {want!r}")

    if len(conflicts) < 15:
        warnings.append("fewer than 15 curated conflicts")
    return errors, warnings


def net_for_pin(pin: int, block: dict | None, net_map: dict[int, str]) -> str:
    if block is None:
        return "NC"
    if pin in net_map:
        return net_map[pin]
    if block.get("net"):
        return block["net"]
    return "NC"


def build_model():
    errors, warnings = validate()
    modules_doc, sources_doc, contract, conflicts_doc, pinouts = load_raw()
    modules = modules_doc["modules"]
    sources = {s["id"]: s for s in sources_doc["sources"]}
    conflicts = conflicts_doc["conflicts"]
    blocks = contract["blocks"]
    net_map = {int(k): v for k, v in (contract.get("net_map") or {}).items()}
    block_by_id = {b["id"]: b for b in blocks}
    pin_to_block = {}
    for b in blocks:
        for p in b["pins"]:
            pin_to_block[p] = b["id"]
    conflict_by_pin = {}
    for c in conflicts:
        for p in c["pins"]:
            conflict_by_pin.setdefault(p, []).append(c)
    pins = []
    for pin in range(1, 201):
        bid = pin_to_block.get(pin)
        block = block_by_id.get(bid) if bid else None
        dnc_block = {"id": "DNC", "name": "Do not connect", "status": "dnc",
                     "net": "NC", "treatment": "Leave unconnected; no carrier copper, pull-up or test pad.",
                     "note": "Not used by the Rev A carrier baseline. See per-module rows for the pin's function."}
        b = block or dnc_block
        mods = {}
        for mid in MODULE_ORDER:
            row = next(r for r in pinouts[mid] if int(r["pin"]) == pin)
            mods[mid] = {
                "signal": row["signal"],
                "soc_signal": row.get("soc_signal", ""),
                "kind": row["kind"],
                "voltage_v": row["voltage_v"],
                "direction": row["direction"],
                "alt_functions": [a.strip() for a in (row.get("alt_functions") or "").split(";") if a.strip()],
                "boot_function": row.get("boot_function", ""),
                "reset_state": row.get("reset_state", ""),
                "notes": row.get("notes", ""),
                "source": row["source"],
            }
        kinds = [mods[m]["kind"] for m in MODULE_ORDER]
        unique_kinds = sorted(set(kinds))
        unique_sigs = {mods[m]["signal"].upper() for m in MODULE_ORDER}
        pin_conflicts = conflict_by_pin.get(pin, [])
        cids = [c["id"] for c in pin_conflicts]
        csev = max((c["severity"] for c in pin_conflicts), key=lambda s: SEVERITY_ORDER[s], default=None)

        if pin_conflicts:
            divergence = csev
        elif len(unique_kinds) == 1:
            divergence = "none" if len(unique_sigs) == 1 else "low"
        elif set(unique_kinds) <= LOW_SPEED_KINDS:
            divergence = "medium"
        else:
            divergence = "high"

        status = b["status"]
        if pin_conflicts:
            compatibility = "conflict"
        elif status == "baseline":
            compatibility = "universal" if divergence in {"none", "low"} else "baseline"
        elif status == "profile":
            compatibility = "profile-option"
        elif status == "optional":
            compatibility = "optional"
        else:
            compatibility = "not-used"

        pins.append({
            "pin": pin,
            "connector": "A" if pin <= 100 else "B",
            "block": b["id"],
            "block_name": b.get("name", "Do not connect"),
            "carrier_net": net_for_pin(pin, block, net_map),
            "population": POPULATION[status],
            "status": status,
            "compatibility": compatibility,
            "divergence": divergence,
            "conflict_ids": cids,
            "conflict_severity": csev or "none",
            "treatment": b.get("treatment", ""),
            "note": b.get("note", ""),
            "modules": mods,
        })
    model = {
        "schema": "fortney.cm-carrier.matrix/v1",
        "project": modules_doc.get("project"),
        "revision": contract.get("revision"),
        "module_order": MODULE_ORDER,
        "module_keys": MODULE_KEY,
        "modules": modules,
        "sources": sources,
        "contract": contract,
        "conflicts": conflicts,
        "pins": pins,
        "errors": errors,
        "warnings": warnings,
    }
    return model


def summarize(model):
    pins = model["pins"]
    modules = model["modules"]
    conflicts = model["conflicts"]
    pop_counts = Counter(p["population"] for p in pins)
    compat_counts = Counter(p["compatibility"] for p in pins)
    div_counts = Counter(p["divergence"] for p in pins)
    kind_counts = Counter()
    for p in pins:
        for mid in MODULE_ORDER:
            kind_counts[p["modules"][mid]["kind"]] += 1
    return {
        "pins": len(pins),
        "modules": len(modules),
        "matrix_rows": len(pins) * len(modules),
        "population": dict(pop_counts),
        "compatibility": dict(compat_counts),
        "divergence": dict(div_counts),
        "conflicts": len(conflicts),
        "conflicts_by_severity": dict(Counter(c["severity"] for c in conflicts)),
        "module_kind_counts": {
            mid: dict(Counter(p["modules"][mid]["kind"] for p in pins)) for mid in MODULE_ORDER
        },
        "kind_totals": dict(kind_counts),
    }
