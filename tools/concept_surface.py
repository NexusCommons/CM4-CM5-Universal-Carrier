# SPDX-License-Identifier: GPL-3.0-only
"""Deterministic 2D silkscreen / pad / solder-mask textures for the carrier concept GLBs.

Everything is drawn with Pillow primitives and a built-in 5x7 bitmap stroke font, so no
system font or vendor artwork is required and the PNG bytes are reproducible across
platforms.  The textures are illustrative concept artwork: pads, silkscreen, component
outlines and labels only.  No copper routing is drawn or implied.
"""
from __future__ import annotations

import math
import struct
import zlib

import numpy as np
from PIL import Image, ImageDraw

from concept_layout import (
    ANT_D, ANT_W, ANT_X, ANT_Z, BARREL_X, BARREL_Z, BOARD_R, BOOT_X, BOOT_Z, BUCK_CTRL_X,
    BUCK_IND_X, BUCK_Z, BULK_CAPS, BULK_R, CARRIER_D, CARRIER_W, COIN_R, COIN_X, COIN_Z,
    DEBUG_X, DEBUG_Z, ETH_X, ETH_Z, HDMI_X, HDMI_Z, J3_D, J3_W, J3_X, J3_Z, JUMPER_X, JUMPERS,
    M2_CARD_BOT, M2_CARD_L, M2_CARD_W, M2_SCREW_Z, M2_X, M2_Z, MOD_D, MOD_HOLE_R_IN,
    MOD_HOLE_R_OUT, MOD_HOLES, MOD_TH, MOD_W, MOD_X, MOD_Z, MODULE_LAYOUTS, MOUNT_HOLES,
    MOUNT_R_IN, MOUNT_R_OUT, SD_D, SD_W, SD_X, SD_Z, SOCKET_D, SOCKET_W, SOCKET_Z, USB2_X,
    USB2_Z, USB3_X, USB3_Z, VSEL_X, VSEL_Z, debug_pin_xs, jumper_pin_xs,
)

# sRGB colours (the viewer treats embedded PNGs as sRGB)
BG_CARRIER = (13, 43, 76)
BG_CARRIER_DARK = (8, 27, 50)
SILK = (236, 241, 245, 255)
SILK_DIM = (154, 176, 198, 255)
SILK_FAINT = (92, 122, 150, 255)
GOLD = (211, 172, 86, 255)
GOLD_DARK = (150, 118, 54, 255)
HOLE = (8, 12, 16, 255)
AMBER = (238, 176, 72, 210)

# 5x7 bitmap font: rows top to bottom, 5 columns
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    ",": ("00000", "00000", "00000", "00000", "00110", "00100", "01000"),
    ":": ("00000", "00110", "00110", "00000", "00110", "00110", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def hex_rgb(value: str):
    h = value.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(rgb, other, t):
    return tuple(int(round(a * (1 - t) + b * t)) for a, b in zip(rgb, other))


class Surface:
    """A millimetre-addressed RGBA drawing surface (row 0 = z0 = back/top edge)."""

    def __init__(self, x0, z0, x1, z1, scale, bg, radius=0.0, holes=()):
        self.x0, self.z0, self.x1, self.z1 = x0, z0, x1, z1
        self.scale = scale
        self.W = int(round((x1 - x0) * scale))
        self.H = int(round((z1 - z0) * scale))
        self.sx = self.W / (x1 - x0)
        self.sy = self.H / (z1 - z0)
        self.bg = bg
        self.radius = radius
        self.holes = list(holes)
        self.img = Image.new("RGBA", (self.W, self.H), bg + (255,))
        self.d = ImageDraw.Draw(self.img)

    # ------------------------------------------------------------ coordinates
    def px(self, x, z):
        return ((x - self.x0) * self.sx, (z - self.z0) * self.sy)

    def _w(self, width_mm):
        return max(1, int(round(width_mm * self.scale)))

    # ------------------------------------------------------------ primitives
    def rect(self, x0, z0, x1, z1, fill=None, outline=None, width=0.15):
        a = self.px(min(x0, x1), min(z0, z1)); b = self.px(max(x0, x1), max(z0, z1))
        self.d.rectangle([a[0], a[1], b[0], b[1]], fill=fill, outline=outline, width=self._w(width))

    def rounded_rect(self, x0, z0, x1, z1, r, fill=None, outline=None, width=0.15):
        a = self.px(min(x0, x1), min(z0, z1)); b = self.px(max(x0, x1), max(z0, z1))
        rad = max(0, int(round(r * self.scale)))
        self.d.rounded_rectangle([a[0], a[1], b[0], b[1]], radius=rad, fill=fill, outline=outline,
                                 width=self._w(width))

    def line(self, x0, z0, x1, z1, color, width=0.15):
        a = self.px(x0, z0); b = self.px(x1, z1)
        self.d.line([a, b], fill=color, width=self._w(width))

    def circle(self, cx, cz, r, fill=None, outline=None, width=0.15):
        c = self.px(cx, cz); rp = r * self.scale
        self.d.ellipse([c[0] - rp, c[1] - rp, c[0] + rp, c[1] + rp], fill=fill, outline=outline,
                       width=self._w(width))

    def pad(self, cx, cz, r=0.95, hole=0.45, square=False):
        if square:
            self.rect(cx - r, cz - r, cx + r, cz + r, fill=GOLD)
        else:
            self.circle(cx, cz, r, fill=GOLD)
        self.circle(cx, cz, hole, fill=HOLE)

    def dashed_line(self, x0, z0, x1, z1, color, width=0.15, dash=2.0, gap=1.2):
        length = math.hypot(x1 - x0, z1 - z0)
        if length <= 0:
            return
        ux, uz = (x1 - x0) / length, (z1 - z0) / length
        pos = 0.0
        while pos < length:
            end = min(length, pos + dash)
            self.line(x0 + ux * pos, z0 + uz * pos, x0 + ux * end, z0 + uz * end, color, width)
            pos += dash + gap

    def dashed_rect(self, x0, z0, x1, z1, color, width=0.15, dash=2.0, gap=1.2):
        self.dashed_line(x0, z0, x1, z0, color, width, dash, gap)
        self.dashed_line(x0, z1, x1, z1, color, width, dash, gap)
        self.dashed_line(x0, z0, x0, z1, color, width, dash, gap)
        self.dashed_line(x1, z0, x1, z1, color, width, dash, gap)

    def hatch_rect(self, x0, z0, x1, z1, color, spacing=2.2, width=0.14):
        a = self.px(x0, z0); b = self.px(x1, z1)
        wpx = max(1, int(round(b[0] - a[0]))); hpx = max(1, int(round(b[1] - a[1])))
        tmp = Image.new("RGBA", (wpx, hpx), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        step = max(2, int(round(spacing * self.scale)))
        w = self._w(width)
        for c in range(-hpx, wpx + hpx + step, step):
            td.line([(c, 0), (c + hpx, hpx)], fill=color, width=w)
        self.img.alpha_composite(tmp, (int(round(a[0])), int(round(a[1]))))

    def text(self, x, z, s, h, color=SILK, align="center", rot=0):
        s = str(s).upper()
        if not s:
            return
        px = max(1, int(round(h * self.scale / 7.0)))
        w = (len(s) * 6 - 1) * px
        hh = 7 * px
        tmp = Image.new("RGBA", (w, hh), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        for i, ch in enumerate(s):
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                for col in range(5):
                    if glyph[row][col] == "1":
                        x0 = (i * 6 + col) * px
                        y0 = row * px
                        td.rectangle([x0, y0, x0 + px - 1, y0 + px - 1], fill=color)
        if rot:
            tmp = tmp.rotate(rot, expand=True, resample=Image.NEAREST)
        cx, cz = self.px(x, z)
        if rot in (90, 270):
            px0 = cx - tmp.width / 2.0
            pz0 = cz - tmp.height / 2.0
        else:
            if align == "left":
                px0 = cx
            elif align == "right":
                px0 = cx - tmp.width
            else:
                px0 = cx - tmp.width / 2.0
            pz0 = cz - tmp.height / 2.0
        self.img.alpha_composite(tmp, (int(round(px0)), int(round(pz0))))

    def finish(self):
        mask = Image.new("L", (self.W, self.H), 0)
        md = ImageDraw.Draw(mask)
        if self.radius > 0:
            md.rounded_rectangle([0, 0, self.W - 1, self.H - 1], radius=int(round(self.radius * self.scale)), fill=255)
        else:
            md.rectangle([0, 0, self.W - 1, self.H - 1], fill=255)
        for hx, hz, hr in self.holes:
            c = self.px(hx, hz); rp = hr * self.scale
            md.ellipse([c[0] - rp, c[1] - rp, c[0] + rp, c[1] + rp], fill=0)
        self.img.putalpha(mask)
        return self

    def png(self) -> bytes:
        """Encode as a deterministic 8-bit indexed PNG with one transparent palette entry.

        The concept artwork uses flat sRGB colours and a hard alpha mask, so an indexed
        palette is lossless and much smaller than RGBA.  Writing the PNG chunks and using
        filter type 0 directly avoids platform-dependent encoder/filter heuristics.
        """
        return encode_indexed_png(self.img)


def _png_chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_indexed_png(img: Image.Image) -> bytes:
    rgba = np.asarray(img.convert("RGBA"), dtype=np.uint8)
    h, w, _ = rgba.shape
    rgb = rgba[..., :3]
    opaque = rgba[..., 3] >= 128
    colors = rgb[opaque].reshape(-1, 3)
    uniq, inverse = np.unique(colors, axis=0, return_inverse=True)
    if len(uniq) > 255:
        raise ValueError(f"indexed PNG palette overflow: {len(uniq)} opaque colours")
    indices = np.zeros((h, w), dtype=np.uint8)
    indices[opaque] = (inverse.reshape(-1) + 1).astype(np.uint8)
    raw = b"".join(b"\x00" + indices[y].tobytes() for y in range(h))
    compressed = zlib.compress(raw, 9)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0)  # indexed colour, filter 0, no interlace
    plte = b"\x00\x00\x00" + uniq.astype(np.uint8).tobytes()
    trns = b"\x00"  # palette index 0 is transparent; the remaining entries are opaque
    return (b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"PLTE", plte)
            + _png_chunk(b"tRNS", trns) + _png_chunk(b"IDAT", compressed) + _png_chunk(b"IEND", b""))


# ------------------------------------------------------------------ carrier
def carrier_top_png() -> bytes:
    s = Surface(-CARRIER_W / 2, -CARRIER_D / 2, CARRIER_W / 2, CARRIER_D / 2, 16.0, BG_CARRIER,
                radius=BOARD_R, holes=[(x, z, MOUNT_R_IN) for x, z in MOUNT_HOLES])
    # subtle solder-mask edge line
    s.rounded_rect(-53.4, -43.4, 53.4, 43.4, 2.2, outline=(24, 62, 100, 255), width=0.25)

    # fiducials
    for fx, fz in ((-52.0, -36.5), (52.0, -36.5), (52.0, 36.5)):
        s.circle(fx, fz, 0.85, fill=GOLD, outline=(10, 35, 60, 255), width=0.18)

    # mounting holes: gold land + dark bore (alpha mask cuts the bore)
    for hx, hz in MOUNT_HOLES:
        s.circle(hx, hz, MOUNT_R_OUT, fill=GOLD)
        s.circle(hx, hz, MOUNT_R_IN, fill=BG_CARRIER_DARK)

    # module site outline
    mx0, mx1 = MOD_X - MOD_W / 2, MOD_X + MOD_W / 2
    mz0, mz1 = MOD_Z - MOD_D / 2, MOD_Z + MOD_D / 2
    s.dashed_rect(mx0, mz0, mx1, mz1, SILK_DIM, width=0.16, dash=2.2, gap=1.2)
    for cx, cz in ((mx0, mz0), (mx1, mz0), (mx0, mz1), (mx1, mz1)):
        s.line(cx - 1.2, cz, cx + 1.2, cz, SILK, 0.22)
        s.line(cx, cz - 1.2, cx, cz + 1.2, SILK, 0.22)

    # board identification and concept disclaimer
    s.text(-16.5, -19.0, "FORTNEYMFG  CM4 / CM5 UNIVERSAL CARRIER  REV A CONCEPT", 1.4, SILK)
    s.text(-16.0, -20.9, "MECHANICAL FLOORPLAN - ILLUSTRATIVE ONLY - NO COPPER ROUTING IMPLIED", 0.9, SILK_DIM)
    s.text(-16.0, -16.6, "55 x 40 MODULE SITE", 0.9, SILK_DIM)
    s.text(-16.0, -22.4, "JP1 RADXA_5V_HDMI  JP2 SD_DET_VBAT  JP3 VREF_SEL  JP4 EEPROM_WP", 0.9, SILK_DIM)

    # I/O edge labels
    s.text(HDMI_X, -32.0, "HDMI 0", 1.3, SILK)
    s.text(ETH_X, -32.0, "GBE", 1.3, SILK)
    s.text(USB2_X, -32.0, "USB 2.0", 1.3, SILK)
    s.text(USB3_X, -32.0, "J3 USB3 OPT", 1.1, SILK_DIM)
    s.text(BARREL_X, -32.0, "12V IN", 1.3, SILK)

    # back-strip ESD / passives clusters
    for x0, x1, label, lx in ((-45.0, -34.0, "HDMI ESD + DDC", -39.5),
                              (-27.0, -15.4, "ETH LED (DNP)", -21.2),
                              (-10.8, 12.8, "USB VBUS + ESD", 1.0)):
        s.dashed_rect(x0, -30.4, x1, -24.8, SILK_FAINT, width=0.12, dash=1.6, gap=1.0)
        s.text(lx, -23.6, label, 0.8, SILK_DIM)

    # power strip outlines and rail labels
    for z, label in zip(BUCK_Z, ("VSYS_CM", "5V_SYS", "3V3_SYS")):
        s.rounded_rect(BUCK_IND_X - 3.3, z - 3.3, BUCK_IND_X + 3.3, z + 3.3, 0.5, outline=SILK_DIM, width=0.12)
        s.rounded_rect(BUCK_CTRL_X - 2.1, z - 2.1, BUCK_CTRL_X + 2.1, z + 2.1, 0.3, outline=SILK_DIM, width=0.12)
        s.text(12.6, z, label, 0.95, SILK_DIM, rot=90)
    for bx, bz in BULK_CAPS:
        s.circle(bx, bz, BULK_R + 0.35, outline=SILK_DIM, width=0.12)

    # microSD footprint + label
    s.rounded_rect(SD_X - SD_W / 2 - 0.35, SD_Z - SD_D / 2 - 0.35, SD_X + SD_W / 2 + 0.35, SD_Z + SD_D / 2 + 0.35,
                   0.6, outline=SILK_DIM, width=0.12)
    s.text(SD_X, 14.2, "microSD", 1.2, SILK)
    s.text(SD_X, 15.7, "PUSH", 0.8, SILK_DIM)

    # M.2 label in front of the card
    s.text(M2_X, 43.2, "M.2 2280 NVMe", 1.1, SILK)

    # front controls
    s.circle(COIN_X, COIN_Z, COIN_R + 0.35, outline=SILK_DIM, width=0.12)
    s.text(COIN_X, 25.7, "CR2032 VBAT", 0.9, SILK_DIM)
    s.rounded_rect(VSEL_X - 5.6, VSEL_Z - 3.0, VSEL_X + 5.6, VSEL_Z + 3.0, 0.5, outline=SILK_DIM, width=0.12)
    s.text(VSEL_X, 31.3, "VSEL", 1.0, SILK)
    s.text(VSEL_X, 38.55, "OFF 5V0 4V0", 0.9, SILK_DIM)
    s.circle(BOOT_X, BOOT_Z, 2.9, outline=SILK_DIM, width=0.12)
    s.text(9.7, BOOT_Z, "BOOT", 0.9, SILK_DIM)

    # jumper and debug header pads + labels
    for name, z, count, _label in JUMPERS:
        xs = jumper_pin_xs(count)
        half = (xs[-1] - xs[0]) / 2 + 1.35
        s.rounded_rect(JUMPER_X - half, z - 1.55, JUMPER_X + half, z + 1.55, 0.35, outline=SILK_DIM, width=0.12)
        for i, x in enumerate(xs):
            s.pad(x, z, 0.95, 0.45, square=(i == 0))
        s.text(13.1, z, name, 0.9, SILK_DIM, rot=90)
    dxs = debug_pin_xs()
    s.rounded_rect(DEBUG_X - 5.4, DEBUG_Z - 1.55, DEBUG_X + 5.4, DEBUG_Z + 1.55, 0.35, outline=SILK_DIM, width=0.12)
    for i, x in enumerate(dxs):
        s.pad(x, DEBUG_Z, 0.95, 0.45, square=(i == 0))
    s.text(DEBUG_X, 39.9, "DEBUG UART", 0.9, SILK_DIM)

    return s.finish().png()


def carrier_bottom_png() -> bytes:
    s = Surface(-CARRIER_W / 2, -CARRIER_D / 2, CARRIER_W / 2, CARRIER_D / 2, 12.0, BG_CARRIER,
                radius=BOARD_R, holes=[(x, z, MOUNT_R_IN) for x, z in MOUNT_HOLES])
    s.rounded_rect(-53.2, -43.2, 53.2, 43.2, 2.2, outline=(24, 62, 100, 255), width=0.25)
    for hx, hz in MOUNT_HOLES:
        s.circle(hx, hz, MOUNT_R_OUT, fill=GOLD)
        s.circle(hx, hz, MOUNT_R_IN, fill=BG_CARRIER_DARK)
    for fx, fz in ((-52.0, -36.5), (52.0, -36.5), (52.0, 36.5)):
        s.circle(fx, fz, 0.85, fill=GOLD, outline=(10, 35, 60, 255), width=0.18)
    s.text(0, -24.0, "FORTNEYMFG", 3.2, SILK)
    s.text(0, -13.0, "CM4 / CM5 UNIVERSAL CARRIER", 2.4, SILK)
    s.text(0, -4.0, "REV A MECHANICAL FLOORPLAN", 1.6, SILK_DIM)
    s.text(0, 4.0, "NOT A ROUTED PCB - NO COPPER ROUTING IMPLIED", 1.2, SILK_DIM)
    s.text(0, 12.0, "J3 OPTIONAL DNP - RADXA ONLY - NEVER 5V ON J3 94/96/98", 1.2, SILK_DIM)
    s.text(0, 20.0, "FIRST-PARTY CONCEPT MODEL - NOT VENDOR CAD", 1.0, SILK_FAINT)
    return s.finish().png()


# ------------------------------------------------------------------ M.2 card
def m2_card_png() -> bytes:
    x0, x1 = M2_X - M2_CARD_W / 2, M2_X + M2_CARD_W / 2
    z0, z1 = M2_Z - M2_CARD_L / 2, M2_Z + M2_CARD_L / 2
    bg = (16, 25, 35)
    s = Surface(x0, z0, x1, z1, 12.0, bg, radius=1.2, holes=[(M2_X, M2_SCREW_Z, 1.9)])
    s.rounded_rect(x0 + 0.6, z0 + 0.6, x1 - 0.6, z1 - 0.6, 0.8, outline=(38, 58, 82, 255), width=0.18)
    # gold edge fingers at the socket end (two rows, with the M-key gap)
    for row, zc in enumerate((z0 + 1.2, z0 + 2.7)):
        for i in range(18):
            fx = x0 + 1.5 + i * 1.08
            if 4.0 < i < 6.0:
                continue
            s.rect(fx - 0.36, zc - 0.55, fx + 0.36, zc + 0.55, fill=GOLD)
    s.rect(M2_X - 2.4, z0 - 0.05, M2_X - 1.4, z0 + 1.9, fill=HOLE)
    s.text(M2_X, -29.0, "M.2 NVMe 2280", 1.3, SILK)
    s.text(M2_X, -26.7, "PCIE X1 - 3.3V 3A", 0.9, SILK_DIM)
    s.text(M2_X, -24.9, "NOT A REAL SSD", 0.8, SILK_FAINT)
    s.text(M2_X, 36.5, "FORTNEYMFG CONCEPT", 0.9, SILK_DIM)
    # component outlines
    for cx, cz, w, d in ((M2_X, 8.0, 12.0, 12.0), (M2_X, -17.0, 12.0, 14.0), (M2_X, 28.0, 12.0, 14.0),
                         (31.0, 17.5, 3.8, 3.8)):
        s.rect(cx - w / 2 - 0.35, cz - d / 2 - 0.35, cx + w / 2 + 0.35, cz + d / 2 + 0.35, outline=SILK_FAINT, width=0.1)
    for px, pz in ((28.0, 4.0), (28.0, 8.0), (28.0, 12.0), (45.2, 4.0), (45.2, 8.0), (45.2, 12.0),
                   (28.0, -20.0), (45.2, -20.0), (28.0, 25.0), (45.2, 25.0)):
        s.rect(px - 0.8, pz - 0.5, px + 0.8, pz + 0.5, outline=SILK_FAINT, width=0.08)
    return s.finish().png()


# ------------------------------------------------------------------ modules
def module_top_png(style: dict) -> bytes:
    x0, x1 = MOD_X - MOD_W / 2, MOD_X + MOD_W / 2
    z0, z1 = MOD_Z - MOD_D / 2, MOD_Z + MOD_D / 2
    bg = hex_rgb(style["pcb_hex"])
    s = Surface(x0, z0, x1, z1, 16.0, bg, radius=2.0,
                holes=[(x, z, MOD_HOLE_R_IN) for x, z in MOD_HOLES])
    layout = MODULE_LAYOUTS[style["layout"]]
    # antenna candidate zone for wireless modules
    if style["wireless"]:
        ax0, ax1 = x0 + 0.7, ANT_X + ANT_W / 2
        az0, az1 = z0 + 0.7, z1 - 0.7
        s.hatch_rect(ax0, az0, ax1, az1, (255, 255, 255, 26), spacing=2.4, width=0.14)
        s.dashed_rect(ax0, az0, ax1, az1, AMBER, width=0.14, dash=1.8, gap=1.0)
        s.text(ax0 + 1.0, MOD_Z, "ANTENNA AREA (CANDIDATE)", 0.8, SILK_DIM, rot=90)
    # subtle edge line
    s.rounded_rect(x0 + 0.7, z0 + 0.7, x1 - 0.7, z1 - 0.7, 1.5, outline=mix(bg, (255, 255, 255), 0.18) + (255,),
                   width=0.2)
    # mounting holes
    for hx, hz in MOD_HOLES:
        s.circle(hx, hz, MOD_HOLE_R_OUT, fill=GOLD)
        s.circle(hx, hz, MOD_HOLE_R_IN, fill=bg)
    # title block
    s.text(MOD_X, -12.8, style["label"], 1.6, SILK)
    s.text(MOD_X, -11.15, style["sub"], 0.9, SILK_DIM)
    s.text(MOD_X, 23.9, "FORTNEYMFG CONCEPT OVERLAY - NOT VENDOR CAD", 0.8, SILK_FAINT)

    # U.FL connectors
    for i, (ux, uz) in enumerate(layout["ufls"]):
        s.circle(ux, uz, 1.9, outline=SILK_DIM, width=0.12)
        s.text(ux + 2.7, uz, f"U.FL{i + 1}", 0.8, SILK_DIM, align="left")
    # shields
    for i, (cx, cz, w, d) in enumerate(layout["shields"]):
        s.rounded_rect(cx - w / 2 - 0.35, cz - d / 2 - 0.35, cx + w / 2 + 0.35, cz + d / 2 + 0.35, 0.6,
                       outline=SILK_DIM, width=0.14)
        label = "RF SHIELD" if i == 0 else "WLAN / BT"
        s.text(cx, cz - d / 2 - 1.15, label, 0.8, SILK_DIM)
    # chips
    for i, (cx, cz, w, d) in enumerate(layout["chips"]):
        s.rect(cx - w / 2 - 0.35, cz - d / 2 - 0.35, cx + w / 2 + 0.35, cz + d / 2 + 0.35, outline=SILK_DIM, width=0.12)
    if style["layout"] == "wireless":
        s.text(-12.0, 14.0, "eMMC", 0.8, SILK_DIM)
        s.text(-4.5, 14.0, "LPDDR", 0.8, SILK_DIM)
        s.text(5.2, 17.3, "PMIC", 0.8, SILK_DIM)
    else:
        s.text(-24.0, 11.4, "SoC", 0.8, SILK_DIM)
        s.text(-24.0, 13.0, "eMMC", 0.8, SILK_DIM)
        s.text(-36.0, 11.2, "LPDDR", 0.8, SILK_DIM)
        s.text(-12.5, 11.2, "LPDDR", 0.8, SILK_DIM)
        s.text(-4.0, 13.8, "PMIC", 0.8, SILK_DIM)
    # crystal
    cx, cz, w, d = layout["crystal"]
    s.rect(cx - w / 2 - 0.3, cz - d / 2 - 0.3, cx + w / 2 + 0.3, cz + d / 2 + 0.3, outline=SILK_DIM, width=0.1)
    s.text(cx, cz - 2.6, "OSC", 0.8, SILK_DIM)
    # passives outlines
    for px, pz in layout["passives"]:
        s.rect(px - 0.8, pz - 0.5, px + 0.8, pz + 0.5, outline=SILK_FAINT, width=0.08)
    # LEDs
    for (lx, lz), name in zip(layout["leds"], ("PWR", "ACT")):
        s.rect(lx - 0.75, lz - 0.5, lx + 0.75, lz + 0.5, outline=SILK_DIM, width=0.1)
        s.text(lx + 1.9, lz, name, 0.75, SILK_DIM, align="left")
    # pin-1 marker near the main connector edge
    s.circle(x0 + 2.2, z0 + 2.2, 0.55, fill=SILK)
    return s.finish().png()


def module_bottom_png(style: dict) -> bytes:
    x0, x1 = MOD_X - MOD_W / 2, MOD_X + MOD_W / 2
    z0, z1 = MOD_Z - MOD_D / 2, MOD_Z + MOD_D / 2
    bg = hex_rgb(style["pcb_hex"])
    s = Surface(x0, z0, x1, z1, 12.0, bg, radius=2.0,
                holes=[(x, z, MOD_HOLE_R_IN) for x, z in MOD_HOLES])
    s.rounded_rect(x0 + 0.7, z0 + 0.7, x1 - 0.7, z1 - 0.7, 1.5, outline=mix(bg, (255, 255, 255), 0.18) + (255,),
                   width=0.2)
    for hx, hz in MOD_HOLES:
        s.circle(hx, hz, MOD_HOLE_R_OUT, fill=GOLD)
        s.circle(hx, hz, MOD_HOLE_R_IN, fill=bg)
    s.text(MOD_X, 1.0, style["label"], 1.8, SILK)
    s.text(MOD_X, 4.5, "UNDERSIDE - CONCEPT OVERLAY", 1.0, SILK_DIM)
    for z in SOCKET_Z:
        s.rounded_rect(MOD_X - SOCKET_W / 2 - 0.3, z - SOCKET_D / 2 - 0.3, MOD_X + SOCKET_W / 2 + 0.3,
                       z + SOCKET_D / 2 + 0.3, 0.4, outline=SILK_DIM, width=0.14)
        s.rect(MOD_X - SOCKET_W / 2 + 1.0, z - 0.9, MOD_X + SOCKET_W / 2 - 1.0, z - 0.35, fill=GOLD)
        s.rect(MOD_X - SOCKET_W / 2 + 1.0, z + 0.35, MOD_X + SOCKET_W / 2 - 1.0, z + 0.9, fill=GOLD)
    if style["third"]:
        s.rounded_rect(J3_X - J3_W / 2 - 0.3, J3_Z - J3_D / 2 - 0.3, J3_X + J3_W / 2 + 0.3,
                       J3_Z + J3_D / 2 + 0.3, 0.4, outline=SILK_DIM, width=0.14)
        s.rect(J3_X - 0.9, J3_Z - J3_D / 2 + 1.0, J3_X - 0.35, J3_Z + J3_D / 2 - 1.0, fill=GOLD)
        s.rect(J3_X + 0.35, J3_Z - J3_D / 2 + 1.0, J3_X + 0.9, J3_Z + J3_D / 2 - 1.0, fill=GOLD)
        s.text(J3_X - 2.9, J3_Z, "J1", 1.0, SILK_DIM, rot=90)
    s.text(MOD_X, 9.0, "FORTNEYMFG - NOT VENDOR CAD", 0.9, SILK_FAINT)
    return s.finish().png()
