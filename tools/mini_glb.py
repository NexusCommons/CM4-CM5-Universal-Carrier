# SPDX-License-Identifier: GPL-3.0-only
"""Small dependency-light GLB mesh builder for the carrier concept models (numpy + pygltflib)."""
from __future__ import annotations

import math
from collections import OrderedDict

import numpy as np
from pygltflib import (GLTF2, Accessor, Asset, Attributes, Buffer, BufferView, Material, Mesh, Node,
                       PbrMetallicRoughness, Primitive, Scene)

MM = 0.001  # glTF units are metres

# name -> (hex colour, metallic, roughness)
MATERIALS = {
    "pcb_carrier": ("#102b49", 0.15, 0.50),
    "pcb_pi": ("#2f7d4f", 0.10, 0.55),
    "pcb_radxa": ("#1c5948", 0.10, 0.55),
    "pcb_radxa_cm3": ("#1f4f6b", 0.10, 0.55),
    "pcb_armsom": ("#20384a", 0.10, 0.55),
    "pcb_libre": ("#20242b", 0.10, 0.52),
    "pcb_soquartz": ("#1f4b78", 0.10, 0.55),
    "pcb_m2": ("#141b25", 0.10, 0.50),
    "gold": ("#d6b25e", 0.85, 0.30),
    "silver": ("#b8c0c8", 0.90, 0.34),
    "steel": ("#8d98a3", 0.85, 0.40),
    "dark_metal": ("#4a525b", 0.80, 0.45),
    "black": ("#121418", 0.10, 0.60),
    "plastic": ("#1c2027", 0.05, 0.65),
    "chip": ("#1b1e23", 0.05, 0.42),
    "chip2": ("#2a2e35", 0.05, 0.42),
    "ceramic": ("#b79a70", 0.10, 0.55),
    "cap_blue": ("#23508f", 0.10, 0.45),
    "cap_red": ("#8f3030", 0.10, 0.45),
    "inductor": ("#34383e", 0.20, 0.50),
    "usb_blue": ("#1d5fb8", 0.10, 0.45),
    "usb_black": ("#15171b", 0.05, 0.55),
    "white": ("#eef2f6", 0.05, 0.50),
    "led_green": ("#54e08e", 0.10, 0.40),
    "led_amber": ("#ffb454", 0.10, 0.40),
    "button_red": ("#c94747", 0.05, 0.50),
    "keepout_cyan": ("#22c9ee", 0.10, 0.35),
    "keepout_amber": ("#ffb020", 0.10, 0.35),
    "keepout_red": ("#ff4d55", 0.10, 0.35),
}


def srgb_to_linear(hex_color: str):
    h = hex_color.lstrip("#")
    vals = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in vals] + [1.0]


def _normalize(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


class MeshData:
    """A named node's geometry, grouped by material."""

    def __init__(self, name: str):
        self.name = name
        self.parts: dict[str, tuple[list, list, list]] = OrderedDict()

    def _append(self, mat: str, verts, norms, faces):
        if mat not in MATERIALS:
            raise KeyError(f"unknown material {mat}")
        if mat not in self.parts:
            self.parts[mat] = ([], [], [])
        pv, pn, pi = self.parts[mat]
        base = len(pv)
        pv.extend(verts)
        pn.extend(norms)
        for f in faces:
            pi.append((base + f[0], base + f[1], base + f[2]))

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
                idx += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        self._append(mat, verts, norms, idx)

    def rounded_rect(self, mat: str, cx: float, cz: float, w: float, d: float, y0: float, y1: float,
                     r: float, segs: int = 5):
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
        # smooth side normals: build directly instead of prism()
        verts, norms, idx = [], [], []
        # top
        b = len(verts); verts.append((cx, y1, cz)); norms.append((0, 1, 0))
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((cx + r * math.cos(a), y1, cz + r * math.sin(a))); norms.append((0, 1, 0))
        for k in range(segs):
            idx.append((b, b + 1 + (k + 1) % segs, b + 1 + k))
        # bottom
        b = len(verts); verts.append((cx, y0, cz)); norms.append((0, -1, 0))
        for k in range(segs):
            a = 2 * math.pi * k / segs
            verts.append((cx + r * math.cos(a), y0, cz + r * math.sin(a))); norms.append((0, -1, 0))
        for k in range(segs):
            idx.append((b, b + 1 + k, b + 1 + (k + 1) % segs))
        # side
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
                    idx += [(v, w, w + 1), (v, w + 1, v + 1)]
                else:
                    idx += [(v, w + 1, w), (v, v + 1, w + 1)]
        # outer wall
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
        """Rectangular outline frame (four thin walls)."""
        self.box(mat, cx, y0, cz - d / 2 + wall / 2, w, height, wall)
        self.box(mat, cx, y0, cz + d / 2 - wall / 2, w, height, wall)
        self.box(mat, cx - w / 2 + wall / 2, y0, cz, wall, height, d)
        self.box(mat, cx + w / 2 - wall / 2, y0, cz, wall, height, d)

    def cross_bars(self, mat: str, cx: float, cz: float, w: float, d: float, y0: float, height: float,
                   wall: float = 0.45):
        """Two diagonal bars forming an X inside a w × d rectangle (uses thin boxes approximated by segmented steps)."""
        steps = 10
        for sign in (1, -1):
            for i in range(steps):
                t0, t1 = i / steps, (i + 1) / steps
                x0 = cx - w / 2 + w * t0
                x1 = cx - w / 2 + w * t1
                z0 = cz + sign * (-d / 2 + d * t0)
                z1 = cz + sign * (-d / 2 + d * t1)
                # approximate with thin axis-aligned blocks along x
                zc = (z0 + z1) / 2
                self.box(mat, (x0 + x1) / 2, y0, zc, abs(x1 - x0) + wall * 0.4, height, wall)

    def pad(self, mat: str, cx: float, cz: float, y0: float, r: float = 2.4, hole: float | None = 1.4):
        self.cylinder("gold", cx, cz, r, y0, y0 + 0.04, 24)
        if hole:
            self.cylinder("black", cx, cz, hole, y0 + 0.05, y0 + 0.08, 20)


class Glb:
    def __init__(self):
        self.groups: "OrderedDict[str, MeshData]" = OrderedDict()

    def group(self, name: str) -> MeshData:
        if name not in self.groups:
            self.groups[name] = MeshData(name)
        return self.groups[name]

    def save(self, path: str, root_name: str):
        gltf = GLTF2(asset=Asset(version="2.0", generator="FortneyMFG mini GLB builder"))
        blob = bytearray()
        accessors, views, meshes, nodes, materials = [], [], [], [], []
        mat_index: dict[str, int] = {}

        def add_accessor(arr: np.ndarray, comp: int, typ: str, target: int, with_bounds=False):
            nonlocal blob
            data = arr.tobytes()
            while len(blob) % 4:
                blob.append(0)
            offset = len(blob)
            blob.extend(data)
            view = BufferView(buffer=0, byteOffset=offset, byteLength=len(data), target=target)
            views.append(view)
            acc = Accessor(bufferView=len(views) - 1, componentType=comp, count=len(arr), type=typ)
            if with_bounds:
                acc.min = [float(x) for x in arr.min(axis=0)]
                acc.max = [float(x) for x in arr.max(axis=0)]
            accessors.append(acc)
            return len(accessors) - 1

        for gname, md in self.groups.items():
            prims = []
            for mat, (verts, norms, idx) in md.parts.items():
                if not idx:
                    continue
                if mat not in mat_index:
                    hexc, metal, rough = MATERIALS[mat]
                    materials.append(Material(name=mat, pbrMetallicRoughness=PbrMetallicRoughness(
                        baseColorFactor=srgb_to_linear(hexc), metallicFactor=metal, roughnessFactor=rough)))
                    mat_index[mat] = len(materials) - 1
                v = np.asarray(verts, dtype=np.float32) * MM
                n = np.asarray(norms, dtype=np.float32)
                fa = np.asarray(idx, dtype=np.uint32).reshape(-1)
                pa = add_accessor(v, 5126, "VEC3", 34962, True)
                na = add_accessor(n, 5126, "VEC3", 34962)
                maxidx = int(fa.max())
                if maxidx < 65535:
                    ia = add_accessor(fa.astype(np.uint16), 5123, "SCALAR", 34963)
                else:
                    ia = add_accessor(fa, 5125, "SCALAR", 34963)
                prims.append(Primitive(attributes=Attributes(POSITION=pa, NORMAL=na), indices=ia,
                                       material=mat_index[mat]))
            meshes.append(Mesh(name=f"{gname}_mesh", primitives=prims))
            nodes.append(Node(name=gname, mesh=len(meshes) - 1))
        # root parent if more than one group; otherwise a single named node is enough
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
        gltf.accessors = accessors
        gltf.bufferViews = views
        gltf.buffers = [Buffer(byteLength=len(blob))]
        gltf.set_binary_blob(bytes(blob))
        gltf.save_binary(path)
