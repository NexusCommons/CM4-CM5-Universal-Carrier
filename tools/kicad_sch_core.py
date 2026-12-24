# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
# Adapted from CM5-AIO-V1/tools/schematic/core.py (same author) for the
# CM4 / CM5 Universal Carrier interface sheet seed.
"""KiCad 8 schematic generation core (adapted).

The design is generated from Python data: real electrical symbols (custom
rectangular IC symbols with datasheet pin numbers/names, plus standard KiCad
passive/power symbols) placed on hierarchical sheets.  Every pin is terminated
with a short wire stub and either a power symbol, a local/global net label, or
an explicit no-connect flag.  That keeps connectivity explicit, gives every net
a meaningful name, and makes the generated sheets readable and ERC-checkable.

KiCad 8 file conventions used here:
  * symbol library coordinates are y-up; schematic sheet coordinates are y-down
  * lib_symbols blocks are embedded per sheet for every symbol used on that sheet
  * symbol instances carry an (instances ...) path: /<root_uuid>/<sheet_uuid>
  * sub-sheet files have their own uuid; the sheet symbol uuid is the instance id
"""
from __future__ import annotations

import math
import os
import re
import uuid
from dataclasses import dataclass, field

KICAD_SYMBOL_DIR = r"C:\Program Files\KiCad\8.0\share\kicad\symbols"
PROJECT = "CM4-CM5-Universal-Carrier"
LIB = "CM4-CM5-Universal-Carrier"

# Electrical types accepted by KiCad 8 pin definitions
ETYPES = {
    "input", "output", "bidirectional", "tri_state", "passive",
    "free", "unspecified", "power_in", "power_out",
    "open_collector", "open_emitter", "no_connect",
}


def uid() -> str:
    return str(uuid.uuid4())


def q(s: str) -> str:
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def fnum(v: float) -> str:
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s


def snap(v: float, grid: float = 1.27) -> float:
    return round(round(v / grid) * grid, 4)


def balanced_end(text: str, start: int) -> int:
    """Given index of '(' return index just after the matching ')'."""
    depth = 0
    instr = False
    esc = False
    for j in range(start, len(text)):
        c = text[j]
        if instr:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                instr = False
            continue
        if c == '"':
            instr = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return j + 1
    raise ValueError("unbalanced s-expression")


def top_level_symbol_block(lib_text: str, name: str) -> str | None:
    """Return the top-level (symbol "name" ...) block from a .kicad_sym file."""
    # top-level symbols live inside (kicad_symbol_lib ...), i.e. at depth 2
    depth = 0
    instr = False
    esc = False
    i = 0
    n = len(lib_text)
    while i < n:
        c = lib_text[i]
        if instr:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                instr = False
            i += 1
            continue
        if c == '"':
            instr = True
        elif c == "(":
            depth += 1
            if depth == 2:
                m = re.match(r'\(symbol\s+"((?:[^"\\]|\\.)*)"', lib_text[i:i + 400])
                if m and m.group(1) == name:
                    end = balanced_end(lib_text, i)
                    return lib_text[i:end]
        elif c == ")":
            depth -= 1
        i += 1
    return None


def rename_outer_symbol(block: str, old: str, new: str) -> str:
    pat = r'^\(symbol\s+"' + re.escape(old) + r'"'
    return re.sub(pat, '(symbol ' + q(new), block, count=1)


@dataclass
class Pin:
    num: str
    name: str
    etype: str = "passive"
    unit: int = 1


@dataclass
class Part:
    """A symbol definition known to the generator.

    kind == 'box'  : custom rectangular symbol generated from pins+layout
    kind == 'std'  : standard KiCad library symbol (block copied from install)
    kind == 'power': generated power symbol for an arbitrary rail name
    """
    name: str
    kind: str = "box"
    ref_prefix: str = "U"
    value: str = ""
    footprint: str = ""
    description: str = ""
    datasheet: str = "~"
    pins: list = field(default_factory=list)
    layout: dict = field(default_factory=dict)  # unit -> {'left': [nums], 'right': [nums]}
    width: float = 0.0
    pin_len: float = 3.81
    pitch: float = 2.54
    hide_pin_numbers: bool = False
    hide_pin_names: bool = False
    extra_fields: dict = field(default_factory=dict)  # MPN/LCSC etc. defaults
    std_lib: str = ""
    std_name: str = ""
    in_bom: bool = True
    on_board: bool = True
    # std caches
    _std_block: str | None = field(default=None, repr=False)
    _std_pins: dict | None = field(default=None, repr=False)

    @property
    def lib_id(self) -> str:
        if self.kind == "std":
            return f"{self.std_lib}:{self.std_name}"
        return f"{LIB}:{self.name}"

    def pins_in_unit(self, unit: int) -> list[Pin]:
        if self.kind == "box":
            return [p for p in self.pins if p.unit == unit]
        if self.kind == "power":
            return [Pin("1", "~", "power_in", 1)]
        return self._unit_pins().get(unit, [])

    def units(self) -> list[int]:
        if self.kind in ("box", "power"):
            return sorted(set(p.unit for p in self.pins) or {1})
        return sorted(self._unit_pins().keys() or {1})

    def _unit_pins(self) -> dict[int, list[Pin]]:
        if self._std_pins is not None:
            return self._std_pins
        block = self.std_block()
        units: dict[int, list[Pin]] = {}
        # split sub-symbols
        for m in re.finditer(r'\(symbol\s+"([^"]+)"', block):
            sub = m.group(1)
            mm = re.search(r"_(\d+)_(\d+)$", sub)
            if not mm:
                continue
            u = int(mm.group(1))
            if u == 0:
                u = 1  # common pins -> unit 1 (all our std parts are single-unit)
            start = block.rfind("(", 0, m.end())
            sblk = block[start:balanced_end(block, start)]
            for pm in re.finditer(r"\(pin\s+(\w+)\s+(\w+)", sblk):
                seg = sblk[pm.start():pm.start() + 1200]
                nm = re.search(r'\(name\s+"([^"]*)"', seg)
                nu = re.search(r'\(number\s+"([^"]*)"', seg)
                at = re.search(r"\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+))?\)", seg)
                if not nu or not at:
                    continue
                units.setdefault(u, []).append(Pin(nu.group(1), nm.group(1) if nm else "~", pm.group(1), u))
        self._std_pins = units
        return units

    def std_block(self) -> str:
        if self._std_block is None:
            path = os.path.join(KICAD_SYMBOL_DIR, self.std_lib + ".kicad_sym")
            text = open(path, encoding="utf-8").read()
            block = top_level_symbol_block(text, self.std_name)
            if block is None:
                raise KeyError(f"standard symbol not found: {self.std_lib}:{self.std_name}")
            if "(extends " in block:
                raise ValueError(f"extends not supported: {self.std_lib}:{self.std_name}")
            self._std_block = rename_outer_symbol(block, self.std_name, self.lib_id)
        return self._std_block

    # ---- geometry -------------------------------------------------------
    def box_geometry(self, unit: int):
        lay = self.layout.get(unit)
        if lay is None:
            # auto split pins evenly
            nums = [p.num for p in self.pins if p.unit == unit]
            half = (len(nums) + 1) // 2
            lay = {"left": nums[:half], "right": nums[half:]}
        left = list(lay.get("left", []))
        right = list(lay.get("right", []))
        pinmap = {p.num: p for p in self.pins if p.unit == unit}
        rows = max(len(left), len(right), 1)
        p = self.pitch
        if self.width:
            width = self.width
        else:
            max_left = max([len(pinmap[n].name) for n in left] + [0])
            max_right = max([len(pinmap[n].name) for n in right] + [0])
            # ~1.0 mm per character at 1.27 mm font, plus pin-name offset + margins
            width = max(20.32, (max_left + max_right) * 1.02 + 10.16)
            width = math.ceil(width / 2.54) * 2.54
        # Keep every pin on the 1.27 mm connection grid even for an even number of rows.
        y_top = round(((rows - 1) * p / 2.0) / 1.27) * 1.27
        top = y_top + 2.54
        bottom = y_top - (rows - 1) * p - 2.54
        height = top - bottom
        pos = {}
        for i, n in enumerate(left):
            pos[n] = (-width / 2.0 - self.pin_len, round(y_top - i * p, 4), 0)
        for i, n in enumerate(right):
            pos[n] = (width / 2.0 + self.pin_len, round(y_top - i * p, 4), 180)
        return {"left": left, "right": right, "width": width, "height": height,
                "top": top, "bottom": bottom, "pos": pos, "pitch": p}

    def pin_geometry(self, unit: int):
        """Return {pin_num: (x, y, angle)} in library coords (y-up)."""
        if self.kind == "box":
            return self.box_geometry(unit)["pos"]
        if self.kind == "power":
            return {"1": (0.0, 0.0, 270.0 if self.value == "GND" else 90.0)}
        geo = {}
        # std pins: need at/length parsed again from block, keyed by sub-symbol unit
        block = self.std_block()
        for m in re.finditer(r'\(symbol\s+"([^"]+)"', block):
            sub = m.group(1)
            mm = re.search(r"_(\d+)_(\d+)$", sub)
            if not mm:
                continue
            u = int(mm.group(1)) or 1
            if u != unit:
                continue
            start = block.rfind("(", 0, m.end())
            sblk = block[start:balanced_end(block, start)]
            for pm in re.finditer(r"\(pin\s+(\w+)\s+(\w+)", sblk):
                seg = sblk[pm.start():pm.start() + 1200]
                nu = re.search(r'\(number\s+"([^"]*)"', seg)
                at = re.search(r"\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+))?\)", seg)
                if nu and at:
                    geo[nu.group(1)] = (float(at.group(1)), float(at.group(2)), float(at.group(3) or 0))
        return geo

    def symbol_sexpr(self) -> str:
        """Full lib_symbols definition for this part (without lib prefix)."""
        if self.kind == "std":
            return self.std_block()
        if self.kind == "power":
            return self._power_sexpr()
        # box
        out = []
        out.append(f'\t\t(symbol {q(self.lib_id)}')
        out.append('\t\t\t(pin_names (offset 1.016))')
        out.append('\t\t\t(exclude_from_sim no)')
        out.append(f'\t\t\t(in_bom {"yes" if self.in_bom else "no"})')
        out.append(f'\t\t\t(on_board {"yes" if self.on_board else "no"})')
        refpos = self._prop_pos("Reference", self.units()[0])
        out.append(f'\t\t\t(property "Reference" {q(self.ref_prefix)} (at {fnum(refpos[0])} {fnum(refpos[1])} 0) (effects (font (size 1.27 1.27)) (justify left)))')
        out.append(f'\t\t\t(property "Value" {q(self.value)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        out.append(f'\t\t\t(property "Footprint" {q(self.footprint)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        out.append(f'\t\t\t(property "Datasheet" {q(self.datasheet)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        out.append(f'\t\t\t(property "Description" {q(self.description)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        if self.hide_pin_numbers:
            out.append('\t\t\t(pin_numbers hide)')
        for unit in self.units():
            g = self.box_geometry(unit)
            top, bot, w = g["top"], g["bottom"], g["width"]
            out.append(f'\t\t\t(symbol {q(self.name + "_" + str(unit) + "_1")}')
            out.append(f'\t\t\t\t(rectangle (start {fnum(-w/2)} {fnum(top)}) (end {fnum(w/2)} {fnum(bot)}) (stroke (width 0.254) (type default)) (fill (type background)))')
            pinmap = {p.num: p for p in self.pins if p.unit == unit}
            for n, (px, py, ang) in g["pos"].items():
                p = pinmap[n]
                out.append('\t\t\t\t(pin %s line (at %s %s %d) (length %s)' % (p.etype, fnum(px), fnum(py), int(round(ang)), fnum(self.pin_len)))
                name_eff = '(effects (font (size 1.27 1.27)))' + (' (hide yes)' if self.hide_pin_names else '')
                out.append(f'\t\t\t\t\t(name {q(p.name)} {name_eff})')
                out.append(f'\t\t\t\t\t(number {q(p.num)} (effects (font (size 1.27 1.27))))')
                out.append('\t\t\t\t)')
            out.append('\t\t\t)')
        out.append('\t\t)')
        return "\n".join(out)

    def _prop_pos(self, kind: str, unit: int):
        g = self.box_geometry(unit)
        if kind == "Reference":
            return (-g["width"] / 2.0 - 2.54, g["top"] + 2.54)
        return (-g["width"] / 2.0 - 2.54, g["bottom"] - 2.54)

    def _power_sexpr(self) -> str:
        name = self.lib_id
        net = self.value
        is_gnd = net in ("GND",)
        is_flag = net == "PWR_FLAG"
        if is_flag:
            graphic = (
                '\t\t\t(symbol "' + self.name + '_0_1"\n'
                '\t\t\t\t(polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) (stroke (width 0) (type default)) (fill (type none)))\n'
                '\t\t\t)'
            )
            pin_ang = 90
            val_pos = (0, 3.81)
        elif is_gnd:
            graphic = (
                '\t\t\t(symbol "' + self.name + '_0_1"\n'
                '\t\t\t\t(polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)) (stroke (width 0) (type default)) (fill (type none)))\n'
                '\t\t\t)'
            )
            pin_ang = 270
            val_pos = (0, -3.81)
        else:
            graphic = (
                '\t\t\t(symbol "' + self.name + '_0_1"\n'
                '\t\t\t\t(polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))\n'
                '\t\t\t\t(polyline (pts (xy -0.762 1.27) (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none)))\n'
                '\t\t\t)'
            )
            pin_ang = 90
            val_pos = (0, 3.81)
        pin_type = "power_out" if is_flag else "power_in"
        return (
            f'\t\t(symbol {q(name)}\n'
            '\t\t\t(power)\n'
            '\t\t\t(pin_numbers hide)\n'
            '\t\t\t(pin_names (offset 0) hide)\n'
            '\t\t\t(exclude_from_sim no) (in_bom yes) (on_board yes)\n'
            f'\t\t\t(property "Reference" "#PWR" (at 0 {fnum(-6.35 if is_gnd else -3.81)} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'\t\t\t(property "Value" {q(net)} (at {fnum(val_pos[0])} {fnum(val_pos[1])} 0) (effects (font (size 1.27 1.27)){" (hide yes)" if is_flag else ""}))\n'
            '\t\t\t(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            '\t\t\t(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'\t\t\t(property "Description" {q("Power symbol " + net)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'{graphic}\n'
            f'\t\t\t(symbol "{self.name}_1_1"\n'
            f'\t\t\t\t(pin {pin_type} line (at 0 0 {pin_ang}) (length 0)\n'
            '\t\t\t\t\t(name "~" (effects (font (size 1.27 1.27))))\n'
            '\t\t\t\t\t(number "1" (effects (font (size 1.27 1.27))))\n'
            '\t\t\t\t)\n'
            '\t\t\t)\n'
            '\t\t)'
        )


def std_part(lib: str, name: str, ref_prefix: str, value: str = "", footprint: str = "",
             description: str = "", datasheet: str = "~", **kw) -> Part:
    return Part(name=f"{lib}_{name}", kind="std", ref_prefix=ref_prefix, value=value,
                footprint=footprint, description=description, datasheet=datasheet,
                std_lib=lib, std_name=name, **kw)


def power_part(net: str) -> Part:
    safe = re.sub(r"[^A-Za-z0-9_]", "_", net)
    return Part(name="PWR_" + safe, kind="power", ref_prefix="#PWR", value=net,
                in_bom=False, on_board=False)


@dataclass
class Placed:
    part: Part
    ref: str
    unit: int
    x: float
    y: float
    rot: int
    sheet: "Sheet"
    dnp: bool = False
    value: str | None = None
    footprint: str | None = None
    fields: dict = field(default_factory=dict)
    ref_off: tuple | None = None
    val_off: tuple | None = None
    show_ref: bool = True
    show_val: bool = True
    abs_pins: dict = field(default_factory=dict)  # num -> (x, y, dx, dy)
    no_connect_pins: set = field(default_factory=set)
    connected_pins: set = field(default_factory=set)

    def pin(self, num: str):
        return self.abs_pins[str(num)]


def _rot_point(px: float, py: float, rot: int):
    r = rot % 360
    if r == 0:
        return px, py
    if r == 90:
        return -py, px
    if r == 180:
        return -px, -py
    if r == 270:
        return py, -px
    raise ValueError(rot)


class Sheet:
    def __init__(self, project: "Project", key: str, filename: str, title: str,
                 paper: str = "A2", page: int = 1, subtitle: str = ""):
        self.project = project
        self.key = key
        self.filename = filename
        self.title = title
        self.subtitle = subtitle
        self.paper = paper
        self.page = page
        self.uuid = uid()
        self.inst_uuid = uid()  # uuid of the sheet symbol placed in the parent sheet
        self.body: list[str] = []
        self.symbols: list[Placed] = []
        self.used_parts: dict[str, Part] = {}
        self.pwr_counter = 0
        self._graphic_uuid = self.uuid

    # ---- placement ------------------------------------------------------
    def place(self, part: Part, ref: str, x: float, y: float, rot: int = 0,
              unit: int = 1, dnp: bool | None = None, value: str | None = None,
              footprint: str | None = None, fields: dict | None = None,
              ref_off: tuple | None = None, val_off: tuple | None = None,
              show_ref: bool = True, show_val: bool = True) -> Placed:
        x = snap(x)
        y = snap(y)
        p = Placed(part=part, ref=ref, unit=unit, x=x, y=y, rot=rot % 360,
                   sheet=self, dnp=bool(dnp) if dnp is not None else False,
                   value=value, footprint=footprint, fields=dict(fields or {}),
                   ref_off=ref_off, val_off=val_off, show_ref=show_ref, show_val=show_val)
        geo = part.pin_geometry(unit)
        for num, (px, py, ang) in geo.items():
            rx, ry = _rot_point(px, py, p.rot)
            ax, ay = x + rx, y - ry
            # outward direction: pin angle in library points toward body
            out_ang = math.radians(ang + 180.0 + p.rot)
            dx, dy_up = math.cos(out_ang), math.sin(out_ang)
            p.abs_pins[num] = (round(ax, 4), round(ay, 4), round(dx, 4), round(-dy_up, 4))
        self.symbols.append(p)
        self.used_parts[part.lib_id] = part
        # instance record is emitted by finalize() (after fields/DNP are final)
        return p

    def place_power(self, net: str, x: float, y: float, rot: int = 0) -> Placed:
        part = self.project.power_part(net)
        self.pwr_counter += 1
        ref = f"#PWR{self.page:02d}{self.pwr_counter:03d}"
        if net == "PWR_FLAG":
            ref = f"#FLG{self.page:02d}{self.pwr_counter:03d}"
        p = self.place(part, ref, x, y, rot=rot, show_ref=False, show_val=False)
        self.used_parts[part.lib_id] = part
        return p

    # ---- connectivity helpers ------------------------------------------
    def _wire(self, x1, y1, x2, y2):
        self.body.append(
            f'\t(wire (pts (xy {fnum(x1)} {fnum(y1)}) (xy {fnum(x2)} {fnum(y2)})) '
            f'(stroke (width 0) (type default)) (uuid "{uid()}"))'
        )

    def _gline(self, x1, y1, x2, y2):
        """Non-electrical schematic graphic line (used for block headers)."""
        self.body.append(
            f'\t(polyline (pts (xy {fnum(x1)} {fnum(y1)}) (xy {fnum(x2)} {fnum(y2)})) '
            f'(stroke (width 0.1524) (type solid)) (uuid "{uid()}"))'
        )

    def _junction(self, x, y):
        self.body.append(
            f'\t(junction (at {fnum(x)} {fnum(y)}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))'
        )

    def _label(self, net: str, x: float, y: float, dx: float, dy: float, glob: bool, size: float = 1.27):
        # orientation from outward vector (screen coords)
        if abs(dx) >= abs(dy):
            ang = 0 if dx > 0 else 180
        else:
            ang = 270 if dy > 0 else 90
        if glob:
            justify = {0: "left", 180: "right", 90: "left", 270: "right"}[ang]
            self.body.append(
                f'\t(global_label {q(net)} (shape bidirectional) (at {fnum(x)} {fnum(y)} {ang}) '
                f'(fields_autoplaced yes) (effects (font (size {fnum(size)} {fnum(size)})) (justify {justify})) '
                f'(uuid "{uid()}") '
                f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {fnum(x)} {fnum(y)} 0) '
                f'(effects (font (size 1.27 1.27)) (hide yes))))'
            )
        else:
            justify = {0: "left bottom", 180: "right bottom", 90: "left bottom", 270: "right bottom"}[ang]
            self.body.append(
                f'\t(label {q(net)} (at {fnum(x)} {fnum(y)} {ang}) (fields_autoplaced yes) '
                f'(effects (font (size {fnum(size)} {fnum(size)})) (justify {justify})) (uuid "{uid()}"))'
            )

    def nc(self, placed: Placed, pin_num: str):
        px, py, _, _ = placed.abs_pins[str(pin_num)]
        placed.no_connect_pins.add(str(pin_num))
        self.body.append(f'\t(no_connect (at {fnum(px)} {fnum(py)}) (uuid "{uid()}"))')

    def connect(self, placed: Placed, pin_num: str, net: str | None, kind: str = "auto",
                stub: float = 3.81, size: float = 1.27):
        """Connect one pin: None -> no-connect; power rail -> power symbol; else label."""
        pin_num = str(pin_num)
        if pin_num not in placed.abs_pins:
            raise KeyError(f"{placed.ref}: no pin {pin_num}")
        if pin_num in placed.connected_pins:
            raise RuntimeError(f"{placed.ref}.{pin_num} already connected")
        if net is None:
            self.nc(placed, pin_num)
            return
        px, py, dx, dy = placed.abs_pins[pin_num]
        if abs(dx) > 0.01:
            dx, dy = (1.0 if dx > 0 else -1.0), 0.0
        else:
            dx, dy = 0.0, (1.0 if dy > 0 else -1.0)
        ex = round(px + dx * stub, 4)
        ey = round(py + dy * stub, 4)
        self._wire(px, py, ex, ey)
        placed.connected_pins.add(pin_num)
        is_power = net in POWER_NETS or kind == "power"
        if is_power:
            self.place_power(net, ex, ey, rot=0)
        elif kind == "global" or (kind == "auto" and net in self.project.global_nets):
            self._label(net, ex, ey, dx, dy, True, size)
        else:
            self._label(net, ex, ey, dx, dy, False, size)

    def connect_all(self, placed: Placed, mapping: dict, kind: str = "auto", stub: float = 3.81,
                    default=None):
        """Connect every pin of the placed unit using mapping {pin: net}; unlisted -> default (None=nc).

        Pins already connected (e.g. by connect_bus before this call) are skipped."""
        for num in placed.abs_pins:
            if num in placed.connected_pins:
                continue
            net = mapping.get(num, mapping.get("*", default))
            self.connect(placed, num, net, kind=kind, stub=stub)

    def connect_bus(self, placed: Placed, pins: list, net: str, side: str | None = None,
                    stub: float = 3.81, kind: str = "auto", exit: str = "down"):
        """Tie a vertical column of pins (same x) to one net via a wire bus + one symbol/label.

        exit='down' extends from the bottom pin, exit='up' from the top pin."""
        pins = [p for p in pins]
        pts = [placed.abs_pins[n] for n in pins]
        xs = {round(p[0], 3) for p in pts}
        if len(xs) != 1:
            raise ValueError(f"connect_bus: pins of {placed.ref} are not in one column: {xs}")
        x = pts[0][0]
        ys = sorted(p[1] for p in pts)
        y0, y1 = ys[0], ys[-1]
        # split the bus into wire segments so every pin sits on a wire endpoint
        for ya, yb in zip(ys, ys[1:]):
            self._wire(x, ya, x, yb)
        for yy in ys[1:-1]:
            self._junction(x, yy)
        if exit == "up":
            ex, ey, dy = x, round(y0 - stub, 4), -1.0
            self._wire(x, y0, ex, ey)
        else:
            ex, ey, dy = x, round(y1 + stub, 4), 1.0
            self._wire(x, y1, ex, ey)
        for n in pins:
            if n in placed.connected_pins:
                raise RuntimeError(f"{placed.ref}.{n} already connected")
            placed.connected_pins.add(n)
        is_power = net in POWER_NETS or kind == "power"
        if is_power:
            self.place_power(net, ex, ey, rot=0)
        elif kind == "global" or (kind == "auto" and net in self.project.global_nets):
            self._label(net, ex, ey, 0.0, dy, True)
        else:
            self._label(net, ex, ey, 0.0, dy, False)

    # ---- passives helpers ----------------------------------------------
    def cap(self, ref: str, value: str, net1: str, net2: str, x: float, y: float,
            horiz: bool = False, dnp: bool = False, footprint: str | None = None) -> Placed:
        """Capacitor: pin1 = net1, pin2 = net2. Vertical by default (pin1 top)."""
        part = self.project.cap_part()
        fp = footprint or self.project.fp_cap(value)
        from . import parts as _parts
        p = self.place(part, ref, x, y, rot=90 if horiz else 0, dnp=dnp,
                       value=value, footprint=fp, fields=_parts.passive_fields(value, fp))
        self._two_pin(p, net1, net2, horiz)
        return p

    def res(self, ref: str, value: str, net1: str, net2: str, x: float, y: float,
            horiz: bool = False, dnp: bool = False, footprint: str | None = None) -> Placed:
        part = self.project.res_part()
        fp = footprint or self.project.fp_res(value)
        from . import parts as _parts
        p = self.place(part, ref, x, y, rot=90 if horiz else 0, dnp=dnp,
                       value=value, footprint=fp, fields=_parts.passive_fields(value, fp))
        self._two_pin(p, net1, net2, horiz)
        return p

    def _two_pin(self, p: Placed, net1: str, net2: str, horiz: bool):
        # pin1 at top/left, pin2 at bottom/right for rot 0/90
        if net1 is None:
            self.nc(p, "1")
        elif net1 == net2:
            raise ValueError(f"{p.ref}: both pins on same net {net1}")
        else:
            self.connect(p, "1", net1, stub=2.54)
        if net2 is None:
            self.nc(p, "2")
        else:
            self.connect(p, "2", net2, stub=2.54)

    # ---- graphics / notes ----------------------------------------------
    def note(self, x: float, y: float, text: str, size: float = 1.5, bold: bool = False,
             color=None, justify: str = "left top"):
        bold_s = " (thickness 0.3)" if bold else ""
        lines = text.split("\n")
        for i, line in enumerate(lines):
            self.body.append(
                f'\t(text {q(line)} (exclude_from_sim no) (at {fnum(x)} {fnum(y + i * size * 1.55)} 0) '
                f'(effects (font (size {fnum(size)} {fnum(size)}){bold_s}) (justify {justify})) (uuid "{uid()}"))'
            )

    def rect(self, x: float, y: float, w: float, h: float, title: str | None = None,
             stroke: float = 0.1524, dash: bool = True, fill: str = "none"):
        self.body.append(
            f'\t(rectangle (start {fnum(x)} {fnum(y)}) (end {fnum(x + w)} {fnum(y + h)}) '
            f'(stroke (width {fnum(stroke)}) (type {"dash" if dash else "solid"})) (fill (type {fill})) (uuid "{uid()}"))'
        )
        if title:
            self.note(x + 2.0, y + 2.0, title, size=1.8, bold=True)

    def block(self, x: float, y: float, w: float, h: float, title: str, notes: list[str] | None = None):
        """Functional block box with title in a header strip; returns inner origin (x, y)."""
        self.rect(x, y, w, h, title=None, dash=False, fill="none")
        # title bar line (graphic only - not an electrical wire)
        self._gline(x, y + 7.0, x + w, y + 7.0)
        self.note(x + 2.5, y + 1.8, title, size=2.0, bold=True)
        if notes:
            yy = y + h - 2.0 - (len(notes) - 1) * 2.5
            for n in notes:
                self.note(x + 2.5, yy, n, size=1.27)
                yy += 2.5
        return x, y + 7.0

    def tmp(self, x: float, y: float, net: str, label: str | None = None, glob: bool | None = None,
            stub: float = 2.54):
        """Place a test point (TestPoint symbol) connected to net."""
        part = self.project.tp_part()
        p = self.place(part, "TP", 0, 0)  # placeholder replaced below
        raise NotImplementedError

    def flag(self, net: str, x: float, y: float):
        """Place net power symbol at (x,y) tied to PWR_FLAG (x+2.54,y) - marks net as driven."""
        x = snap(x); y = snap(y)
        self.place_power(net, x, y)
        self.place_power("PWR_FLAG", x + 2.54, y)
        self._wire(x, y, x + 2.54, y)

    def testpoint(self, net: str, x: float, y: float, ref: str | None = None, glob: bool | None = None):
        part = self.project.tp_part()
        if ref is None:
            self.project.tp_counter += 1
            ref = f"TP{self.project.tp_counter}"
        p = self.place(part, ref, snap(x), snap(y), footprint="TestPoint:TestPoint_Pad_D1.0mm")
        self.connect(p, "1", net, kind="auto" if glob is None else ("global" if glob else "local"))
        return p

    # ---- output ---------------------------------------------------------
    def symbol_sexpr(self, p: Placed) -> str:
        part = p.part
        value = p.value if p.value is not None else (part.value if part.kind != "power" else part.value)
        if part.kind == "power":
            value = part.value
        footprint = p.footprint if p.footprint is not None else part.footprint
        dnp = p.dnp
        # compute property positions
        if p.ref_off:
            rx, ry, rang = p.ref_off
        elif part.kind == "box":
            g = part.box_geometry(p.unit)
            rx = p.x - g["width"] / 2.0
            ry = p.y - g["top"] - 2.54
            rang = 0
        elif part.kind == "power":
            rx, ry, rang = p.x, p.y - 5.0, 0
        else:
            rx, ry, rang = p.x + 2.0, p.y - 2.0, 0
        if p.val_off:
            vx, vy, vang = p.val_off
        elif part.kind == "box":
            g = part.box_geometry(p.unit)
            vx = p.x - g["width"] / 2.0
            vy = p.y - g["bottom"] + 2.54
            vang = 0
        elif part.kind == "power":
            vx, vy, vang = p.x, p.y + 5.0, 0
        else:
            vx, vy, vang = p.x + 2.0, p.y + 2.0, 0
        if p.rot == 90 and part.kind != "box" and not p.ref_off:
            rx, ry, rang = p.x, p.y - 2.8, 90
        if p.rot == 90 and part.kind != "box" and not p.val_off:
            vx, vy, vang = p.x, p.y + 2.8, 90
        lines = []
        lines.append(f'\t(symbol (lib_id {q(part.lib_id)}) (at {fnum(p.x)} {fnum(p.y)} {p.rot}) (unit {p.unit})')
        lines.append('\t\t(exclude_from_sim no) (in_bom %s) (on_board %s) (dnp %s)' % (
            "yes" if part.in_bom else "no", "yes" if part.on_board else "no", "yes" if dnp else "no"))
        lines.append('\t\t(fields_autoplaced yes)')
        lines.append(f'\t\t(uuid "{uid()}")')
        if part.kind == "power":
            # power symbols do not display Reference/Value fields
            lines.append(f'\t\t(property "Reference" {q(p.ref)} (at {fnum(rx)} {fnum(ry)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
            vis = "" if part.value not in ("GND",) and not part.name.startswith("PWR_GND") else ""
            lines.append(f'\t\t(property "Value" {q(part.value)} (at {fnum(vx)} {fnum(vy)} 0) (effects (font (size 1.27 1.27)){" (hide yes)" if part.value == "PWR_FLAG" else ""}))')
            lines.append(f'\t\t(property "Footprint" "" (at {fnum(p.x)} {fnum(p.y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
            lines.append(f'\t\t(property "Datasheet" "" (at {fnum(p.x)} {fnum(p.y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
            lines.append(f'\t\t(property "Description" {q(part.description)} (at {fnum(p.x)} {fnum(p.y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        else:
            hide_ref = "" if p.show_ref else " (hide yes)"
            hide_val = "" if p.show_val else " (hide yes)"
            lines.append(f'\t\t(property "Reference" {q(p.ref)} (at {fnum(rx)} {fnum(ry)} {rang}) (effects (font (size 1.27 1.27)) (justify left){hide_ref}))')
            lines.append(f'\t\t(property "Value" {q(value)} (at {fnum(vx)} {fnum(vy)} {vang}) (effects (font (size 1.27 1.27)) (justify left){hide_val}))')
            lines.append(f'\t\t(property "Footprint" {q(footprint)} (at {fnum(p.x)} {fnum(p.y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
            lines.append(f'\t\t(property "Datasheet" {q(part.datasheet)} (at {fnum(p.x)} {fnum(p.y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
            lines.append(f'\t\t(property "Description" {q(part.description)} (at {fnum(p.x)} {fnum(p.y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
            # extra BOM fields
            allf = dict(part.extra_fields)
            allf.update(p.fields)
            for k, v in allf.items():
                if v is None or v == "":
                    continue
                lines.append(f'\t\t(property {q(k)} {q(v)} (at {fnum(p.x)} {fnum(p.y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))')
        for num in p.abs_pins:
            lines.append(f'\t\t(pin {q(num)} (uuid "{uid()}"))')
        path = f"/{self.project.root_uuid}"
        if self.key != "root":
            path += f"/{self.inst_uuid}"
        lines.append('\t\t(instances')
        lines.append(f'\t\t\t(project {q(PROJECT)}')
        lines.append(f'\t\t\t\t(path {q(path)}')
        lines.append(f'\t\t\t\t\t(reference {q(p.ref)})')
        lines.append(f'\t\t\t\t\t(unit {p.unit})')
        lines.append('\t\t\t\t)')
        lines.append('\t\t\t)')
        lines.append('\t\t)')
        lines.append('\t)')
        return "\n".join(lines)

    def _paper_sexpr(self) -> str:
        if isinstance(self.paper, (tuple, list)):
            return f'(paper "User" {self.paper[1]} {self.paper[2]})'
        return f'(paper {q(self.paper)})'

    def render(self) -> str:
        libs = []
        for lib_id in sorted(self.used_parts):
            libs.append(self.used_parts[lib_id].symbol_sexpr())
        lib_block = "\n".join(libs)
        symbols = "\n".join(self.symbol_sexpr(p) for p in self.symbols)
        body = "\n".join(self.body)
        title = f'''
\t(title_block
\t\t(title {q(self.title)})
\t\t(date "2026-12-23")
\t\t(rev "rev-a-seed")
\t\t(company "Fortney Manufacturing LLC")
\t\t(comment 1 {q("CM4 / CM5 Universal Carrier - matrix-derived interface sheet seed")})
\t\t(comment 2 {q(self.subtitle or "Seed only - feature sheets, footprints and PCB layout not yet captured")})
\t\t(comment 3 {q("Licence: CERN-OHL-S-2.0 (hardware design files)")})
\t)'''
        return (
            f'(kicad_sch\n\t(version 20231120)\n\t(generator "eeschema")\n\t(generator_version "8.0")\n'
            f'\t(uuid "{self.uuid}")\n\t{self._paper_sexpr()}\n{title}\n'
            f'\t(lib_symbols\n{lib_block}\n\t)\n{body}\n{symbols}\n'
            f'\t(sheet_instances\n\t\t(path "/" (page "{self.page}"))\n\t)\n)\n'
        )


POWER_NETS = {
    "GND", "VSYS_CM", "CM_3V3", "CM_1V8", "PWR_FLAG",
}


class Project:
    def __init__(self, out_dir: str, name: str = PROJECT):
        self.out_dir = out_dir
        self.name = name
        self.root_uuid = uid()
        self.sheets: list[Sheet] = []
        self._power_parts: dict[str, Part] = {}
        self.global_nets: set[str] = set()
        self._res = None
        self._cap = None
        self._tp = None
        self.tp_counter = 0

    def sheet(self, *a, **kw) -> Sheet:
        s = Sheet(self, *a, **kw)
        self.sheets.append(s)
        return s

    def power_part(self, net: str) -> Part:
        if net not in self._power_parts:
            self._power_parts[net] = power_part(net)
        return self._power_parts[net]

    # common passive part factories (standard KiCad Device symbols)
    def res_part(self) -> Part:
        if self._res is None:
            self._res = std_part("Device", "R", "R", "R", "Resistor_SMD:R_0603_1608Metric",
                                 description="Resistor")
        return self._res

    def cap_part(self) -> Part:
        if self._cap is None:
            self._cap = std_part("Device", "C", "C", "C", "Capacitor_SMD:C_0603_1608Metric",
                                 description="Capacitor")
        return self._cap

    def tp_part(self) -> Part:
        if self._tp is None:
            self._tp = std_part("Connector", "TestPoint", "TP", "TP", "TestPoint:TestPoint_Pad_D1.0mm",
                                description="Test point")
        return self._tp

    def fp_cap(self, value: str) -> str:
        """Generic MLCC footprint: 0402 shrink, 1210 for bulk (>= 10 uF).

        Two documented exceptions keep a larger body: 100 nF / 100 V stays 0603 (no 100 V
        100 nF X7R 0402 part with stock at LCSC), and >= 1 kV parts stay 0603.
        """
        m = re.match(r"\s*([\d.]+)\s*([munpk]?)F", value)
        if m:
            v = float(m.group(1))
            mult = {"": 1.0, "m": 1e-3, "u": 1.0, "n": 1e-3, "p": 1e-6, "k": 1e3}[m.group(2)]
            uf = v * mult
        else:
            uf = 0.1
        if uf >= 10:
            return "Capacitor_SMD:C_1210_3225Metric"
        if "2kV" in value or "/1kV" in value:
            return "Capacitor_SMD:C_0603_1608Metric"
        if uf >= 0.099 and "/100V" in value:
            return "Capacitor_SMD:C_0603_1608Metric"
        return "Capacitor_SMD:C_0402_1005Metric"

    def fp_res(self, value: str) -> str:
        return "Resistor_SMD:R_0402_1005Metric"

    def render_root(self, sheet_positions: list[tuple[Sheet, float, float, float, float]], root_notes: list) -> str:
        items = []
        for s, x, y, w, h in sheet_positions:
            items.append(
                f'\t(sheet (at {fnum(x)} {fnum(y)}) (size {fnum(w)} {fnum(h)}) (fields_autoplaced yes)\n'
                f'\t\t(stroke (width 0.1524) (type solid))\n\t\t(fill (color 0 0 0 0.0000))\n'
                f'\t\t(uuid "{s.inst_uuid}")\n'
                f'\t\t(property "Sheetname" {q(s.title)} (at {fnum(x)} {fnum(y - 1.27)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
                f'\t\t(property "Sheetfile" {q(s.filename)} (at {fnum(x)} {fnum(y + h + 1.27)} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
                f'\t\t(instances (project {q(self.name)} (path "/{self.root_uuid}" (page "{s.page}"))))\n'
                f'\t)'
            )
        notes = []
        for n in root_notes:
            # tuple (x, y, text, size, bold) or plain string (placed below the sheet grid)
            if isinstance(n, str):
                x, y, text, size, bold = 20.0, 260.0, n, 1.5, False
            else:
                x, y, text, size, bold = (tuple(n) + (1.5, False))[:5]
            bold_s = " (thickness 0.3)" if bold else ""
            for i, line in enumerate(str(text).split("\n")):
                notes.append(
                    f'\t(text {q(line)} (exclude_from_sim no) (at {fnum(x)} {fnum(y + i * size * 1.55)} 0) '
                    f'(effects (font (size {fnum(size)} {fnum(size)}){bold_s}) (justify left top)) (uuid "{uid()}"))'
                )
        notes_s = "\n".join(notes)
        return (
            f'(kicad_sch\n\t(version 20231120)\n\t(generator "eeschema")\n\t(generator_version "8.0")\n'
            f'\t(uuid "{self.root_uuid}")\n\t(paper "A2")\n'
            f'\t(title_block\n\t\t(title {q("CM5 AIO V1 - Main AIO")})\n\t\t(date "2026-12-23")\n\t\t(rev "0.5")\n'
            f'\t\t(company "Fortney Manufacturing LLC")\n'
            f'\t\t(comment 1 "AgOpen Nexus - stackable 100 x 100 mm controller family")\n'
            f'\t\t(comment 2 "Hardware design files licensed CERN-OHL-S-2.0")\n'
            f'\t\t(comment 3 "Schematic rev 0.5 - layout-first field I/O rework, design review draft")\n\t)\n'
            f'\t(lib_symbols)\n{notes_s}\n' + "\n".join(items) +
            f'\n\t(sheet_instances (path "/" (page "1")))\n)\n'
        )

    def write_symbol_library(self, path: str | None = None):
        """Write the project symbol library (CM5-AIO-V1.kicad_sym) with every custom/power symbol used."""
        if path is None:
            path = os.path.join(self.out_dir, self.name + ".kicad_sym")
        blocks = {}
        for s in self.sheets:
            for lib_id, part in s.used_parts.items():
                if part.kind == "std":
                    continue
                blocks[part.name] = part
        out = ['(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor") (generator_version "8.0")']
        for name in sorted(blocks):
            blk = blocks[name].symbol_sexpr()
            blk = re.sub(r'^(\s*)\(symbol\s+"[^"]+"', lambda m: m.group(1) + '(symbol ' + q(name), blk, count=1)
            out.append(blk)
        out.append(')')
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out) + "\n")
        return path

    def write(self, root_notes: list, layout: list[tuple[Sheet, float, float, float, float]]):
        os.makedirs(self.out_dir, exist_ok=True)
        for s in self.sheets:
            path = os.path.join(self.out_dir, s.filename)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(s.render())
        with open(os.path.join(self.out_dir, self.name + ".kicad_sch"), "w", encoding="utf-8", newline="\n") as f:
            f.write(self.render_root(layout, root_notes))
