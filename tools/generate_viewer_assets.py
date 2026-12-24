#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Generate the mechanical-concept GLBs for the CM4 / CM5 Universal Carrier viewer.

These are first-party concept models for communication, not vendor CAD and not a routed PCB.
All coordinates are millimetres in the model code; GLB output is in metres, Y-up.
Run from the repo root: python tools/generate_viewer_assets.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mini_glb import Glb  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"

# ---- shared layout (mm) ----------------------------------------------------
CARRIER_W, CARRIER_D, PCB_T = 110.0, 90.0, 1.6
TOP = PCB_T
MOD_X, MOD_Z = -16.0, 5.0
MOD_W, MOD_D, MOD_TH = 55.0, 40.0, 1.2
MOD_BOT = TOP + 4.0          # 5.6: module PCB underside
MOD_TOP = MOD_BOT + MOD_TH   # 6.8: module PCB top
J3_X, J3_Z = 8.4, MOD_Z


def carrier():
    g = Glb()
    # PCB, holes and mounting pads
    pcb = g.group("carrier_pcb")
    pcb.rounded_rect("pcb_carrier", 0, 0, CARRIER_W, CARRIER_D, 0, PCB_T, 3.5)
    # pin-1 / orientation corners and a few silkscreen marks
    pcb.box("white", -MOD_W / 2 + 0.8, TOP + 0.02, MOD_Z - MOD_D / 2 + 3.0, 1.6, 0.05, 1.6)
    pcb.box("white", MOD_W / 2 - 2.0, TOP + 0.02, MOD_Z + MOD_D / 2 - 1.0, 4.0, 0.05, 0.8)
    pcb.box("white", -40.0, TOP + 0.02, 29.0, 8.0, 0.05, 0.8)

    mh = g.group("mounting_hardware")
    for x in (-50.0, 50.0):
        for z in (-40.0, 40.0):
            mh.ring("gold", x, z, 3.1, 1.9, TOP, TOP + 0.06)
            mh.cylinder("black", x, z, 1.85, TOP - 0.02, TOP + 0.08, 22)

    # Main 100-pin mezzanine sockets (carrier side)
    sock = g.group("module_sockets")
    for z in (MOD_Z - 15.0, MOD_Z + 15.0):
        sock.box("black", MOD_X, TOP, z, 23.0, 2.3, 3.5)
        sock.box("dark_metal", MOD_X, TOP + 2.3, z, 22.0, 0.12, 2.7)
        for dz in (-0.9, 0.9):
            sock.box("gold", MOD_X, TOP + 2.42, z + dz, 20.4, 0.10, 0.55)
        sock.box("white", MOD_X - 11.8, TOP + 0.4, z - 1.0, 0.5, 0.5, 0.8)

    # 12 V input + three buck channels
    pwr = g.group("power_input_and_regulators")
    # barrel jack
    pwr.box("black", 19.0, TOP, -39.2, 9.0, 10.4, 11.6)
    pwr.box("silver", 19.0, TOP + 10.4, -40.2, 7.0, 0.25, 9.0)
    pwr.box("dark_metal", 19.0, TOP + 5.2, -45.06, 5.0, 5.0, 0.2)
    pwr.cylinder("gold", 19.0, -45.1, 1.3, TOP + 6.4, TOP + 6.7, 16)
    for (x, z, s) in ((-42.0, 32.5, 7.0), (-27.0, 32.5, 6.5), (-34.5, 40.8, 6.5)):
        pwr.box("inductor", x, TOP, z, s, 4.2, s)
        pwr.box("dark_metal", x, TOP + 4.2, z, s * 0.62, 0.35, s * 0.62)
    for (x, z, s) in ((-35.0, 36.8, 4.2), (-20.8, 36.3, 4.0), (-27.0, 41.8, 3.8)):
        pwr.box("chip", x, TOP, z, s, 0.9, s)
    for (x, z, r, h, mat) in ((-43.8, 38.5, 1.8, 3.2, "ceramic"), (-39.2, 29.4, 2.2, 3.6, "cap_blue"),
                              (-23.4, 41.2, 2.0, 3.4, "cap_blue"), (-31.2, 29.4, 1.8, 3.0, "ceramic"),
                              (-16.6, 41.0, 2.0, 3.4, "ceramic"), (-39.5, 42.8, 1.6, 2.6, "ceramic"),
                              (-19.5, 31.8, 1.6, 2.8, "ceramic")):
        pwr.cylinder(mat, x, z, r, TOP, TOP + h, 18)

    # Ethernet MagJack at the back edge
    eth = g.group("ethernet_magjack")
    eth.box("silver", -27.5, TOP, -34.6, 16.4, 13.0, 20.8)
    eth.box("black", -27.5, TOP + 2.0, -45.04, 13.2, 8.8, 0.25)
    for dx in (-3.0, 0.0, 3.0):
        eth.box("gold", -27.5 + dx, TOP + 3.3, -45.17, 0.55, 3.2, 0.05)
    for dx in (-5.2, 5.2):
        eth.box("dark_metal", -27.5 + dx, TOP + 11.5, -45.04, 2.4, 1.4, 0.22)  # DNP LEDs

    # HDMI 0
    hdmi = g.group("hdmi0")
    hdmi.box("silver", -45.0, TOP, -41.2, 15.2, 6.4, 12.0)
    hdmi.box("black", -45.0, TOP + 1.2, -45.04, 13.8, 4.6, 0.25)
    hdmi.box("gold", -45.0, TOP + 2.0, -45.17, 11.4, 0.6, 0.05)
    hdmi.box("dark_metal", -45.0, TOP + 6.4, -41.2, 13.6, 0.2, 10.4)

    # USB 2.0 host
    usb = g.group("usb2_host")
    usb.box("silver", -8.0, TOP, -40.2, 14.0, 6.8, 13.0)
    usb.box("black", -8.0, TOP + 1.2, -45.04, 12.2, 4.6, 0.25)
    usb.box("usb_black", -8.0, TOP + 2.2, -41.0, 11.0, 1.8, 6.0)
    usb.box("silver", -8.0, TOP + 6.8, -40.2, 13.0, 0.16, 11.0)

    # microSD
    sd = g.group("microsd")
    sd.box("silver", -47.5, TOP, 33.0, 14.5, 3.2, 15.0)
    sd.box("black", -55.04, TOP + 0.5, 33.0, 0.25, 1.2, 13.2)
    sd.box("dark_metal", -47.0, TOP + 3.2, 33.0, 12.0, 0.15, 12.0)

    # M.2 M-key socket + 2280 NVMe card
    m2 = g.group("m2_nvme")
    m2.box("black", 37.0, TOP, -41.0, 22.0, 3.6, 4.6)
    m2.box("gold", 37.0, TOP + 3.6, -41.0, 19.0, 0.12, 0.8)
    m2.rounded_rect("pcb_m2", 37.0, 1.3, 22.0, 80.0, 3.8, 4.7, 1.2)
    # card components
    m2.box("chip", 37.0, 4.7, 8.0, 11.0, 1.0, 12.0)
    m2.box("chip2", 37.0, 5.7, 8.0, 6.5, 0.18, 7.0)
    m2.box("chip", 37.0, 4.7, -19.0, 12.0, 1.1, 14.0)
    m2.box("chip", 37.0, 4.7, 27.0, 12.0, 1.1, 14.0)
    m2.box("white", 37.0, 5.82, -19.0, 8.0, 0.03, 4.0)
    m2.box("gold", 37.0, 4.72, -35.5, 14.0, 0.08, 4.0)
    for z in (1.0, 35.0):
        m2.cylinder("steel", 37.0, z, 2.0, TOP, 3.8, 16)
        m2.cylinder("silver", 37.0, z, 2.7, 4.7, 5.0, 18)
        m2.cylinder("black", 37.0, z, 1.2, 5.0, 5.25, 12)

    # CR2032 holder, VSEL switch, profile jumpers, debug header
    prof = g.group("profile_headers")
    prof.cylinder("black", -8.0, 35.0, 9.2, TOP, TOP + 2.6, 28)
    prof.cylinder("silver", -8.0, 35.0, 8.5, TOP + 2.6, TOP + 5.8, 28)
    prof.cylinder("gold", -8.0, 35.0, 2.2, TOP + 5.8, TOP + 5.95, 18)
    prof.box("silver", -8.0, TOP + 5.8, 25.8, 6.0, 0.8, 1.2)
    # SW1 VSEL (3-position)
    prof.box("black", 7.2, TOP, 36.8, 11.0, 4.8, 5.4)
    prof.box("white", 5.2, TOP + 4.8, 36.8, 3.2, 1.5, 3.0)
    for dx, mat in ((-4.0, "dark_metal"), (0.0, "led_green"), (4.0, "led_amber")):
        prof.box(mat, 7.2 + dx, TOP + 4.8, 34.3, 1.0, 0.35, 0.8)
    # JP1..JP3 2-pin headers (open)
    for z in (27.6, 30.6):
        prof.box("black", 9.0, TOP, z, 5.2, 2.4, 2.4)
        for dx in (-1.25, 1.25):
            prof.box("gold", 9.0 + dx, TOP + 2.4, z, 0.65, 2.6, 0.65)
    # 4-pin debug header
    prof.box("black", 7.0, TOP, 42.2, 10.4, 2.4, 2.4)
    for k in range(4):
        prof.box("gold", 7.0 - 3.6 + k * 2.4, TOP + 2.4, 42.2, 0.65, 2.4, 0.65)
    # Pi-only boot recovery button (DNP, shown fitted for concept)
    prof.cylinder("black", -2.0, 42.0, 2.8, TOP, TOP + 1.8, 20)
    prof.cylinder("button_red", -2.0, 42.0, 1.8, TOP + 1.8, TOP + 3.2, 20)

    g.save(str(MODELS / "carrier.glb"), "carrier")


def keepouts():
    # module outline + mounting-hole marks
    # Frames sit just above the 4.0 mm sockets so they read as annotation overlays on the
    # carrier top rather than being hidden by the connector bodies.
    YF = TOP + 2.55
    g = Glb(); k = g.group("keepout_module_outline")
    k.frame("keepout_cyan", MOD_X, MOD_Z, MOD_W, MOD_D, YF, 0.9, 0.7)
    for x in (MOD_X - MOD_W / 2 + 3.5, MOD_X + MOD_W / 2 - 3.5):
        for z in (MOD_Z - MOD_D / 2 + 3.5, MOD_Z + MOD_D / 2 - 3.5):
            k.ring("keepout_cyan", x, z, 3.0, 2.1, YF, YF + 0.5, 22)
    g.save(str(MODELS / "keepout-module-outline.glb"), "keepout_module_outline")

    # candidate antenna keepout at the module left end
    g = Glb(); k = g.group("keepout_antenna")
    ax, az, aw, ad = MOD_X - MOD_W / 2 + 6.0, MOD_Z, 12.0, MOD_D
    k.frame("keepout_amber", ax, az, aw, ad, YF + 0.05, 0.85, 0.55)
    g.save(str(MODELS / "keepout-antenna.glb"), "keepout_antenna")

    # third-connector site under the Radxa J1
    g = Glb(); k = g.group("keepout_j3_site")
    k.frame("keepout_red", J3_X, J3_Z, 6.6, 26.0, YF + 0.1, 0.95, 0.6)
    g.save(str(MODELS / "keepout-j3-site.glb"), "keepout_j3_site")


def j3_optional():
    g = Glb()
    s = g.group("j3_socket")
    s.box("black", J3_X, TOP, J3_Z, 3.4, 2.3, 23.0)
    s.box("dark_metal", J3_X, TOP + 2.3, J3_Z, 2.8, 0.12, 22.0)
    for dx in (-0.85, 0.85):
        s.box("gold", J3_X + dx, TOP + 2.42, J3_Z, 0.45, 0.08, 21.0)
    s.box("white", J3_X + 1.9, TOP + 0.4, J3_Z - 11.4, 0.6, 0.6, 0.9)

    u = g.group("j3_usb3_port")
    u.box("silver", 6.8, TOP, -40.2, 14.0, 7.0, 13.0)
    u.box("black", 6.8, TOP + 1.2, -45.04, 12.2, 4.7, 0.25)
    u.box("usb_blue", 6.8, TOP + 2.2, -41.0, 11.0, 1.8, 6.0)
    u.box("silver", 6.8, TOP + 7.0, -40.2, 13.0, 0.16, 11.0)
    u.box("usb_blue", 6.8, TOP + 7.16, -43.0, 10.4, 0.06, 2.0)
    g.save(str(MODELS / "j3-optional.glb"), "j3_optional")


MODULE_STYLE = {
    "raspberry-pi-cm4": dict(pcb="pcb_pi", third=False, shield=True, wireless=True, mem=True),
    "raspberry-pi-cm5": dict(pcb="pcb_pi", third=False, shield=True, wireless=True, mem=True),
    "radxa-cm5": dict(pcb="pcb_radxa", third=True, shield=True, wireless=True, mem=True),
    "radxa-cm5-lite": dict(pcb="pcb_radxa", third=True, shield=True, wireless=True, mem=True),
    "radxa-cm3": dict(pcb="pcb_radxa_cm3", third=True, shield=True, wireless=True, mem=True),
    "armsom-cm5": dict(pcb="pcb_armsom", third=False, shield=True, wireless=True, mem=True),
    "libre-alta": dict(pcb="pcb_libre", third=False, shield=False, wireless=False, mem=True),
    "libre-solitude": dict(pcb="pcb_libre", third=False, shield=False, wireless=False, mem=True),
    "pine64-soquartz": dict(pcb="pcb_soquartz", third=False, shield=True, wireless=True, mem=True),
}


def module(module_id: str):
    st = MODULE_STYLE[module_id]
    g = Glb(); m = g.group(f"module_{module_id}")
    m.rounded_rect(st["pcb"], MOD_X, MOD_Z, MOD_W, MOD_D, MOD_BOT, MOD_TOP, 2.0)
    # underside mezzanine connectors (2×100-pin)
    for z in (MOD_Z - 15.0, MOD_Z + 15.0):
        m.box("black", MOD_X, TOP + 2.3, z, 22.5, 1.7, 3.3)
        m.box("dark_metal", MOD_X, MOD_BOT - 0.1, z, 21.4, 0.12, 2.6)
    # optional Radxa third connector J1
    if st["third"]:
        m.box("black", J3_X, TOP + 2.3, J3_Z, 3.3, 1.7, 22.5)
        m.box("dark_metal", J3_X, MOD_BOT - 0.1, J3_Z, 2.6, 0.12, 21.4)
        m.box("white", J3_X - 1.9, MOD_TOP + 0.02, J3_Z - 10.2, 0.6, 0.05, 2.6)
    # mounting holes
    for x in (MOD_X - MOD_W / 2 + 3.5, MOD_X + MOD_W / 2 - 3.5):
        for z in (MOD_Z - MOD_D / 2 + 3.5, MOD_Z + MOD_D / 2 - 3.5):
            m.ring("gold", x, z, 2.6, 1.9, MOD_TOP + 0.02, MOD_TOP + 0.07, 22)
            m.cylinder("black", x, z, 1.55, MOD_TOP - 0.02, MOD_TOP + 0.1, 18)
    # top-side components
    y = MOD_TOP
    if st["shield"]:
        m.box("silver", -16.0, y, 7.0, 17.0, 2.0, 14.0)
        m.box("dark_metal", -16.0, y + 2.0, 7.0, 14.6, 0.18, 11.6)
        m.box("chip", -30.0, y, 7.0, 6.5, 0.9, 6.5)
        m.box("chip", -29.0, y, 19.0, 5.5, 0.8, 5.5)
        m.box("chip", -1.0, y, 18.5, 6.0, 0.8, 7.5)
        m.box("chip2", 8.0, y, 15.8, 3.0, 0.5, 3.0)
    else:
        # Libre: SoC + RAM without a shield can
        m.box("chip", -16.0, y, 7.0, 12.0, 1.0, 12.0)
        m.box("silver", -16.0, y + 1.0, 7.0, 9.5, 0.25, 9.5)
        m.box("chip", -28.0, y, 18.5, 8.0, 0.9, 10.0)
        m.box("chip", -1.0, y, 18.5, 8.0, 0.9, 10.0)
    if st["mem"]:
        m.box("chip2", -24.5, y, 18.5, 5.0, 0.75, 6.0)
        m.box("chip2", -8.0, y, 18.5, 5.0, 0.75, 6.0)
    # small passives
    for (dx, dz) in ((-22.5, 10.5), (-20.5, 10.5), (-18.5, 10.5), (-16.5, 10.5), (-14.5, 10.5),
                     (-4.0, 11.0), (-2.0, 11.0), (0.0, 11.0), (4.0, 22.0), (6.0, 22.0), (-36.0, 8.0), (-36.0, 11.0)):
        m.box("ceramic", dx, y, dz, 1.4, 0.5, 0.8)
    # an accent stripe on the module PCB
    m.box("white", -38.0, y + 0.02, 21.0, 6.0, 0.05, 0.7)
    # U.FL connectors on wireless modules
    if st["wireless"]:
        for x, z in ((-39.0, -10.0), (-35.0, -10.0)):
            m.cylinder("silver", x, z, 1.35, y, y + 0.9, 18)
            m.cylinder("gold", x, z, 0.55, y + 0.9, y + 1.05, 12)
    g.save(str(MODELS / f"module-{module_id}.glb"), f"module_{module_id}")


def main():
    MODELS.mkdir(parents=True, exist_ok=True)
    carrier(); keepouts(); j3_optional()
    for mid in MODULE_STYLE:
        module(mid)
    print(f"Wrote {1 + 3 + 1 + len(MODULE_STYLE)} GLBs to {MODELS}")


if __name__ == "__main__":
    main()
