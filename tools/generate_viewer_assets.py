#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Generate the mechanical-concept GLBs and viewer download bundle for the universal carrier.

These are first-party concept models for communication, not vendor CAD and not a routed PCB.
All coordinates are millimetres in the model code; GLB output is in metres, Y-up.
Run from the repo root after tools/build_matrix.py:
    python tools/generate_viewer_assets.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from concept_layout import (  # noqa: E402
    ANT_D, ANT_W, ANT_X, ANT_Z, BARREL_X, BARREL_Z, BOARD_R, BOOT_X, BOOT_Z, BUCK_CTRL_X,
    BUCK_IND_X, BUCK_Z, BULK_CAPS, BULK_R, CARRIER_D, CARRIER_W, COIN_R, COIN_X, COIN_Z,
    DEBUG_X, DEBUG_Z, ETH_X, ETH_Z, HDMI_X, HDMI_Z, IO_BACK_Z, J3_D, J3_W, J3_X, J3_Z,
    JUMPER_X, JUMPERS, KEEPOUT_Y, M2_CARD_BOT, M2_CARD_L, M2_CARD_TOP, M2_CARD_W, M2_SCREW_Z,
    M2_SOCKET_Z, M2_X, M2_Z, MOD_BOT, MOD_D, MOD_HOLE_R_IN, MOD_HOLE_R_OUT, MOD_HOLES, MOD_R,
    MOD_TH, MOD_TOP, MOD_W, MOD_X, MOD_Z, MODULE_LAYOUTS, MOUNT_HOLES, MOUNT_R_IN, MOUNT_R_OUT,
    PCB_T, SD_D, SD_W, SD_X, SD_Z, SOCKET_D, SOCKET_W, SOCKET_Z, TOP, USB2_X, USB2_Z, USB3_X,
    USB3_Z, VSEL_X, VSEL_Z, debug_pin_xs, jumper_pin_xs,
)
from concept_surface import (  # noqa: E402
    carrier_bottom_png, carrier_top_png, m2_card_png, module_bottom_png, module_top_png,
)
from mini_glb import Glb  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"

MODULE_STYLE = {
    "raspberry-pi-cm4": dict(pcb="pcb_pi", pcb_hex="#237a48", third=False, wireless=True, layout="wireless",
                              label="RASPBERRY PI CM4", sub="BCM2711 - 55 x 40 mm - CONCEPT OVERLAY"),
    "raspberry-pi-cm5": dict(pcb="pcb_pi", pcb_hex="#237a48", third=False, wireless=True, layout="wireless",
                              label="RASPBERRY PI CM5", sub="BCM2712 - 55 x 40 mm - CONCEPT OVERLAY"),
    "radxa-cm5": dict(pcb="pcb_radxa", pcb_hex="#145848", third=True, wireless=True, layout="wireless",
                      label="RADXA CM5", sub="RK3588S2 - 55 x 40 mm - CONCEPT OVERLAY"),
    "radxa-cm5-lite": dict(pcb="pcb_radxa", pcb_hex="#145848", third=True, wireless=True, layout="wireless",
                           label="RADXA CM5 LITE", sub="RK3582 - 55 x 40 mm - CONCEPT OVERLAY"),
    "radxa-cm3": dict(pcb="pcb_radxa_cm3", pcb_hex="#174c69", third=True, wireless=True, layout="wireless",
                      label="RADXA CM3", sub="RK3566 - 55 x 40 mm - CONCEPT OVERLAY"),
    "armsom-cm5": dict(pcb="pcb_armsom", pcb_hex="#19384f", third=False, wireless=True, layout="wireless",
                       label="ARMSOM CM5", sub="RK3576 - 55 x 40 mm - CONCEPT OVERLAY"),
    "libre-alta": dict(pcb="pcb_libre", pcb_hex="#1c2026", third=False, wireless=False, layout="libre",
                       label="LIBRE COMPUTER ALTA", sub="A311D - 55 x 40 mm - CONCEPT OVERLAY"),
    "libre-solitude": dict(pcb="pcb_libre", pcb_hex="#1c2026", third=False, wireless=False, layout="libre",
                           label="LIBRE COMPUTER SOLITUDE", sub="S905D3 - 55 x 40 mm - CONCEPT OVERLAY"),
    "pine64-soquartz": dict(pcb="pcb_soquartz", pcb_hex="#1a4678", third=False, wireless=True, layout="wireless",
                            label="PINE64 SOQUARTZ", sub="RK3566 - 55 x 40 mm - CONCEPT OVERLAY"),
}


# ------------------------------------------------------------------ small component helpers
def smd(m, x, z, y, w=1.2, d=0.6, h=0.45, mat="ceramic"):
    m.box(mat, x, y, z, w, h, d)
    for dx in (-(w / 2 - 0.12), w / 2 - 0.12):
        m.box("silver", x + dx, y - 0.01, z, 0.24, h + 0.04, d + 0.04)


def chip(m, x, z, y, w, d, h=0.85, mat="chip", pins=True, pin_count=4):
    m.box(mat, x, y, z, w, h, d)
    m.box("chip_mark", x - w * 0.14, y + h, z - d * 0.12, w * 0.34, 0.025, d * 0.22)
    m.cylinder("white", x - w / 2 + 0.55, z - d / 2 + 0.55, 0.16, y + h, y + h + 0.03, 10)
    if pins:
        n = pin_count
        for i in range(n):
            t = -0.5 + (i + 0.5) / n
            for sx in (-1, 1):
                m.box("gold", x + sx * (w / 2 + 0.10), y, z + t * (d - 0.8), 0.26, 0.24, 0.18)
            for sz in (-1, 1):
                m.box("gold", x + t * (w - 0.8), y, z + sz * (d / 2 + 0.10), 0.18, 0.24, 0.26)


def shield_can(m, cx, cz, w, d, y, h=2.0):
    m.rounded_rect("silver", cx, cz, w, d, y, y + h, 0.8, segs=5)
    m.rounded_rect("steel", cx, cz, w - 0.7, d - 0.7, y + h, y + h + 0.07, 0.55, segs=5)
    # stamped vent dots
    for ix in (-1, 0, 1):
        for iz in (-1, 0, 1):
            m.cylinder("dark_metal", cx + ix * w * 0.24, cz + iz * d * 0.24, 0.17, y + h + 0.07, y + h + 0.095, 10)
    # solder tabs around the perimeter
    for t in (-0.32, 0.0, 0.32):
        for sz in (-1, 1):
            m.box("silver", cx + t * w, y - 0.02, cz + sz * (d / 2 + 0.12), 1.2, 0.28, 0.5)
        for sx in (-1, 1):
            m.box("silver", cx + sx * (w / 2 + 0.12), y - 0.02, cz + t * d, 0.5, 0.28, 1.2)


def ufl(m, x, z, y):
    m.cylinder("black", x, z, 1.72, y, y + 0.14, 18)
    m.ring("silver", x, z, 1.55, 0.95, y + 0.14, y + 0.62, 22)
    m.cylinder("gold", x, z, 0.55, y + 0.14, y + 0.78, 14)


def bulk_cap(m, x, z, y, r=BULK_R, h=5.4):
    m.cylinder("black", x, z, r + 0.22, y, y + 0.45, 26)
    m.cylinder("silver", x, z, r, y + 0.45, y + h, 26)
    m.cylinder("dark_metal", x, z, r * 0.82, y + h, y + h + 0.06, 24)
    m.box("black", x, y + h + 0.06, z - r * 0.52, r * 0.95, 0.03, r * 0.34)
    m.cylinder("silver", x, z, r * 0.22, y + h + 0.06, y + h + 0.09, 14)


def inductor(m, x, z, y, s=6.0, h=4.0):
    m.rounded_rect("inductor", x, z, s, s, y, y + h, 0.6, segs=4)
    m.rounded_rect("inductor_top", x, z, s * 0.82, s * 0.82, y + h, y + h + 0.14, 0.45, segs=4)
    for sx in (-1, 1):
        m.box("silver", x + sx * (s / 2 - 0.22), y, z, 0.44, 0.34, s * 0.86)
    m.box("chip_mark", x, y + h + 0.14, z, s * 0.34, 0.025, 0.5)


def tact_button(m, x, z, y):
    m.rounded_rect("black", x, z, 4.4, 4.4, y, y + 1.2, 0.4, segs=4)
    m.rounded_rect("silver", x, z, 3.6, 3.6, y + 1.2, y + 2.0, 0.35, segs=4)
    m.cylinder("button_red", x, z, 1.2, y + 2.0, y + 3.0, 20)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box("silver", x + sx * 2.2, y, z + sz * 2.2, 0.6, 0.5, 0.6)


def pin_header(m, x, z, y, count, along="x", pitch=2.54, housing_h=2.5, pin_h=2.6):
    span = pitch * (count - 1)
    if along == "x":
        m.rounded_rect("black", x, z, span + 2.5, 2.5, y, y + housing_h, 0.35, segs=4)
        xs = [x - span / 2 + i * pitch for i in range(count)]
        for px in xs:
            m.box("gold", px, y + housing_h, z, 0.65, pin_h, 0.65)
        m.cylinder("white", xs[0], z - 0.85, 0.22, y + housing_h, y + housing_h + 0.04, 10)
    else:
        m.rounded_rect("black", x, z, 2.5, span + 2.5, y, y + housing_h, 0.35, segs=4)
        zs = [z - span / 2 + i * pitch for i in range(count)]
        for pz in zs:
            m.box("gold", x, y + housing_h, pz, 0.65, pin_h, 0.65)
        m.cylinder("white", x - 0.85, zs[0], 0.22, y + housing_h, y + housing_h + 0.04, 10)


def mezz_socket(m, cx, cz, y0, w, d, h=2.5, along="x", contacts=True):
    m.rounded_rect("black", cx, cz, w, d, y0, y0 + h, 0.45, segs=4)
    if along == "x":
        m.rounded_rect("dark_metal", cx, cz, w - 1.2, d - 1.2, y0 + h, y0 + h + 0.12, 0.3, segs=4)
        if contacts:
            n = 28
            for i in range(n):
                px = cx - (w - 2.6) / 2 + (i + 0.5) * (w - 2.6) / n
                for dz in (-0.72, 0.72):
                    m.box("gold", px, y0 + h + 0.12, cz + dz, 0.42, 0.08, 0.28)
        for sx in (-1, 1):
            m.box("silver", cx + sx * (w / 2 - 0.55), y0, cz, 0.9, 0.35, d * 0.7)
        for t in (-0.3, 0.0, 0.3):
            for sz in (-1, 1):
                m.box("black", cx + t * w, y0 + h + 0.12, cz + sz * (d / 2 - 0.35), 0.5, 0.1, 0.35)
        m.cylinder("white", cx - w / 2 + 1.2, cz - d / 2 + 0.7, 0.24, y0 + h + 0.12, y0 + h + 0.16, 10)
    else:
        m.rounded_rect("dark_metal", cx, cz, w - 1.2, d - 1.2, y0 + h, y0 + h + 0.12, 0.3, segs=4)
        if contacts:
            n = 28
            for i in range(n):
                pz = cz - (d - 2.6) / 2 + (i + 0.5) * (d - 2.6) / n
                for dx in (-0.72, 0.72):
                    m.box("gold", cx + dx, y0 + h + 0.12, pz, 0.28, 0.08, 0.42)
        for sz in (-1, 1):
            m.box("silver", cx, y0, cz + sz * (d / 2 - 0.55), w * 0.7, 0.35, 0.9)
        for t in (-0.3, 0.0, 0.3):
            for sx in (-1, 1):
                m.box("black", cx + sx * (w / 2 - 0.35), y0 + h + 0.12, cz + t * d, 0.35, 0.1, 0.5)
        m.cylinder("white", cx - w / 2 + 0.7, cz - d / 2 + 1.2, 0.24, y0 + h + 0.12, y0 + h + 0.16, 10)


def module_connector(m, cx, cz, y_bottom, w, d, h=1.15, along="x"):
    m.rounded_rect("black", cx, cz, w, d, y_bottom, y_bottom + h, 0.35, segs=4)
    if along == "x":
        m.rounded_rect("dark_metal", cx, cz, w - 1.2, d - 1.2, y_bottom - 0.08, y_bottom, 0.25, segs=4)
        n = 24
        for i in range(n):
            px = cx - (w - 2.4) / 2 + (i + 0.5) * (w - 2.4) / n
            for dz in (-0.65, 0.65):
                m.box("gold", px, y_bottom - 0.16, cz + dz, 0.4, 0.08, 0.26)
        for sx in (-1, 1):
            m.box("silver", cx + sx * (w / 2 - 0.5), y_bottom + h - 0.3, cz, 0.8, 0.3, d * 0.7)
    else:
        m.rounded_rect("dark_metal", cx, cz, w - 1.2, d - 1.2, y_bottom - 0.08, y_bottom, 0.25, segs=4)
        n = 24
        for i in range(n):
            pz = cz - (d - 2.4) / 2 + (i + 0.5) * (d - 2.4) / n
            for dx in (-0.65, 0.65):
                m.box("gold", cx + dx, y_bottom - 0.16, pz, 0.26, 0.08, 0.4)
        for sz in (-1, 1):
            m.box("silver", cx, y_bottom + h - 0.3, cz + sz * (d / 2 - 0.5), w * 0.7, 0.3, 0.8)


# ------------------------------------------------------------------ connector models
def usb_a(m, cx, z_back, y0, blue=False):
    w, depth, h = 13.6, 11.8, 7.0
    zc = z_back + depth / 2
    wall = 0.42
    # hollow shell
    m.box("silver", cx, y0 + h - wall, zc, w, wall, depth)
    m.box("silver", cx, y0 + 0.04, zc, w, wall, depth)
    for sx in (-1, 1):
        m.box("silver", cx + sx * (w / 2 - wall / 2), y0 + 0.04, zc, wall, h - 0.04, depth)
    m.box("silver", cx, y0 + 0.04, z_back + depth - 0.25, w - 2 * wall, h - 0.04, 0.25)
    # front flange lips
    m.box("silver", cx, y0 + h - 0.55, z_back + 0.22, w + 0.2, 0.55, 0.44)
    m.box("silver", cx, y0, z_back + 0.22, w + 0.2, 0.5, 0.44)
    for sx in (-1, 1):
        m.box("silver", cx + sx * (w / 2 - 0.2), y0 + 0.1, z_back + 0.22, 0.4, h - 0.2, 0.44)
    # dark interior back wall
    m.box("black", cx, y0 + 0.45, z_back + depth - 0.55, w - 2 * wall - 0.1, h - 0.9, 0.3)
    # tongue
    tongue_mat = "usb_blue" if blue else "usb_black"
    m.box(tongue_mat, cx, y0 + 2.35, z_back + 5.8, 11.2, 2.0, 9.8)
    for dx in (-3.6, -1.2, 1.2, 3.6):
        m.box("gold", cx + dx, y0 + 4.35, z_back + 2.2, 0.72, 0.08, 2.2)
    # shell top details
    for dx in (-4.2, 4.2):
        m.box("dark_metal", cx + dx, y0 + h, zc - 0.4, 0.24, 0.035, depth - 2.4)
    m.box("steel", cx, y0 + h, z_back + 2.0, 5.0, 0.04, 1.2)
    if blue:
        m.box("usb_blue", cx, y0 + h - 0.02, z_back + 0.42, 11.8, 0.1, 0.5)
    for sx in (-1, 1):
        for zz in (z_back + 3.2, z_back + 8.2):
            m.box("silver", cx + sx * (w / 2 + 0.02), y0 + 1.4, zz, 0.12, 1.8, 1.2)


def hdmi(m, cx, z_back, y0):
    w, depth, h = 15.0, 11.0, 6.4
    zc = z_back + depth / 2
    m.rounded_rect("silver", cx, zc, w, depth, y0 + 0.15, y0 + 5.2, 0.5, segs=4)
    m.rounded_rect("silver", cx, zc - 0.3, w - 0.8, depth - 1.2, y0 + 5.2, y0 + 6.0, 0.4, segs=4)
    m.box("steel", cx, y0 + 6.0, zc - 0.4, w - 1.8, 0.32, depth - 2.0)
    # front flange
    m.box("silver", cx, y0, z_back + 0.22, w + 0.2, h, 0.44)
    # black trapezoid opening on the back face
    yb = y0 + 1.15
    top_w, bot_w, oh = 12.6, 10.4, 4.2
    pts = [(cx - bot_w / 2, yb), (cx + bot_w / 2, yb), (cx + top_w / 2, yb + oh), (cx - top_w / 2, yb + oh)]
    m.prism_xy("black", pts, z_back - 0.03, z_back + 0.02)
    # contacts inside the opening
    for i in range(8):
        px = cx - 3.85 + i * 1.1
        m.box("gold", px, yb + 0.25, z_back - 0.055, 0.55, 0.5, 0.06)
    m.box("dark_metal", cx, yb + oh - 0.35, z_back - 0.05, 3.2, 0.35, 0.06)
    # top shell seam and dimples
    m.box("dark_metal", cx, y0 + 6.32, zc - 0.4, 0.22, 0.035, depth - 2.6)
    for dx in (-4.2, 4.2):
        m.box("dark_metal", cx + dx, y0 + 6.32, zc - 0.4, 1.0, 0.035, 0.5)
    for sx in (-1, 1):
        for zz in (z_back + 2.8, z_back + 7.8):
            m.box("silver", cx + sx * (w / 2 + 0.02), y0 + 1.2, zz, 0.12, 1.6, 1.0)


def magjack(m, cx, z_back, y0):
    w, depth, h = 16.0, 12.0, 13.0
    zc = z_back + depth / 2
    m.rounded_rect("silver", cx, zc, w, depth, y0 + 0.15, y0 + 12.5, 0.6, segs=5)
    m.rounded_rect("steel", cx, zc - 0.2, w - 0.7, depth - 0.8, y0 + 12.5, y0 + 13.0, 0.45, segs=5)
    # front flange
    m.box("silver", cx, y0, z_back + 0.2, w + 0.2, 13.0, 0.4)
    # RJ45 opening on the back face
    ow, oh = 12.0, 7.4
    oy = y0 + 1.4
    m.box("black", cx, oy, z_back - 0.025, ow, oh, 0.05)
    m.box("usb_black", cx, oy + 0.2, z_back - 0.045, ow - 0.5, oh - 0.4, 0.04)
    # 8 contacts along the top of the cavity
    for i in range(8):
        px = cx - 3.85 + i * 1.1
        m.box("gold", px, oy + oh - 1.15, z_back - 0.07, 0.55, 1.0, 0.05)
    # latch notch
    m.box("silver", cx, oy - 0.05, z_back - 0.07, 3.2, 0.55, 0.06)
    # top shell details: seam, embossed plate, DNP LED windows
    for dx in (-3.4, 3.4):
        m.box("dark_metal", cx + dx, y0 + 13.0, zc - 0.2, 0.22, 0.035, depth - 2.6)
    m.box("steel", cx, y0 + 13.0, zc - 0.2, 6.2, 0.04, 3.4)
    for dx, mat in ((-5.2, "dark_metal"), (5.2, "dark_metal")):
        m.box("black", cx + dx, y0 + 12.95, z_back + 1.7, 2.4, 0.12, 1.2)
        m.box(mat, cx + dx, y0 + 13.07, z_back + 1.7, 1.9, 0.05, 0.75)
    for sx in (-1, 1):
        for zz in (z_back + 2.6, z_back + 6.0, z_back + 9.4):
            m.box("silver", cx + sx * (w / 2 + 0.02), y0 + 1.0, zz, 0.12, 2.2, 1.2)


def barrel_jack(m, cx, z_back, y0):
    w, depth, h = 8.8, 10.6, 10.8
    zc = z_back + depth / 2
    m.rounded_rect("black", cx, zc, w, depth, y0, y0 + h, 0.8, segs=5)
    m.rounded_rect("plastic", cx, zc - 0.4, w - 1.2, depth - 1.8, y0 + h, y0 + h + 0.55, 0.6, segs=4)
    m.box("dark_metal", cx, y0 + h + 0.55, zc - 0.4, 4.0, 0.04, 1.0)
    # metal back plate with circular bore and centre pin
    m.box("silver", cx, y0 + 0.3, z_back + 0.16, w, h - 0.6, 0.32)
    cy = y0 + 5.4
    m.ring_between("silver", (cx, cy, z_back - 0.08), (cx, cy, z_back + 0.34), 4.15, 3.35, 26)
    m.cylinder_between("black", (cx, cy, z_back - 0.05), (cx, cy, z_back + 0.36), 3.35, 26)
    m.cylinder_between("gold", (cx, cy, z_back - 0.28), (cx, cy, z_back + 0.42), 0.95, 16)
    for sx in (-1, 1):
        m.box("silver", cx + sx * (w / 2 + 0.02), y0 + 0.2, zc, 0.12, 1.2, 2.2)


def microsd(m, cx, cz, y0):
    w, d = SD_W, SD_D
    m.rounded_rect("silver", cx, cz, w, d, y0 + 0.05, y0 + 1.85, 0.5, segs=5)
    m.rounded_rect("steel", cx, cz, w - 0.6, d - 0.8, y0 + 1.85, y0 + 1.95, 0.4, segs=5)
    for dx in (-2.8, 2.8):
        m.box("dark_metal", cx + dx, y0 + 1.95, cz, 0.2, 0.035, d - 4.0)
    for dz in (-3.4, 3.4):
        m.box("silver", cx, y0 + 1.95, cz + dz, w - 2.4, 0.04, 0.35)
    # card slot on the left edge
    m.box("black", cx - w / 2 - 0.02, y0 + 0.45, cz, 0.16, 0.9, d - 2.2)
    m.box("dark_metal", cx - w / 2 - 0.16, y0 + 0.55, cz, 0.22, 0.55, d - 2.8)
    for dz in (-d / 2 + 0.9, d / 2 - 0.9):
        m.box("silver", cx, y0, cz + dz, w * 0.7, 0.3, 0.8)


def m2_socket(m, cx, cz, y0):
    w, d, h = 22.0, 4.5, 3.8
    m.rounded_rect("black", cx, cz, w, d, y0, y0 + h, 0.45, segs=4)
    m.rounded_rect("dark_metal", cx, cz, w - 1.4, d - 1.6, y0 + h, y0 + h + 0.14, 0.3, segs=4)
    for dz in (-1.15, 1.15):
        m.box("gold", cx, y0 + h + 0.14, cz + dz, w - 3.0, 0.06, 0.32)
    for sx in (-1, 1):
        m.box("silver", cx + sx * (w / 2 - 0.55), y0, cz, 0.9, 0.35, d * 0.72)
    m.cylinder("white", cx - w / 2 + 1.2, cz - d / 2 + 0.8, 0.24, y0 + h + 0.14, y0 + h + 0.18, 10)


def m2_card(m, g):
    x0, x1 = M2_X - M2_CARD_W / 2, M2_X + M2_CARD_W / 2
    z0, z1 = M2_Z - M2_CARD_L / 2, M2_Z + M2_CARD_L / 2
    m.rounded_rect("pcb_m2", M2_X, M2_Z, M2_CARD_W, M2_CARD_L, M2_CARD_BOT, M2_CARD_TOP, 1.2, segs=6)
    m.textured_plane_y("tex_m2_card", x0, x1, z0, z1, M2_CARD_TOP + 0.015, up=True)
    y = M2_CARD_TOP
    # controller, two NAND packages, PMIC
    chip(m, M2_X, 8.0, y, 12.0, 12.0, h=1.0, mat="chip", pins=False)
    m.box("chip_mark", M2_X, y + 1.0, 8.0, 5.0, 0.025, 3.0)
    for cz in (-17.0, 28.0):
        chip(m, M2_X, cz, y, 12.0, 14.0, h=1.1, mat="chip", pins=False)
        m.box("chip_mark", M2_X, y + 1.1, cz, 4.6, 0.025, 5.2)
    chip(m, 31.0, 17.5, y, 3.8, 3.8, h=0.8, mat="chip", pins=True, pin_count=3)
    for px, pz in ((28.0, 4.0), (28.0, 8.0), (28.0, 12.0), (45.2, 4.0), (45.2, 8.0), (45.2, 12.0),
                   (28.0, -20.0), (45.2, -20.0), (28.0, 25.0), (45.2, 25.0)):
        smd(m, px, pz, y, 1.2, 0.6, 0.45, "ceramic" if int(abs(px) + abs(pz)) % 2 else "resistor")
    # retention standoff and screw at the 2280 position
    m.cylinder("steel", M2_X, M2_SCREW_Z, 2.3, TOP, M2_CARD_BOT, 22)
    m.ring("gold", M2_X, M2_SCREW_Z, 2.6, 1.6, M2_CARD_TOP, M2_CARD_TOP + 0.04, 22)
    m.cylinder("silver", M2_X, M2_SCREW_Z, 2.0, M2_CARD_TOP + 0.04, M2_CARD_TOP + 0.55, 22)
    m.box("dark_metal", M2_X, M2_CARD_TOP + 0.55, M2_SCREW_Z, 2.8, 0.06, 0.42)
    m.box("dark_metal", M2_X, M2_CARD_TOP + 0.55, M2_SCREW_Z, 0.42, 0.06, 2.8)
    m.cylinder("black", M2_X, M2_SCREW_Z, 0.42, M2_CARD_TOP + 0.55, M2_CARD_TOP + 0.62, 12)


# ------------------------------------------------------------------ carrier
def carrier():
    g = Glb()
    g.add_texture_material("tex_carrier_top", "carrier_top", carrier_top_png(), metal=0.05, rough=0.56)
    g.add_texture_material("tex_carrier_bottom", "carrier_bottom", carrier_bottom_png(), metal=0.05, rough=0.58)
    g.add_texture_material("tex_m2_card", "m2_card_top", m2_card_png(), metal=0.05, rough=0.55)

    # PCB substrate + textured top/bottom surfaces
    pcb = g.group("carrier_pcb")
    pcb.rounded_rect("pcb_edge", 0, 0, CARRIER_W, CARRIER_D, 0, PCB_T, BOARD_R, segs=8)
    pcb.textured_plane_y("tex_carrier_top", -CARRIER_W / 2, CARRIER_W / 2, -CARRIER_D / 2, CARRIER_D / 2,
                         TOP + 0.015, up=True)
    pcb.textured_plane_y("tex_carrier_bottom", -CARRIER_W / 2, CARRIER_W / 2, -CARRIER_D / 2, CARRIER_D / 2,
                         -0.015, up=False)

    # mounting holes: gold land both sides, dark bore
    mh = g.group("mounting_hardware")
    for x, z in MOUNT_HOLES:
        mh.ring("gold", x, z, MOUNT_R_OUT, MOUNT_R_IN, TOP, TOP + 0.05, 28)
        mh.ring("gold", x, z, MOUNT_R_OUT, MOUNT_R_IN, -0.05, 0.0, 28)
        mh.cylinder("black", x, z, MOUNT_R_IN - 0.02, -0.06, TOP + 0.06, 24)

    # main 100-pin mezzanine sockets
    sock = g.group("module_sockets")
    for z in SOCKET_Z:
        mezz_socket(sock, MOD_X, z, TOP, SOCKET_W, SOCKET_D, h=2.5, along="x")

    # power input, protection, three buck channels and bulk capacitors
    pwr = g.group("power_input_and_regulators")
    barrel_jack(pwr, BARREL_X, IO_BACK_Z, TOP)
    for bx, bz in BULK_CAPS:
        bulk_cap(pwr, bx, bz, TOP)
    # input fuse / TVS / filter
    pwr.box("white", 15.6, TOP, -31.0, 3.2, 1.2, 2.2)
    for dx in (-1.45, 1.45):
        pwr.box("silver", 15.6 + dx, TOP, -31.0, 0.3, 1.25, 2.3)
    chip(pwr, 20.0, -31.0, TOP, 3.0, 2.5, h=1.0, mat="chip", pins=True, pin_count=3)
    smd(pwr, 23.2, -31.0, TOP, 1.6, 1.0, 0.6, "ceramic")
    for z in BUCK_Z:
        inductor(pwr, BUCK_IND_X, z, TOP, 6.0, 4.0)
        chip(pwr, BUCK_CTRL_X, z, TOP, 3.8, 3.8, h=0.9, mat="chip", pins=True, pin_count=4)
        smd(pwr, BUCK_CTRL_X, z - 2.9, TOP, 1.6, 1.0, 0.55, "ceramic")
        smd(pwr, BUCK_CTRL_X, z + 2.9, TOP, 1.6, 1.0, 0.55, "ceramic")
        smd(pwr, BUCK_IND_X, z + 3.7, TOP, 1.6, 0.8, 0.5, "resistor")
    for bx, bz in ((22.5, 11.5), (22.5, 20.2), (14.6, 11.5), (14.6, 20.2)):
        smd(pwr, bx, bz, TOP, 1.6, 1.0, 0.55, "ceramic")
    for bx, bz in ((-30.5, 31.5), (-30.5, 40.5)):
        smd(pwr, bx, bz, TOP, 1.6, 1.0, 0.55, "ceramic")

    # Gigabit Ethernet MagJack + back-strip passives
    eth = g.group("ethernet_magjack")
    magjack(eth, ETH_X, IO_BACK_Z, TOP)
    chip(eth, -25.0, -27.6, TOP, 4.0, 3.0, h=0.85, mat="chip", pins=True, pin_count=4)
    for px, pz in ((-21.2, -28.8), (-19.0, -28.8), (-17.0, -28.8), (-21.2, -26.0), (-19.0, -26.0), (-17.0, -26.0)):
        smd(eth, px, pz, TOP, 1.2, 0.6, 0.45, "ceramic" if int(abs(px) * 10) % 2 else "resistor")
    for px in (-23.6, -22.0):
        eth.box("dark_metal", px, TOP, -25.6, 1.0, 0.5, 0.6)

    # HDMI 0 + ESD / DDC level shifting
    hd = g.group("hdmi0")
    hdmi(hd, HDMI_X, IO_BACK_Z, TOP)
    chip(hd, -42.0, -27.6, TOP, 4.0, 3.0, h=0.85, mat="chip", pins=True, pin_count=4)
    chip(hd, -37.0, -27.6, TOP, 4.0, 3.0, h=0.85, mat="chip", pins=True, pin_count=4)
    for px, pz in ((-44.0, -25.8), (-41.0, -25.8), (-38.0, -25.8), (-35.0, -25.8),
                   (-44.0, -29.4), (-39.5, -29.4), (-35.0, -29.4)):
        smd(hd, px, pz, TOP, 1.2, 0.6, 0.45, "ceramic" if int(abs(px) * 10) % 2 else "resistor")

    # USB 2.0 host + VBUS switches / ESD
    usb = g.group("usb2_host")
    usb_a(usb, USB2_X, IO_BACK_Z, TOP, blue=False)
    for px in (-7.5, 4.5):
        chip(usb, px, -27.6, TOP, 3.8, 3.0, h=0.85, mat="chip", pins=True, pin_count=4)
    for px in (-2.0, 9.5):
        chip(usb, px, -27.6, TOP, 4.0, 3.0, h=0.85, mat="chip", pins=True, pin_count=4)
    for px, pz in ((-9.5, -25.6), (-5.5, -25.6), (-1.0, -25.6), (3.0, -25.6), (7.0, -25.6), (11.5, -25.6),
                   (-9.5, -29.5), (-4.0, -29.5), (1.0, -29.5), (6.0, -29.5), (11.0, -29.5)):
        smd(usb, px, pz, TOP, 1.2, 0.6, 0.45, "ceramic" if int(abs(px) * 10) % 2 else "resistor")

    # microSD
    sd = g.group("microsd")
    microsd(sd, SD_X, SD_Z, TOP)

    # M.2 M-key socket + 2280 card
    m2 = g.group("m2_nvme")
    m2_socket(m2, M2_X, M2_SOCKET_Z, TOP)
    m2_card(m2, g)

    # CR2032 holder, VSEL switch, profile jumpers, debug header, boot button
    prof = g.group("profile_headers")
    prof.cylinder("black", COIN_X, COIN_Z, COIN_R, TOP, TOP + 1.5, 32)
    prof.cylinder("silver", COIN_X, COIN_Z, COIN_R - 1.0, TOP + 1.5, TOP + 4.6, 32)
    prof.ring("dark_metal", COIN_X, COIN_Z, COIN_R - 1.7, COIN_R - 1.95, TOP + 4.6, TOP + 4.64, 28)
    prof.box("silver", COIN_X, TOP + 4.6, COIN_Z + COIN_R - 2.2, 4.6, 0.35, 2.4)
    prof.box("silver", COIN_X + COIN_R - 1.2, TOP + 1.0, COIN_Z, 1.6, 1.2, 3.0)
    prof.box("white", COIN_X + 4.8, TOP + 4.64, COIN_Z - 4.8, 1.2, 0.04, 0.25)
    prof.box("white", COIN_X + 4.8, TOP + 4.64, COIN_Z - 4.8, 0.25, 0.04, 1.2)

    # VSEL 3-position slide switch (shown in OFF)
    prof.rounded_rect("black", VSEL_X, VSEL_Z, 10.6, 5.4, TOP, TOP + 4.2, 0.5, segs=4)
    prof.rounded_rect("dark_metal", VSEL_X, VSEL_Z, 9.8, 4.6, TOP + 4.2, TOP + 4.35, 0.35, segs=4)
    prof.box("white", VSEL_X - 3.2, TOP + 4.35, VSEL_Z, 3.0, 1.6, 2.8)
    prof.box("dark_metal", VSEL_X - 3.2, TOP + 5.95, VSEL_Z, 1.4, 0.06, 2.2)
    for dx, mat in ((-3.2, "dark_metal"), (0.0, "led_green"), (3.2, "led_amber")):
        prof.box(mat, VSEL_X + dx, TOP + 4.35, VSEL_Z + 1.9, 0.8, 0.07, 0.5)
    for sx in (-1, 1):
        for dz in (-1.6, 0.0, 1.6):
            prof.box("gold", VSEL_X + sx * 5.35, TOP + 0.3, VSEL_Z + dz, 0.3, 0.5, 0.5)

    for _name, z, count, _label in JUMPERS:
        pin_header(prof, JUMPER_X, z, TOP, count, along="x", housing_h=2.5, pin_h=2.6)
    pin_header(prof, DEBUG_X, DEBUG_Z, TOP, 4, along="x", housing_h=2.5, pin_h=2.6)
    tact_button(prof, BOOT_X, BOOT_Z, TOP)

    g.save(str(MODELS / "carrier.glb"), "carrier")


# ------------------------------------------------------------------ keepouts
def keepouts():
    g = Glb()
    k = g.group("keepout_module_outline")
    k.dashed_frame("keepout_cyan", MOD_X, MOD_Z, MOD_W, MOD_D, KEEPOUT_Y, 0.42, wall=0.55, dash=2.4, gap=1.2)
    for x, z in MOD_HOLES:
        k.ring("keepout_cyan", x, z, MOD_HOLE_R_OUT, MOD_HOLE_R_IN + 0.25, KEEPOUT_Y, KEEPOUT_Y + 0.42, 24)
    g.save(str(MODELS / "keepout-module-outline.glb"), "keepout_module_outline")

    g = Glb()
    k = g.group("keepout_antenna")
    k.dashed_frame("keepout_amber", ANT_X, ANT_Z, ANT_W, ANT_D, KEEPOUT_Y + 0.05, 0.42, wall=0.55, dash=2.0, gap=1.0)
    g.save(str(MODELS / "keepout-antenna.glb"), "keepout_antenna")

    g = Glb()
    k = g.group("keepout_j3_site")
    k.dashed_frame("keepout_red", J3_X, J3_Z, J3_W + 2.8, J3_D + 2.0, KEEPOUT_Y + 0.1, 0.42, wall=0.55,
                   dash=2.0, gap=1.0)
    g.save(str(MODELS / "keepout-j3-site.glb"), "keepout_j3_site")


# ------------------------------------------------------------------ optional J3
def j3_optional():
    g = Glb()
    s = g.group("j3_socket")
    mezz_socket(s, J3_X, J3_Z, TOP, J3_W, J3_D, h=2.5, along="z")
    u = g.group("j3_usb3_port")
    usb_a(u, USB3_X, IO_BACK_Z, TOP, blue=True)
    g.save(str(MODELS / "j3-optional.glb"), "j3_optional")


# ------------------------------------------------------------------ module overlays
def module(module_id: str):
    st = MODULE_STYLE[module_id]
    g = Glb()
    g.add_texture_material("tex_mod_top", f"mod_top_{module_id}", module_top_png(st), metal=0.05, rough=0.55)
    g.add_texture_material("tex_mod_bottom", f"mod_bottom_{module_id}", module_bottom_png(st), metal=0.05, rough=0.58)
    m = g.group(f"module_{module_id}")
    x0, x1 = MOD_X - MOD_W / 2, MOD_X + MOD_W / 2
    z0, z1 = MOD_Z - MOD_D / 2, MOD_Z + MOD_D / 2
    m.rounded_rect(st["pcb"], MOD_X, MOD_Z, MOD_W, MOD_D, MOD_BOT, MOD_TOP, MOD_R, segs=8)
    m.textured_plane_y("tex_mod_top", x0, x1, z0, z1, MOD_TOP + 0.015, up=True)
    m.textured_plane_y("tex_mod_bottom", x0, x1, z0, z1, MOD_BOT - 0.015, up=False)

    # underside mezzanine connectors
    for z in SOCKET_Z:
        module_connector(m, MOD_X, z, MOD_BOT - 1.15, SOCKET_W - 1.0, SOCKET_D - 0.6, h=1.15, along="x")
    if st["third"]:
        module_connector(m, J3_X, J3_Z, MOD_BOT - 1.15, J3_W - 0.4, J3_D - 1.0, h=1.15, along="z")

    # mounting holes
    for x, z in MOD_HOLES:
        m.ring("gold", x, z, MOD_HOLE_R_OUT, MOD_HOLE_R_IN, MOD_TOP, MOD_TOP + 0.04, 24)
        m.ring("gold", x, z, MOD_HOLE_R_OUT, MOD_HOLE_R_IN, MOD_BOT - 0.04, MOD_BOT, 24)
        m.cylinder("black", x, z, MOD_HOLE_R_IN - 0.02, MOD_BOT - 0.06, MOD_TOP + 0.06, 20)

    layout = MODULE_LAYOUTS[st["layout"]]
    y = MOD_TOP
    # shields
    for cx, cz, w, d in layout["shields"]:
        shield_can(m, cx, cz, w, d, y, h=2.0)
    # chips
    for i, (cx, cz, w, d) in enumerate(layout["chips"]):
        if st["layout"] == "libre" and i == 0:
            # exposed SoC: substrate, heat spreader, corner pads
            m.box("chip", cx, y, cz, w, 0.55, d)
            m.rounded_rect("silver", cx, cz, w - 2.6, d - 2.6, y + 0.55, y + 0.92, 0.35, segs=4)
            m.box("chip_mark", cx, y + 0.92, cz, 3.4, 0.025, 1.0)
            for sx in (-1, 1):
                for sz in (-1, 1):
                    m.box("gold", cx + sx * (w / 2 - 0.8), y, cz + sz * (d / 2 - 0.8), 0.7, 0.58, 0.7)
            for t in (-0.3, -0.1, 0.1, 0.3):
                for sz in (-1, 1):
                    m.box("gold", cx + t * w, y, cz + sz * (d / 2 + 0.1), 0.28, 0.25, 0.2)
                for sx in (-1, 1):
                    m.box("gold", cx + sx * (w / 2 + 0.1), y, cz + t * d, 0.2, 0.25, 0.28)
        elif st["layout"] == "wireless" and i == 2:
            chip(m, cx, cz, y, w, d, h=0.85, mat="chip", pins=True, pin_count=4)  # PMIC
        else:
            chip(m, cx, cz, y, w, d, h=0.85, mat="chip", pins=False)
    # crystal
    cx, cz, w, d = layout["crystal"]
    m.rounded_rect("silver", cx, cz, w, d, y, y + 0.55, 0.3, segs=4)
    m.box("dark_metal", cx, y + 0.55, cz, w * 0.55, 0.03, d * 0.45)
    # U.FL connectors
    for ux, uz in layout["ufls"]:
        ufl(m, ux, uz, y)
    # passives
    for i, (px, pz) in enumerate(layout["passives"]):
        smd(m, px, pz, y, 1.2, 0.6, 0.45, "ceramic" if i % 3 else "resistor")
    # LEDs
    for (lx, lz), mat in zip(layout["leds"], ("led_green", "led_amber")):
        m.box("black", lx, y, lz, 1.4, 0.22, 0.9)
        m.box(mat, lx, y + 0.22, lz, 1.0, 0.42, 0.55)
    # a few gold test pads
    for tx, tz in ((0.5, 19.5), (2.5, 19.5), (4.5, 19.5)):
        m.cylinder("gold", tx, tz, 0.45, y, y + 0.05, 14)
    g.save(str(MODELS / f"module-{module_id}.glb"), f"module_{module_id}")


# ------------------------------------------------------------------ viewer downloads
def write_downloads_bundle():
    bundle = {}
    for module_id in MODULE_STYLE:
        card = ROOT / "matrix" / "module-cards" / f"{module_id}.md"
        pinout = ROOT / "data" / "pinout" / f"{module_id}.csv"
        if not card.is_file() or not pinout.is_file():
            raise SystemExit(f"missing {card.relative_to(ROOT)} or {pinout.relative_to(ROOT)}; run tools/build_matrix.py first")
        bundle[module_id] = {
            "quick_card": card.read_text(encoding="utf-8"),
            "pinout_csv": pinout.read_text(encoding="utf-8"),
        }
    out = MODELS / "viewer-downloads.json"
    out.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main():
    MODELS.mkdir(parents=True, exist_ok=True)
    carrier()
    keepouts()
    j3_optional()
    for mid in MODULE_STYLE:
        module(mid)
    write_downloads_bundle()
    print(f"Wrote {1 + 3 + 1 + len(MODULE_STYLE)} GLBs and viewer-downloads.json to {MODELS}")


if __name__ == "__main__":
    main()
