# SPDX-License-Identifier: GPL-3.0-only
"""3D configurator manifest, generated GLB and snapshot tests."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

from pygltflib import GLTF2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

MODULE_IDS = [
    "raspberry-pi-cm4", "raspberry-pi-cm5", "radxa-cm5", "radxa-cm5-lite", "radxa-cm3",
    "armsom-cm5", "libre-alta", "libre-solitude", "pine64-soquartz",
]
RADXA = {"radxa-cm3", "radxa-cm5", "radxa-cm5-lite"}
NON_RADXA = set(MODULE_IDS) - RADXA
CARRIER_NODES = {
    "carrier_pcb", "mounting_hardware", "module_sockets", "power_input_and_regulators",
    "ethernet_magjack", "hdmi0", "usb2_host", "microsd", "m2_nvme", "profile_headers",
}
SNAPSHOTS = [
    "viewer-hero.jpg", "radxa-cm5-j3-lift.jpg", "viewer-keepout-plan.jpg",
    "viewer-io-edge.jpg", "viewer-bottom.jpg",
]


class ViewerAssetsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / "viewer.json").read_text(encoding="utf-8"))
        cls.controls = {c["id"]: c for c in cls.manifest["controls"]}
        cls.layers = {layer["id"]: layer for layer in cls.manifest["layers"]}
        cls.constraints = {c["id"]: c for c in cls.manifest["constraints"]}
        cls.presets = {p["id"]: p for p in cls.manifest["presets"]}
        cls.inspector = cls.manifest["inspector"]

    def test_configurator_controls_and_presets(self):
        m = self.manifest
        self.assertEqual(m["schema"], "fortney.hardware-viewer/v1")
        self.assertEqual(m["build"]["outputs"], ["docs/index.html", "exports/carrier-viewer.html"])
        self.assertEqual(set(self.controls), {"module", "show_module", "show_keepouts", "j3_fitted", "j3_usb_port"})
        module = self.controls["module"]
        self.assertEqual(module["type"], "select")
        self.assertEqual(module["default"], "raspberry-pi-cm5")
        self.assertEqual({o["value"] for o in module["options"]}, set(MODULE_IDS))
        self.assertEqual(len({o["code"] for o in module["options"]}), len(MODULE_IDS))
        self.assertIs(self.controls["show_module"]["default"], True)
        self.assertIs(self.controls["show_keepouts"]["default"], False)
        self.assertIs(self.controls["j3_fitted"]["default"], False)
        self.assertIs(self.controls["j3_usb_port"]["default"], False)
        self.assertEqual(self.controls["j3_fitted"]["false_code"], "DNP")
        self.assertEqual(self.controls["j3_fitted"]["true_code"], "FIT")
        self.assertIn("94/96/98", self.controls["j3_fitted"]["help"])

        promoted = {c["control"] for c in m["canvas_controls"]}
        self.assertEqual(promoted, {"show_module", "j3_fitted", "show_keepouts"})
        self.assertEqual(set(self.presets), {"pi_cm5", "radxa_cm5_j3", "radxa_cm3_j3", "keepout_plan", "carrier_only"})
        for preset in self.presets.values():
            for key, value in preset["controls"].items():
                self.assertIn(key, self.controls)
                if key == "module":
                    self.assertIn(value, MODULE_IDS)
        self.assertEqual(self.presets["pi_cm5"]["controls"]["module"], "raspberry-pi-cm5")
        self.assertFalse(self.presets["pi_cm5"]["controls"]["j3_fitted"])
        self.assertTrue(self.presets["radxa_cm5_j3"]["controls"]["j3_fitted"])
        self.assertTrue(self.presets["radxa_cm5_j3"]["controls"]["j3_usb_port"])
        self.assertFalse(self.presets["keepout_plan"]["controls"]["show_module"])
        self.assertTrue(self.presets["keepout_plan"]["controls"]["show_keepouts"])
        self.assertEqual(self.presets["keepout_plan"]["view"], "top")

    def test_camera_and_explode(self):
        cam = self.manifest["camera"]
        self.assertEqual(cam["default_view"], "iso")
        self.assertEqual(cam["default_frame"], "carrier")
        self.assertIn("carrier", cam["frames"])
        self.assertEqual(len(cam["frames"]["carrier"]["target"]), 3)
        self.assertGreater(cam["frames"]["carrier"]["distance"], 0.1)
        self.assertEqual(cam["view_order"], ["iso", "top", "io", "side", "bottom"])
        for view in ("iso", "top", "io", "side", "bottom"):
            self.assertIn(view, cam["views"])
        self.assertEqual(self.manifest["explode"]["enabled"], True)
        self.assertEqual(self.manifest["explode"]["max_mm"], 24)

    def test_layers_cover_all_modules_j3_and_keepouts(self):
        self.assertEqual(self.layers["carrier"]["glb"], "models/carrier.glb")
        self.assertNotIn("when", self.layers["carrier"])
        for mid in MODULE_IDS:
            layer = self.layers[f"module_{mid}"]
            self.assertEqual(layer["glb"], f"models/module-{mid}.glb")
            self.assertEqual(layer["when"], {"module": mid, "show_module": True})
            self.assertEqual(layer["explode"], 1)
        self.assertEqual(self.layers["j3_socket"]["nodes"], ["j3_socket"])
        self.assertEqual(self.layers["j3_socket"]["when"], {"j3_fitted": True})
        self.assertEqual(self.layers["j3_usb3_port"]["nodes"], ["j3_usb3_port"])
        self.assertEqual(self.layers["j3_usb3_port"]["when"], {"j3_usb_port": True})
        for lid in ("keepout_module_outline", "keepout_antenna", "keepout_j3_site"):
            self.assertEqual(self.layers[lid]["when"], {"show_keepouts": True})

    def test_every_layer_glb_parses_with_expected_nodes(self):
        glb_nodes = {}
        for layer in self.layers.values():
            path = ROOT / layer["glb"]
            self.assertTrue(path.exists(), layer["glb"])
            gltf = GLTF2().load(str(path))
            self.assertGreater(len(gltf.meshes), 0, layer["glb"])
            self.assertGreater(len(gltf.materials), 0, layer["glb"])
            self.assertGreater(len(gltf.scenes), 0, layer["glb"])
            names = set()
            for node in gltf.nodes:
                if node.name:
                    names.add(node.name)
            glb_nodes.setdefault(layer["glb"], names)
        for lid in ("j3_socket", "j3_usb3_port"):
            self.assertIn(self.layers[lid]["nodes"][0], glb_nodes["models/j3-optional.glb"])
        self.assertIn("j3_optional", glb_nodes["models/j3-optional.glb"])
        for lid in ("keepout_module_outline", "keepout_antenna", "keepout_j3_site"):
            self.assertIn(lid, glb_nodes[f"models/{lid.replace('_', '-')}.glb"])

    def test_carrier_nodes_inspector_and_textures(self):
        gltf = GLTF2().load(str(ROOT / "models" / "carrier.glb"))
        root = gltf.nodes[gltf.scenes[0].nodes[0]]
        self.assertEqual(root.name, "carrier")
        names = {gltf.nodes[c].name for c in (root.children or [])}
        self.assertEqual(names, CARRIER_NODES)
        self.assertTrue(CARRIER_NODES <= set(self.inspector), sorted(CARRIER_NODES - set(self.inspector)))
        self.assertGreaterEqual(len(gltf.images or []), 3)
        self.assertGreaterEqual(len(gltf.textures or []), 3)
        textured = [m for m in gltf.materials if m.pbrMetallicRoughness and m.pbrMetallicRoughness.baseColorTexture]
        self.assertGreaterEqual(len(textured), 3)
        self.assertEqual({m.name for m in textured}, {"tex_carrier_top", "tex_carrier_bottom", "tex_m2_card"})
        for mat in gltf.materials:
            self.assertIsNotNone(mat.pbrMetallicRoughness)
        for mesh in gltf.meshes:
            for prim in mesh.primitives:
                mat = gltf.materials[prim.material]
                if mat.pbrMetallicRoughness.baseColorTexture:
                    self.assertIsNotNone(prim.attributes.TEXCOORD_0, mat.name)
        self.assertIn("no copper routing", self.inspector["carrier_pcb"]["description"].lower())
        self.assertIn("94/96/98", self.inspector["j3_socket"]["fields"][1]["value"])
        self.assertIn("Never route 5 V", self.inspector["keepout_j3_site"]["fields"][1]["value"])

    def test_module_glbs_are_first_party_textured_overlays(self):
        overlay_counts = {}
        for mid in MODULE_IDS:
            path = ROOT / "models" / f"module-{mid}.glb"
            gltf = GLTF2().load(str(path))
            root = gltf.nodes[gltf.scenes[0].nodes[0]]
            self.assertEqual(root.name, f"module_{mid}")
            self.assertIn(f"module_{mid}", self.inspector)
            self.assertGreaterEqual(len(gltf.images or []), 2, mid)
            textured = [m for m in gltf.materials if m.pbrMetallicRoughness and m.pbrMetallicRoughness.baseColorTexture]
            self.assertGreaterEqual(len(textured), 2, mid)
            for img in gltf.images:
                bv = gltf.bufferViews[img.bufferView]
                blob = gltf.binary_blob()
                raw = blob[bv.byteOffset:bv.byteOffset + bv.byteLength]
                self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"), (mid, img.name))
            overlay_counts[mid] = sum(a.count for a in gltf.accessors if a.type == "VEC3")
        # Radxa overlays carry the extra third connector on the underside.
        for mid in RADXA:
            self.assertGreater(overlay_counts[mid], overlay_counts["raspberry-pi-cm5"], mid)
        self.assertIn("J3 stays DNP", self.inspector["module_raspberry-pi-cm5"]["fields"][2]["value"])
        self.assertIn("J3", self.inspector["module_radxa-cm5"]["fields"][1]["value"])

    def test_j3_optional_glb_nodes(self):
        gltf = GLTF2().load(str(ROOT / "models" / "j3-optional.glb"))
        root = gltf.nodes[gltf.scenes[0].nodes[0]]
        self.assertEqual(root.name, "j3_optional")
        self.assertEqual({gltf.nodes[c].name for c in (root.children or [])}, {"j3_socket", "j3_usb3_port"})
        self.assertIn("j3_socket", self.inspector)
        self.assertIn("j3_usb3_port", self.inspector)
        self.assertIn("never see 5 V", self.inspector["j3_socket"]["description"])

    def test_constraints_and_auto_select(self):
        j3_error = self.constraints["j3_non_radxa"]
        self.assertEqual(j3_error["level"], "error")
        self.assertEqual(set(j3_error["when"]["module"]), NON_RADXA)
        self.assertTrue(j3_error["when"]["j3_fitted"])
        self.assertEqual(self.constraints["usb_without_j3"]["level"], "error")
        self.assertTrue(self.constraints["usb_without_j3"]["when"]["j3_usb_port"])
        self.assertFalse(self.constraints["usb_without_j3"]["when"]["j3_fitted"])
        self.assertEqual(set(self.constraints["j3_fitted"]["when"]["module"]), RADXA)
        self.assertIn("94/96/98", self.constraints["j3_fitted"]["message"])
        self.assertIn("never see 5 V", self.constraints["j3_fitted"]["message"])
        self.assertEqual(set(self.constraints["profile_5v0"]["when"]["module"]),
                         {"raspberry-pi-cm4", "raspberry-pi-cm5", "radxa-cm3", "libre-alta", "libre-solitude", "pine64-soquartz"})
        self.assertEqual(set(self.constraints["profile_radxa4"]["when"]["module"]), {"radxa-cm5", "radxa-cm5-lite"})
        self.assertEqual(self.constraints["profile_armsom4"]["when"]["module"], "armsom-cm5")
        for cid in ("profile_5v0", "profile_radxa4", "profile_armsom4"):
            self.assertIn("VSEL", self.constraints[cid]["message"])

        rules = {r["id"]: r for r in self.manifest["auto_select"]}
        clear = rules["non_radxa_clears_j3"]
        self.assertEqual(clear["on"], ["module"])
        self.assertEqual(set(clear["when"]["module"]), NON_RADXA)
        self.assertEqual(clear["set"], {"j3_fitted": False, "j3_usb_port": False})
        usb = rules["j3_removed_clears_usb"]
        self.assertEqual(usb["when"], {"j3_fitted": False})
        self.assertEqual(usb["set"], {"j3_usb_port": False})

    def test_identifier_downloads_and_bundle(self):
        identifiers = {i["id"]: i for i in self.manifest["identifiers"]}
        self.assertEqual(set(identifiers), {"build_id"})
        template = identifiers["build_id"]["template"]
        for token in ("{module}", "{j3_fitted}", "{j3_usb_port}"):
            self.assertIn(token, template)

        downloads = {d["id"]: d for d in self.manifest["downloads"]}
        self.assertEqual(set(downloads), {"visible_glb", "quick_card", "pinout_csv"})
        self.assertEqual(downloads["visible_glb"]["kind"], "visible_glb")
        self.assertEqual(downloads["visible_glb"]["filename"], "cm4-cm5-{build_id}.glb")
        self.assertEqual(downloads["quick_card"]["kind"], "text")
        self.assertEqual(downloads["pinout_csv"]["kind"], "text")
        bundle = json.loads((ROOT / "models" / "viewer-downloads.json").read_text(encoding="utf-8"))
        self.assertEqual(set(bundle), set(MODULE_IDS))
        for mid in MODULE_IDS:
            self.assertEqual(bundle[mid]["quick_card"],
                             (ROOT / "matrix" / "module-cards" / f"{mid}.md").read_text(encoding="utf-8"))
            self.assertEqual(bundle[mid]["pinout_csv"],
                             (ROOT / "data" / "pinout" / f"{mid}.csv").read_text(encoding="utf-8"))
            self.assertGreater(len(bundle[mid]["quick_card"]), 500)
            self.assertGreater(len(bundle[mid]["pinout_csv"]), 500)

    def test_built_viewer_pages_and_snapshots(self):
        index = (ROOT / "docs" / "index.html").read_text(encoding="utf-8", errors="ignore")
        matrix = (ROOT / "docs" / "matrix.html").read_text(encoding="utf-8", errors="ignore")
        export = (ROOT / "exports" / "carrier-viewer.html").read_text(encoding="utf-8", errors="ignore")
        self.assertEqual(index, export)
        for needle in ("CM4 / CM5 Universal Carrier", "Universal", "Rev A mechanical concept",
                       "Radxa CM5 + J3", "Keepout plan",
                       "j3_socket", "keepout_j3_site", "matrix.html",
                       "models/viewer-downloads.json", "Visible scene (.glb)",
                       "CM4CM5-{module}-J3-{j3_fitted}-USB3-{j3_usb_port}"):
            self.assertIn(needle, index)
        self.assertIn("Pin Matrix Explorer", matrix)
        for name in SNAPSHOTS:
            path = ROOT / "docs" / "images" / name
            self.assertTrue(path.exists(), name)
            self.assertGreater(path.stat().st_size, 50_000, name)
            self.assertTrue(path.read_bytes().startswith(b"\xff\xd8"), name)
        for name in ("viewer-hero.jpg", "radxa-cm5-j3-lift.jpg", "viewer-keepout-plan.jpg"):
            self.assertIn(f"docs/images/{name}", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertTrue((ROOT / "docs" / "viewer.md").exists())

    def test_texture_generation_is_deterministic(self):
        from concept_surface import carrier_top_png, m2_card_png
        self.assertEqual(carrier_top_png(), carrier_top_png())
        self.assertEqual(m2_card_png(), m2_card_png())


if __name__ == "__main__":
    unittest.main()
