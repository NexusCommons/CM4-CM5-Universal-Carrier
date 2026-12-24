# SPDX-License-Identifier: GPL-3.0-only
"""Generate the matrix-derived KiCad 8 interface schematic seed.

This is Sheet 01 only: two 100-pin module sockets wired to the carrier contract nets.
Feature sheets (power tree, Ethernet, HDMI, USB, SD, M.2, jumpers) are specified in
docs/schematic-plan.md and are not generated here. Deterministic UUIDs keep --check stable.
"""
from __future__ import annotations

import itertools
import uuid

import carrier_common as cc
import kicad_sch_core as core

OUT_DIR = "hardware/CM4-CM5-Universal-Carrier"
PROJECT = "CM4-CM5-Universal-Carrier"
SHEET_FILE = f"{OUT_DIR}/{PROJECT}.kicad_sch"
SYMBOL_LIB = f"{OUT_DIR}/{PROJECT}.kicad_sym"


def _det_uid():
    return str(uuid.UUID(int=next(_UID_COUNTER)))


_UID_COUNTER = itertools.count(1)


def _socket_part(letter: str, pins: list[dict], first: int, last: int) -> core.Part:
    parts = []
    for p in pins[first - 1:last]:
        net = p["carrier_net"]
        name = net if net != "NC" else "NC"
        if p["pin"] in (77, 79, 81, 83, 85, 87) or net == "GND":
            etype = "power_in"
        else:
            # CM_3V3 / CM_1V8 (pins 84/86/88/90) are kept passive and marked with PWR_FLAG
            # on this seed sheet; two power_out pins on one net otherwise trip ERC pin_to_pin.
            etype = "passive"
        parts.append(core.Pin(str(p["pin"]), name, etype))
    nums = [p.num for p in parts]
    half = len(nums) // 2
    return core.Part(
        name=f"ModuleSocket_{letter}_100P",
        kind="box",
        ref_prefix="J",
        value=f"CM4/CM5 dual 100-pin site - Connector {letter}",
        footprint="",
        description=(f"Universal 100-pin compute-module socket, Connector {letter}, pins {first}-{last}. "
                     "Pin names are carrier contract nets; see matrix/by-pin/ for module-specific assignments."),
        pins=parts,
        layout={1: {"left": nums[:half], "right": nums[half:]}},
        width=66.04,
        pin_len=3.81,
        pitch=2.54,
    )


def generate(model) -> dict[str, str]:
    global _UID_COUNTER
    _UID_COUNTER = itertools.count(1)
    orig_uid = core.uid
    core.uid = _det_uid
    try:
        pins = model["pins"]
        proj = core.Project(out_dir=".", name=PROJECT)
        sheet = proj.sheet(
            "root", f"{PROJECT}.kicad_sch",
            "CM4 / CM5 Universal Carrier - Sheet 01 Module Interface (matrix-derived seed)",
            paper="A1", page=1,
            subtitle="Seed only: sockets + contract nets. Feature sheets and PCB layout not yet captured.",
        )

        part_a = _socket_part("A", pins, 1, 100)
        part_b = _socket_part("B", pins, 101, 200)

        # Title and legend
        sheet.note(20.32, 15.24, "CM4 / CM5 UNIVERSAL CARRIER - SHEET 01: MODULE INTERFACE", size=3.0, bold=True)
        sheet.note(20.32, 22.86,
                   "Generated from data/carrier-contract.yaml + matrix/pin-compatibility.json by tools/generate_interface_schematic.py.\n"
                   "Pin names on J1/J2 are carrier contract nets. NC = do not connect. This is a seed sheet, not a complete schematic.",
                   size=1.5)
        sheet.note(20.32, 36.0,
                   "CRITICAL: pin 167 is NC (Libre GPIOX_9, not GND)  |  pin 76 is SD_DET_VBAT selector  |  "
                   "pin 106 is RADXA_5V_HDMI jumper (Radxa 4.0 V only)  |  pin 78 is CM_VREF from VREF_SEL",
                   size=1.6, bold=True)

        # Place sockets (compact left-centre cluster)
        j1 = sheet.place(part_a, "J1", 127.0, 200.66, value="CM4/CM5 dual 100-pin site - Connector A (pins 1-100)")
        j2 = sheet.place(part_b, "J2", 414.02, 200.66, value="CM4/CM5 dual 100-pin site - Connector B (pins 101-200)")

        mapping = {str(p["pin"]): (None if p["carrier_net"] == "NC" else p["carrier_net"]) for p in pins}
        sheet.connect_all(j1, mapping, kind="global")
        sheet.connect_all(j2, mapping, kind="global")

        # Power flags required on this sheet when viewed alone
        sheet.note(500.38, 393.7, "POWER FLAGS (this sheet alone)", size=1.8, bold=True)
        sheet.flag("GND", 505.46, 406.4)
        sheet.flag("VSYS_CM", 505.46, 429.26)
        sheet.flag("CM_3V3", 505.46, 452.12)
        sheet.flag("CM_1V8", 505.46, 474.98)

        # Profile / policy notes panel (right of sockets)
        sheet.rect(492.76, 100.33, 330.2, 279.4, title=None, dash=True)
        sheet.note(497.84, 106.68, "INSTALL-TIME SELECTIONS AND POLICY", size=2.0, bold=True)
        notes = [
            "INSTALL-TIME SELECTIONS (see docs/power.md):",
            "  VSEL: OFF / 5V0 / 4V0  ->  VSYS_CM (4.0 V or 5.0 V) on pins 77/79/81/83/85/87.",
            "  5V0: Pi CM4/CM5, Radxa CM3, Libre Alta/Solitude, SOQuartz.",
            "  4V0: Radxa CM5/Lite and ArmSoM CM5.",
            "  RADXA_5V_HDMI (pin 106): fitted ONLY for Radxa CM5/Lite (4.0 V profile);",
            "      OPEN for ArmSoM (pin 106 is USB3_OTG0_SSTX2N) and all 5 V modules.",
            "  SD_DET_VBAT (pin 76): VBAT = Pi CM5 CR2032 only;",
            "      SD_DET = Radxa CM3, ArmSoM, Libre; OPEN = Pi CM4, Radxa CM5/Lite, SOQuartz.",
            "      Never fit both VBAT and SD_DET.",
            "  VREF_SEL (pin 78): CM_3V3 default; CM_1V8 optional.",
            "      Never carrier 3V3_SYS or GND. ArmSoM pin 78 is NC.",
            "  BOOT_RECOVERY (pin 93): Pi only, DNP/open.",
            "  EEPROM_WP (pin 20): Pi CM4/CM5 or Radxa CM3, optional DNP/open.",
            "  USB2_ROLE: host baseline (pin 101 -> GND) or DNP USB-C device. Never both.",
            "MECHANICAL:",
            "  4.0 mm stack, 2.5 mm under-module clearance; module on top side.",
            "  Third-connector keepout under Radxa CM3/CM5 J1: no socket, no 5 V,",
            "      no tall parts, no exposed copper or test points.",
            "  Pin 167 is NC (Libre GPIOX_9); 50 other GND pins are bonded.",
            "FEATURE SHEETS (not yet captured):",
            "  02 power tree, 03 Ethernet, 04 HDMI0, 05 USB2 + optional USB3,",
            "  06 microSD, 07 M.2 PCIe, 08 profile switches/headers.",
            "  See docs/schematic-plan.md and docs/verification-plan.md.",
        ]
        yy = 116.84
        for i, line in enumerate(notes):
            sheet.note(497.84, yy + i * 6.8, line, size=1.27, bold=not line.startswith("  "))

        # Sheet meta
        sheet.note(20.32, 520.7,
                   "Generated seed - not for fabrication. Matrix: 200 pins x 9 modules. Validation: reports/validation.json. ERC: 0 errors; "
                   "unconnected global-label warnings are expected until feature sheets connect the nets.",
                   size=1.4)

        sch_text = sheet.render()
        # Symbol library needs a Project.write_symbol_library-like writer; write directly.
        lib_blocks = {}
        for lib_id, part in sheet.used_parts.items():
            if part.kind != "std":
                lib_blocks[part.name] = part
        out_lib = ['(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor") (generator_version "8.0")']
        for name in sorted(lib_blocks):
            blk = lib_blocks[name].symbol_sexpr()
            import re
            blk = re.sub(r'^(\s*)\(symbol\s+"[^"]+"', lambda m: m.group(1) + '(symbol ' + core.q(name), blk, count=1)
            out_lib.append(blk)
        out_lib.append(')')
        sym_text = "\n".join(out_lib) + "\n"

        # Minimal project file copied from the same company's KiCad 8 footprint project, with clean meta.
        import json
        template_path = cc.ROOT / "tools" / "kicad_project_template.json"
        pro = json.loads(template_path.read_text(encoding="utf-8"))
        pro["meta"]["filename"] = f"{PROJECT}.kicad_pro"
        pro["sheets"] = [[SHEET_FILE.replace("\\", "/"), "root"]]
        pro_text = json.dumps(pro, indent=2) + "\n"

        return {
            SHEET_FILE: sch_text,
            SYMBOL_LIB: sym_text,
            f"{OUT_DIR}/{PROJECT}.kicad_pro": pro_text,
            f"{OUT_DIR}/sym-lib-table": '(sym_lib_table\n  (version 7)\n  (lib (name "CM4-CM5-Universal-Carrier")(type "KiCad")(uri "${KIPRJMOD}/CM4-CM5-Universal-Carrier.kicad_sym")(options "")(descr "Matrix-derived interface symbols (first-party)"))\n)\n',
            f"{OUT_DIR}/fp-lib-table": '(fp_lib_table\n  (version 7)\n)\n',
        }
    finally:
        core.uid = orig_uid


if __name__ == "__main__":
    errors, _ = cc.validate()
    if errors:
        raise SystemExit("validation failed before schematic generation: " + "; ".join(errors))
    m = cc.build_model()
    outs = generate(m)
    from pathlib import Path
    root = cc.ROOT
    for rel, text in outs.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        print("wrote", rel)
