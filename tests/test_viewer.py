# SPDX-License-Identifier: GPL-3.0-only
"""3D viewer manifest and GLB concept-model tests."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from pygltflib import GLTF2

ROOT = Path(__file__).resolve().parents[1]
MODULE_IDS = [
    "raspberry-pi-cm4", "raspberry-pi-cm5", "radxa-cm5", "radxa-cm5-lite", "radxa-cm3",
    "armsom-cm5", "libre-alta", "libre-solitude", "pine64-soquartz",
]


class ViewerAssetsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / "viewer.json").read_text(encoding="utf-8"))
        cls.items = [it for g in cls.manifest["groups"] for it in g["items"]]

    def test_manifest_and_groups(self):
        m = self.manifest
        self.assertEqual(m["schema"], "fortney.hardware-viewer/v1")
        self.assertTrue(m["build"]["outputs"])
        ids = {it["id"] for it in self.items}
        for want in ("carrier", "keepout_module_outline", "keepout_antenna", "keepout_j3_site",
                     "j3_optional", "pi_cm4", "pi_cm5", "radxa_cm5", "radxa_cm5_lite",
                     "radxa_cm3", "armsom_cm5", "libre_alta", "libre_solitude", "soquartz"):
            self.assertIn(want, ids)
        glbs = [it["glb"] for it in self.items]
        self.assertEqual(len(glbs), len(set(glbs)))
        j3 = next(it for it in self.items if it["id"] == "j3_optional")
        self.assertFalse(j3["default"])
        self.assertIn("94/96/98", " ".join(j3["meta"]))
        self.assertTrue(next(it for it in self.items if it["id"] == "carrier")["solo_anchor"])
        self.assertEqual(m["explode"]["enabled"], True)

    def test_every_glb_exists_and_parses(self):
        for it in self.items:
            path = ROOT / it["glb"]
            self.assertTrue(path.exists(), it["glb"])
            gltf = GLTF2().load(str(path))
            self.assertGreater(len(gltf.meshes), 0, it["glb"])
            self.assertGreater(len(gltf.materials), 0, it["glb"])
            self.assertGreater(len(gltf.scenes), 0, it["glb"])

    def test_carrier_nodes_and_inspector(self):
        gltf = GLTF2().load(str(ROOT / "models" / "carrier.glb"))
        root = gltf.nodes[gltf.scenes[0].nodes[0]]
        names = {root.name} | {gltf.nodes[c].name for c in (root.children or [])}
        expected = {"carrier", "carrier_pcb", "module_sockets", "power_input_and_regulators",
                    "ethernet_magjack", "hdmi0", "usb2_host", "microsd", "m2_nvme",
                    "profile_headers", "mounting_hardware"}
        self.assertTrue(expected <= names, sorted(expected - names))
        self.assertTrue(expected <= set(self.manifest["inspector"]))

    def test_module_overlays_and_third_connector(self):
        for mid in MODULE_IDS:
            gltf = GLTF2().load(str(ROOT / "models" / f"module-{mid}.glb"))
            node = gltf.nodes[gltf.scenes[0].nodes[0]]
            self.assertEqual(node.name, f"module_{mid}")
            self.assertIn(f"module_{mid}", self.manifest["inspector"])
        j3 = GLTF2().load(str(ROOT / "models" / "j3-optional.glb"))
        root = j3.nodes[j3.scenes[0].nodes[0]]
        self.assertEqual(root.name, "j3_optional")
        children = {j3.nodes[c].name for c in (root.children or [])}
        self.assertEqual(children, {"j3_socket", "j3_usb3_port"})
        # The Radxa overlays carry their third connector; Pi overlays do not.
        radxa_item = next(it for it in self.items if it["id"] == "radxa_cm5")
        self.assertEqual(radxa_item["glb"], "models/module-radxa-cm5.glb")

    def test_built_viewer_pages(self):
        index = (ROOT / "docs" / "index.html").read_text(encoding="utf-8", errors="ignore")
        matrix = (ROOT / "docs" / "matrix.html").read_text(encoding="utf-8", errors="ignore")
        self.assertIn("CM4 / CM5 Universal Carrier", index)
        self.assertIn("Rev A mechanical concept", index)
        self.assertIn("j3_optional", index)
        self.assertIn("Pin Matrix Explorer", matrix)
        self.assertIn("matrix.html", index)
        self.assertTrue((ROOT / "exports" / "carrier-viewer.html").exists())


if __name__ == "__main__":
    unittest.main()
