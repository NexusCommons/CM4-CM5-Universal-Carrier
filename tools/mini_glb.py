# SPDX-License-Identifier: GPL-3.0-only
"""Small dependency-light GLB mesh builder for the carrier concept models (numpy + pygltflib).

Besides flat-colour triangle meshes the builder can embed PNG base-colour textures on
named nodes (``Glb.add_texture_material`` + ``MeshData.textured_plane_y``).  The shared
hardware-viewer reads TEXCOORD_0, alphaMode MASK and embedded PNG images directly.
"""
from __future__ import annotations

import math
from collections import OrderedDict

import numpy as np
from pygltflib import (GLTF2, Accessor, Asset, Attributes, Buffer, BufferView, Image, Material,
                       Mesh, Node, PbrMetallicRoughness, Primitive, Sampler, Scene, Texture,
                       TextureInfo)

MM = 0.001  # glTF units are metres

# name -> (hex colour, metallic, roughness)
MATERIALS = {
    "pcb_edge": ("#34382b", 0.05, 0.70),
    "pcb_carrier": ("#0d2b4c", 0.08, 0.52),
    "pcb_pi": ("#237a48", 0.08, 0.54),
    "pcb_radxa": ("#145848", 0.08, 0.54),
    "pcb_radxa_cm3": ("#174c69", 0.08, 0.54),
    "pcb_armsom": ("#19384f", 0.08, 0.54),
    "pcb_libre": ("#1c2026", 0.08, 0.52),
    "pcb_soquartz": ("#1a4678", 0.08, 0.54),
    "pcb_m2": ("#101923", 0.08, 0.50),
    "gold": ("#d3aa4f", 0.86, 0.30),
    "gold_dark": ("#a37f32", 0.82, 0.36),
    "silver": ("#c3c8cd", 0.86, 0.32),
    "steel": ("#8b949d", 0.82, 0.40),
    "dark_metal": ("#3d444c", 0.72, 0.44),
    "black": ("#0f1114", 0.04, 0.56),
    "plastic": ("#1a1d22", 0.04, 0.62),
    "chip": ("#14161a", 0.04, 0.46),
    "chip2": ("#272b31", 0.04, 0.44),
    "chip_mark": ("#565d66", 0.15, 0.42),
    "ceramic": ("#b28d5f", 0.08, 0.55),
    "resistor": ("#1d1f23", 0.08, 0.55),
    "cap_blue": ("#1f4f95", 0.10, 0.44),
    "cap_red": ("#8d2f2f", 0.10, 0.44),
    "inductor": ("#2b2e33", 0.20, 0.50),
    "inductor_top": ("#3b3f45", 0.28, 0.46),
    "usb_blue": ("#155bc0", 0.08, 0.45),
    "usb_black": ("#101216", 0.04, 0.55),
    "white": ("#eef2f5", 0.04, 0.50),
    "led_green": ("#46df8a", 0.08, 0.38),
    "led_amber": ("#ffb04a", 0.08, 0.38),
    "button_red": ("#c63f3f", 0.04, 0.50),
    "keepout_cyan": ("#12c7ee", 0.08, 0.36),
    "keepout_amber": ("#ffab1a", 0.08, 0.36),
    "keepout_red": ("#ff4b55", 0.08, 0.36),
}


def srgb_to_linear(hex_color: str):
    h = hex_color.lstrip("#")
    vals = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in vals] + [1.0]


def _unit(v):
    v = np.asarray(v, dtype=np.float64)
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


class MeshData:
    """A named node's geometry, grouped by material."""

    def __init__(self, name: str):
        self.name = name
        # mat -> (verts, norms, uvs_or_None, indices)
        self.parts: dict[str, list] = OrderedDict()

    def _append(self, mat: str, verts, norms, faces, uvs=None):
        if mat not in MATERIALS:
            # textured materials are validated by Glb.save
            pass
        if mat not in self.parts:
            self.parts[mat] = ([], [], [] if uvs is not None else None, [])
        pv, pn, puv, pi = self.parts[mat]
        if uvs is None and puv is not None:
            raise ValueError(f"{self.name}: material {mat} mixes textured and flat geometry")
        if uvs is not None and puv is None:
            self.parts[mat][2] = []
            puv = self.parts[mat][2]
        base = len(pv)
        pv.extend(verts)
        pn.extend(norms)
        if uvs is not None:
            puv.extend(uvs)
        for f in faces:
            pi.append((base + f[0], base + f[1], base + f[2]))

    # ------------------------------------------------------------ basic solids
    def box(self, mat: str, cx: float, cy0: float, cz: float, sx: float, sy: float, sz: float):
        """Axis-aligned box by centre x/z, bottom y, and sizes (mm)."""
        x0, x1 = cx - sx / 2, cx + sx / 2
        y0, y1 = cy0, cy0 + sy
        z0, z1 = cz - sz / 2, cz + sz / 2
        faces = [
            ((0, 1, 0), [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)]),
            ((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]),
            ((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]),
            ((0, 0, -1), [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)]),
            ((1, 0, 0), [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)]),
            ((-1, 0, 0), [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)]),
        ]
        verts, norms, idx = [], [], []
        for n, quad in faces:
            b = len(verts)
            verts += quad
            norms += [n] * 4
            idx += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        self._append(mat, verts, norms, idx)

    def box_span(self, mat: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float):
        self.box(mat, (x0 + x1) / 2, y0, (z0 + z1) / 2, abs(x1 - x0), y1 - y0, abs(z1 - z0))

    def prism(self, mat: str, points, y0: float, y1: float, top=True, bottom=True, sides=True):
        """Extrude an XZ polygon (list of (x, z), ordered by angle around its centre)."""
        pts = [(float(x), float(z)) for x, z in points]
        n = len(pts)
        cx = sum(p[0] for p in pts) / n
        cz = sum(p[1] for p in pts) / n
        verts, norms, idx = [], [], []
        if top:
            b = len(verts)
            verts.append((cx, y1, cz)); norms.append((0, 1, 0))
            for x, z in pts:
                verts.append((x, y1, z)); norms.append((0, 1, 0))
            for i in range(n):
                idx.append((b, b + 1 + (i + 1) % n, b + 1 + i))
        if bottom:
            b = len(verts)
            verts.append((cx, y0, cz)); norms.append((0, -1, 0))
            for x, z in pts:
                verts.append((x, y0, z)); norms.append((0, -1, 0))
            for i in range(n):
                idx.append((b, b + 1 + i, b + 1 + (i + 1) % n))
        if sides:
            for i in range(n):
                x0, z0 = pts[i]; x1, z1 = pts[(i + 1) % n]
                mx, mz = (x0 + x1) / 2 - cx, (z0 + z1) / 2 - cz
                ln = math.hypot(mx, mz) or 1.0
                nrm = (mx / ln, 0.0, mz / ln)
                b = len(verts)
                verts += [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)]
                norms += [nrm] * 4
                idx += [(b, b + 2, b + 1), (b, b + 3, b + 2)]
        self._append(mat, verts, norms, idx)

    def prism_xy(self, mat: str, points, z0: float, z1: float, front=True, back=True, sides=True):
        """Extrude an XY polygon along Z (used for connector face openings and bezels)."""
        pts = [(float(x), float(y)) for x, y in points]
        n = len(pts)
        cx = sum(p[0] for p in pts) / n
        cy = sum(p[1] for p in pts) / n
        verts, norms, idx = [], [], []
        if back:
            b = len(verts)
            verts.append((cx, cy, z0)); norms.append((0, 0, -1))
            for x, y in pts:
                verts.append((x, y, z0)); norms.append((0, 0, -1))
            for i in range(n):
                idx.append((b, b + 1 + (i + 1) % n, b + 1 + i))
        if front:
            b = len(verts)
            verts.append((cx, cy, z1)); norms.append((0, 0, 1))
            for x, y in pts:
                verts.append((x, y, z1)); norms.append((0, 0, 1))
            for i in range(n):
                idx.append((b, b + 1 + i, b + 1 + (i + 1) % n))
        if sides:
            for i in range(n):
                x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
                mx, my = (x0 + x1) / 2 - cx, (y0 + y1) / 2 - cy
                ln = math.hypot(mx, my) or 1.0
                nrm = (mx / ln, my / ln, 0.0)
                b = len(verts)
                verts += [(x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)]
                norms += [nrm] * 4
                idx += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        self._append(mat, verts, norms, idx)

    def rounded_rect(self, mat: str, cx: float, cz: float, w: float, d: float, y0: float, y1: float,
                     r: float, segs: int = 6):
        r = min(r, w / 2, d / 2)
        pts = []
        corners = [(cx + w / 2 - r, cz + d / 2 - r, 0), (cx - w / 2 + r, cz + d / 2 - r, 90),
                   (cx - w / 2 + r, cz - d / 2 + r, 180), (cx + w / 2 - r, cz - d / 2 + r, 270)]
        for ox, oz, start in corners:
            for k in range(segs + 1):
                a = math.radians(start + 90.0 * k / segs)
                pts.append((ox + r * math.cos(a), oz + r * math.sin(a)))
        self.prism(mat, pts, y0, y1)

    def cylinder(self, mat: str, cx: float, cz: float, r: float, y0: float, y1: float, segs: int = 24):
        verts, norms, idx = [], [], []
        b = len(verts); verts.append((cx, y1, cz)); norms.append((0, 1, 0))
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((cx + r * math.cos(a), y1, cz + r * math.sin(a))); norms.append((0, 1, 0))
        for k in range(segs):
            idx.append((b, b + 1 + (k + 1) % segs, b + 1 + k))
        b = len(verts); verts.append((cx, y0, cz)); norms.append((0, -1, 0))
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((cx + r * math.cos(a), y0, cz + r * math.sin(a))); norms.append((0, -1, 0))
        for k in range(segs):
            idx.append((b, b + 1 + k, b + 1 + (k + 1) % segs))
        b = len(verts)
        for k in range(segs + 1):
            a = 2 * math.pi * k / segs
            x, z = cx + r * math.cos(a), cz + r * math.sin(a)
            nx, nz = math.cos(a), math.sin(a)
            verts += [(x, y0, z), (x, y1, z)]
            norms += [(nx, 0, nz), (nx, 0, nz)]
        for k in range(segs):
            v0 = b + 2 * k
            idx += [(v0, v0 + 1, v0 + 3), (v0, v0 + 3, v0 + 2)]
        self._append(mat, verts, norms, idx)

    def _basis(self, p0, p1):
        axis = np.asarray(p1, dtype=np.float64) - np.asarray(p0, dtype=np.float64)
        axis = _unit(axis)
        helper = np.array([0.0, 1.0, 0.0]) if abs(axis[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
        u = _unit(np.cross(axis, helper))
        v = _unit(np.cross(axis, u))
        return axis, u, v

    def cylinder_between(self, mat: str, p0, p1, r: float, segs: int = 20, caps: bool = True):
        """Cylinder or cone between two 3D points (mm)."""
        p0 = np.asarray(p0, dtype=np.float64); p1 = np.asarray(p1, dtype=np.float64)
        axis, bu, bv = self._basis(p0, p1)
        verts, norms, idx = [], [], []
        ring0, ring1 = [], []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            radial = math.cos(a) * bu + math.sin(a) * bv
            ring0.append(p0 + r * radial)
            ring1.append(p1 + r * radial)
        for k in range(segs):
            a0 = 2 * math.pi * k / segs
            a1 = 2 * math.pi * (k + 1) / segs
            n0 = math.cos(a0) * bu + math.sin(a0) * bv
            n1 = math.cos(a1) * bu + math.sin(a1) * bv
            base = len(verts)
            verts += [tuple(ring0[k]), tuple(ring1[k]), tuple(ring1[(k + 1) % segs]), tuple(ring0[(k + 1) % segs])]
            norms += [tuple(n0), tuple(n0), tuple(n1), tuple(n1)]
            idx += [(base, base + 2, base + 1), (base, base + 3, base + 2)]
        if caps:
            for center, ring, nrm in ((p1, ring1, axis), (p0, ring0, -axis)):
                b = len(verts)
                verts.append(tuple(center)); norms.append(tuple(nrm))
                for pt in ring:
                    verts.append(tuple(pt)); norms.append(tuple(nrm))
                for k in range(segs):
                    if nrm is axis:
                        idx.append((b, b + 1 + k, b + 1 + (k + 1) % segs))
                    else:
                        idx.append((b, b + 1 + (k + 1) % segs, b + 1 + k))
        self._append(mat, verts, norms, idx)

    def ring_between(self, mat: str, p0, p1, r_out: float, r_in: float, segs: int = 24):
        """Annular tube between two 3D points (facing along the p0->p1 axis)."""
        p0 = np.asarray(p0, dtype=np.float64); p1 = np.asarray(p1, dtype=np.float64)
        axis, bu, bv = self._basis(p0, p1)
        verts, norms, idx = [], [], []

        def radial(a):
            return math.cos(a) * bu + math.sin(a) * bv

        # outer wall
        base = len(verts)
        for k in range(segs + 1):
            a = 2 * math.pi * k / segs
            rad = radial(a)
            verts += [tuple(p0 + r_out * rad), tuple(p1 + r_out * rad)]
            norms += [tuple(rad), tuple(rad)]
        for k in range(segs):
            v0 = base + 2 * k
            idx += [(v0, v0 + 2, v0 + 3), (v0, v0 + 3, v0 + 1)]
        # inner wall
        base = len(verts)
        for k in range(segs + 1):
            a = 2 * math.pi * k / segs
            rad = radial(a)
            verts += [tuple(p0 + r_in * rad), tuple(p1 + r_in * rad)]
            norms += [tuple(-rad), tuple(-rad)]
        for k in range(segs):
            v0 = base + 2 * k
            idx += [(v0, v0 + 3, v0 + 1), (v0, v0 + 2, v0 + 3)]
        # end faces
        for center, nrm in ((p0, -axis), (p1, axis)):
            base = len(verts)
            for k in range(segs):
                a = 2 * math.pi * k / segs
                rad = radial(a)
                verts += [tuple(center + r_out * rad), tuple(center + r_in * rad)]
                norms += [tuple(nrm), tuple(nrm)]
            for k in range(segs):
                v = base + 2 * k; w = base + 2 * ((k + 1) % segs)
                if nrm is axis:
                    idx += [(v, w, w + 1), (v, w + 1, v + 1)]
                else:
                    idx += [(v, w + 1, w), (v, v + 1, w + 1)]
        self._append(mat, verts, norms, idx)

    def ring(self, mat: str, cx: float, cz: float, r_out: float, r_in: float, y0: float, y1: float, segs: int = 28):
        """Flat annulus built as an outer cylinder wall + top/bottom rings."""
        verts, norms, idx = [], [], []
        for y, ny in ((y0, -1), (y1, 1)):
            b = len(verts)
            for k in range(segs):
                a = 2 * math.pi * k / segs
                c, s = math.cos(a), math.sin(a)
                verts += [(cx + r_out * c, y, cz + r_out * s), (cx + r_in * c, y, cz + r_in * s)]
                norms += [(0, ny, 0), (0, ny, 0)]
            for k in range(segs):
                v = b + 2 * k; w = b + 2 * ((k + 1) % segs)
                if ny > 0:
                    idx += [(v, v + 1, w + 1), (v, w + 1, w)]
                else:
                    idx += [(v, w, w + 1), (v, w + 1, v + 1)]
        b = len(verts)
        for k in range(segs + 1):
            a = 2 * math.pi * k / segs
            c, s = math.cos(a), math.sin(a)
            verts += [(cx + r_out * c, y0, cz + r_out * s), (cx + r_out * c, y1, cz + r_out * s)]
            norms += [(c, 0, s), (c, 0, s)]
        for k in range(segs):
            v = b + 2 * k
            idx += [(v, v + 1, v + 3), (v, v + 3, v + 2)]
        b = len(verts)
        for k in range(segs + 1):
            a = 2 * math.pi * k / segs
            c, s = math.cos(a), math.sin(a)
            verts += [(cx + r_in * c, y0, cz + r_in * s), (cx + r_in * c, y1, cz + r_in * s)]
            norms += [(-c, 0, -s), (-c, 0, -s)]
        for k in range(segs):
            v = b + 2 * k
            idx += [(v, v + 3, v + 1), (v, v + 2, v + 3)]
        self._append(mat, verts, norms, idx)

    def frame(self, mat: str, cx: float, cz: float, w: float, d: float, y0: float, height: float,
              wall: float = 0.55):
        self.box(mat, cx, y0, cz - d / 2 + wall / 2, w, height, wall)
        self.box(mat, cx, y0, cz + d / 2 - wall / 2, w, height, wall)
        self.box(mat, cx - w / 2 + wall / 2, y0, cz, wall, height, d)
        self.box(mat, cx + w / 2 - wall / 2, y0, cz, wall, height, d)

    def dashed_frame(self, mat: str, cx: float, cz: float, w: float, d: float, y0: float, height: float,
                     wall: float = 0.55, dash: float = 2.4, gap: float = 1.2):
        """Dashed rectangular floorplan outline (axis-aligned dashes)."""
        step = dash + gap
        x0, x1 = cx - w / 2, cx + w / 2
        z0, z1 = cz - d / 2, cz + d / 2
        n_x = max(1, int(round((w + gap) / step)))
        seg = (w - gap * (n_x - 1)) / n_x
        if seg <= 0:
            n_x, seg = 1, w
        for i in range(n_x):
            xs = x0 + i * (seg + gap)
            for z in (z0 + wall / 2, z1 - wall / 2):
                self.box(mat, xs + seg / 2, y0, z, seg, height, wall)
        n_z = max(1, int(round((d + gap) / step)))
        segz = (d - gap * (n_z - 1)) / n_z
        if segz <= 0:
            n_z, segz = 1, d
        for i in range(n_z):
            zs = z0 + i * (segz + gap)
            for x in (x0 + wall / 2, x1 - wall / 2):
                self.box(mat, x, y0, zs + segz / 2, wall, height, segz)

    def pad(self, mat: str, cx: float, cz: float, y0: float, r: float = 2.4, hole: float | None = 1.4):
        self.cylinder("gold", cx, cz, r, y0, y0 + 0.04, 24)
        if hole:
            self.cylinder("black", cx, cz, hole, y0 + 0.05, y0 + 0.08, 20)

    # ------------------------------------------------------------ textured planes
    def textured_plane_y(self, mat: str, x0: float, x1: float, z0: float, z1: float, y: float, up: bool = True):
        """Textured quad in the XZ plane with a full 0..1 UV square.

        Image row 0 maps to z0 (the back/top edge in the default 3/4 view) so the
        generated PNG reads upright in the viewer.
        """
        if up:
            verts = [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)]
            norm = (0.0, 1.0, 0.0)
            uvs = [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)]
            idx = [(0, 1, 2), (0, 2, 3)]
        else:
            verts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
            norm = (0.0, -1.0, 0.0)
            # mirrored U so labels read correctly when viewed from underneath
            uvs = [(1.0, 0.0), (0.0, 0.0), (0.0, 1.0), (1.0, 1.0)]
            idx = [(0, 1, 2), (0, 2, 3)]
        self._append(mat, verts, [norm] * 4, idx, uvs=uvs)


class Glb:
    def __init__(self):
        self.groups: "OrderedDict[str, MeshData]" = OrderedDict()
        self.images: "OrderedDict[str, bytes]" = OrderedDict()
        self.texture_materials: dict[str, dict] = {}

    def group(self, name: str) -> MeshData:
        if name not in self.groups:
            self.groups[name] = MeshData(name)
        return self.groups[name]

    def add_texture_material(self, mat: str, image: str, png_bytes: bytes, metal: float = 0.05,
                             rough: float = 0.62, alpha_mask: bool = True, alpha_cutoff: float = 0.5):
        if image not in self.images:
            self.images[image] = png_bytes
        self.texture_materials[mat] = dict(image=image, metal=metal, rough=rough,
                                           alpha_mask=alpha_mask, alpha_cutoff=alpha_cutoff)

    def save(self, path: str, root_name: str):
        gltf = GLTF2(asset=Asset(version="2.0", generator="FortneyMFG mini GLB builder"))
        blob = bytearray()
        accessors, views, meshes, nodes, materials = [], [], [], [], []
        textures, images = [], []
        mat_index: dict[str, int] = {}
        image_index: dict[str, int] = {}

        def add_view(data: bytes, target=None):
            nonlocal blob
            while len(blob) % 4:
                blob.append(0)
            offset = len(blob)
            blob.extend(data)
            view = BufferView(buffer=0, byteOffset=offset, byteLength=len(data), target=target)
            views.append(view)
            return len(views) - 1

        def add_accessor(arr: np.ndarray, comp: int, typ: str, target: int, with_bounds=False):
            data = arr.tobytes()
            view_index = add_view(data, target)
            acc = Accessor(bufferView=view_index, componentType=comp, count=len(arr), type=typ)
            if with_bounds:
                acc.min = [float(x) for x in arr.min(axis=0)]
                acc.max = [float(x) for x in arr.max(axis=0)]
            accessors.append(acc)
            return len(accessors) - 1

        def ensure_material(mat: str) -> int:
            if mat in mat_index:
                return mat_index[mat]
            if mat in self.texture_materials:
                spec = self.texture_materials[mat]
                img_name = spec["image"]
                if img_name not in image_index:
                    bv = add_view(self.images[img_name])
                    images.append(Image(bufferView=bv, mimeType="image/png", name=img_name))
                    textures.append(Texture(sampler=0, source=len(images) - 1, name=img_name))
                    image_index[img_name] = len(images) - 1
                tex_index = next(i for i, im in enumerate(images) if im.name == img_name)
                m = Material(
                    name=mat,
                    alphaMode="MASK" if spec["alpha_mask"] else "OPAQUE",
                    alphaCutoff=spec["alpha_cutoff"],
                    pbrMetallicRoughness=PbrMetallicRoughness(
                        baseColorFactor=[1.0, 1.0, 1.0, 1.0],
                        baseColorTexture=TextureInfo(index=tex_index),
                        metallicFactor=spec["metal"], roughnessFactor=spec["rough"]),
                )
            else:
                if mat not in MATERIALS:
                    raise KeyError(f"unknown material {mat}")
                hexc, metal, rough = MATERIALS[mat]
                m = Material(name=mat, pbrMetallicRoughness=PbrMetallicRoughness(
                    baseColorFactor=srgb_to_linear(hexc), metallicFactor=metal, roughnessFactor=rough))
            materials.append(m)
            mat_index[mat] = len(materials) - 1
            return mat_index[mat]

        for gname, md in self.groups.items():
            prims = []
            for mat, (verts, norms, uvs, idx) in md.parts.items():
                if not idx:
                    continue
                mi = ensure_material(mat)
                # Quantize before float32 conversion so libm trig differences at the last ULP
                # (for example glibc vs Windows UCRT) cannot change the generated bytes.
                # 1e-7 m = 0.1 micron; normal/UV rounding is far below visible tolerances.
                # Adding 0.0 also normalizes signed zeros (-0.0 -> +0.0), which can differ
                # between platform math implementations and still encode different bytes.
                v = (np.round(np.asarray(verts, dtype=np.float64) * MM, 7) + 0.0).astype(np.float32)
                n = (np.round(np.asarray(norms, dtype=np.float64), 5) + 0.0).astype(np.float32)
                fa = np.asarray(idx, dtype=np.uint32).reshape(-1)
                pa = add_accessor(v, 5126, "VEC3", 34962, True)
                na = add_accessor(n, 5126, "VEC3", 34962)
                attrs = Attributes(POSITION=pa, NORMAL=na)
                if uvs is not None:
                    uv = (np.round(np.asarray(uvs, dtype=np.float64), 7) + 0.0).astype(np.float32)
                    attrs.TEXCOORD_0 = add_accessor(uv, 5126, "VEC2", 34962)
                maxidx = int(fa.max())
                if maxidx < 65535:
                    ia = add_accessor(fa.astype(np.uint16), 5123, "SCALAR", 34963)
                else:
                    ia = add_accessor(fa, 5125, "SCALAR", 34963)
                prims.append(Primitive(attributes=attrs, indices=ia, material=mi))
            meshes.append(Mesh(name=f"{gname}_mesh", primitives=prims))
            nodes.append(Node(name=gname, mesh=len(meshes) - 1))
        if len(nodes) == 1:
            nodes[0].name = root_name
            root_idx = 0
        else:
            nodes.append(Node(name=root_name, children=list(range(len(nodes)))))
            root_idx = len(nodes) - 1
        gltf.scenes = [Scene(name=root_name, nodes=[root_idx])]
        gltf.scene = 0
        gltf.nodes = nodes
        gltf.meshes = meshes
        gltf.materials = materials
        if images:
            gltf.images = images
            gltf.textures = textures
            gltf.samplers = [Sampler(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]
        gltf.accessors = accessors
        gltf.bufferViews = views
        gltf.buffers = [Buffer(byteLength=len(blob))]
        gltf.set_binary_blob(bytes(blob))
        gltf.save_binary(path)
