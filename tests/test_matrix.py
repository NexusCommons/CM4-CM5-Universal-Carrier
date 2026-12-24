# SPDX-License-Identifier: GPL-3.0-only
"""Matrix regression tests for the CM4/CM5 Universal Carrier."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "software"))
import carrier_common as cc  # noqa: E402
import capability  # noqa: E402


class MatrixDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.errors, cls.warnings = cc.validate()
        cls.model = cc.build_model()
        cls.by_pin = {p["pin"]: p for p in cls.model["pins"]}

    def test_validation_clean(self):
        self.assertEqual(self.errors, [])

    def test_nine_modules_two_hundred_pins(self):
        self.assertEqual(len(self.model["modules"]), 9)
        for rows in cc.load_raw()[4].values():
            self.assertEqual(len(rows), 200)
            self.assertEqual([int(r["pin"]) for r in rows], list(range(1, 201)))

    def test_fifty_gnd_pins_and_pin_167_open(self):
        gnd = [p for p in self.model["pins"] if p["carrier_net"] == "GND"]
        self.assertEqual(len(gnd), 50)
        self.assertNotIn(167, [p["pin"] for p in gnd])
        self.assertEqual(self.by_pin[167]["block"], "DNC")
        self.assertEqual(self.by_pin[167]["modules"]["libre-alta"]["kind"], "gpio")
        self.assertEqual(self.by_pin[167]["modules"]["libre-solitude"]["kind"], "gpio")
        self.assertEqual(self.by_pin[167]["modules"]["raspberry-pi-cm5"]["kind"], "gnd")

    def test_pin_76_profile_selector(self):
        p = self.by_pin[76]
        self.assertEqual(p["block"], "SD_DET_VBAT")
        self.assertEqual(p["status"], "profile")
        self.assertEqual(p["modules"]["raspberry-pi-cm5"]["kind"], "rtc_bat")
        self.assertEqual(p["modules"]["radxa-cm3"]["kind"], "sd_ctrl")
        self.assertEqual(p["modules"]["armsom-cm5"]["kind"], "sd_ctrl")
        self.assertIn("C-003", p["conflict_ids"])

    def test_pin_106_radxa_only_5v(self):
        p = self.by_pin[106]
        self.assertEqual(p["block"], "RADXA_5V_HDMI")
        self.assertEqual(p["status"], "profile")
        self.assertEqual(p["modules"]["radxa-cm5"]["kind"], "power_in_aux5v")
        self.assertEqual(p["modules"]["raspberry-pi-cm5"]["kind"], "pcie_ctrl")
        self.assertEqual(p["modules"]["armsom-cm5"]["kind"], "usb3")
        self.assertIn("C-005", p["conflict_ids"])

    def test_pin_78_vref_and_arm_som_nc(self):
        p = self.by_pin[78]
        self.assertEqual(p["block"], "MODULE_VREF")
        self.assertEqual(p["modules"]["armsom-cm5"]["kind"], "nc")
        for mid in cc.MODULE_ORDER:
            if mid != "armsom-cm5":
                self.assertEqual(p["modules"][mid]["kind"], "io_ref", mid)

    def test_universal_power_and_ground_groups(self):
        for pin in (1, 2, 7, 14, 144, 198):
            self.assertTrue(all(self.by_pin[pin]["modules"][m]["kind"] == "gnd" for m in cc.MODULE_ORDER))
        for pin in (77, 79, 81, 83, 85, 87):
            self.assertTrue(all(self.by_pin[pin]["modules"][m]["kind"] == "power_in" for m in cc.MODULE_ORDER))
            self.assertEqual(self.by_pin[pin]["carrier_net"], "VSYS_CM")
        for pin in (84, 86):
            self.assertTrue(all(self.by_pin[pin]["modules"][m]["kind"] == "power_out_3v3" for m in cc.MODULE_ORDER))
            self.assertEqual(self.by_pin[pin]["carrier_net"], "CM_3V3")
        for pin in (88, 90):
            self.assertTrue(all(self.by_pin[pin]["modules"][m]["kind"] == "power_out_1v8" for m in cc.MODULE_ORDER))
            self.assertEqual(self.by_pin[pin]["carrier_net"], "CM_1V8")

    def test_baseline_universal_groups(self):
        for pin in (3, 4, 5, 6, 9, 10, 11, 12, 170, 172, 176, 178, 182, 184, 188, 190, 151, 153, 199, 200,
                    103, 105, 57, 61, 62, 63, 67, 69, 75, 110, 112, 116, 118, 122, 124):
            p = self.by_pin[pin]
            self.assertEqual(p["status"], "baseline", pin)
            self.assertEqual(p["compatibility"], "universal", f"pin {pin}: {p['compatibility']}")
        for pin in (102, 109):
            p = self.by_pin[pin]
            self.assertEqual(p["status"], "baseline", pin)
            self.assertTrue(all(p["modules"][m]["kind"] == "pcie_ctrl" for m in cc.MODULE_ORDER))
            self.assertIn("C-019", p["conflict_ids"])

    def test_critical_conflicts_present(self):
        by_id = {c["id"]: c for c in self.model["conflicts"]}
        for cid in ("C-001", "C-002", "C-003", "C-005"):
            self.assertIn(cid, by_id)
            self.assertEqual(by_id[cid]["severity"], "critical")
        self.assertEqual(by_id["C-001"]["pins"], [])
        self.assertEqual(by_id["C-001"]["third_connector_pins"], [94, 96, 98])
        self.assertEqual(by_id["C-002"]["pins"], [167])
        # Third-connector pins must not leak into the dual-interface pin conflicts.
        self.assertNotIn("C-001", self.by_pin[94]["conflict_ids"])
        self.assertNotIn("C-001", self.by_pin[96]["conflict_ids"])
        self.assertNotIn("C-001", self.by_pin[98]["conflict_ids"])

    def test_radxa_cm5_lite_shares_pinout(self):
        for pin in range(1, 201):
            a = self.by_pin[pin]["modules"]["radxa-cm5"]
            b = self.by_pin[pin]["modules"]["radxa-cm5-lite"]
            for key in ("signal", "kind", "voltage_v", "direction", "alt_functions", "boot_function"):
                self.assertEqual(a[key], b[key], f"pin {pin} {key}")

    def test_libre_sd_and_rst_corrections(self):
        self.assertEqual(self.by_pin[57]["modules"]["libre-alta"]["signal"], "SD_CLK")
        self.assertEqual(self.by_pin[109]["modules"]["libre-alta"]["kind"], "pcie_ctrl")
        self.assertEqual(self.by_pin[102]["modules"]["libre-alta"]["kind"], "pcie_ctrl")
        self.assertEqual(self.by_pin[144]["modules"]["libre-solitude"]["kind"], "gnd")
        self.assertEqual(self.by_pin[80]["modules"]["armsom-cm5"]["kind"], "i2c")

    def test_generated_files_current(self):
        proc = subprocess.run([sys.executable, str(ROOT / "tools" / "build_matrix.py"), "--check"],
                              cwd=str(ROOT), capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_reference_tables_and_cards(self):
        cards = {p.stem for p in (ROOT / "matrix" / "module-cards").glob("*.md")} - {"README"}
        self.assertEqual(cards, set(cc.MODULE_ORDER))
        support = cc.load_csv(ROOT / "matrix" / "support-matrix.csv")
        self.assertEqual(len(support), 9)
        self.assertEqual({r["module_id"] for r in support}, set(cc.MODULE_ORDER))
        for r in support:
            for k in ("eth0", "hdmi0", "usb2_host", "usb3_host", "sd", "nvme"):
                self.assertIn(r[k], {"yes", "no", "optional", "verify", "lite_only"}, f"{r['module_id']}.{k}")
        conflicts = cc.load_csv(ROOT / "matrix" / "conflicts.csv")
        self.assertEqual(len(conflicts), 20)
        c1 = next(r for r in conflicts if r["id"] == "C-001")
        self.assertEqual((c1["pins"], c1["third_connector_pins"]), ("", "94;96;98"))
        radxa_card = (ROOT / "matrix" / "module-cards" / "radxa-cm5.md").read_text(encoding="utf-8")
        self.assertIn("RADXA_5V_HDMI", radxa_card)
        self.assertIn("| 76 |", radxa_card)
        self.assertNotIn("C-001", radxa_card)

    def test_optional_third_connector_j3(self):
        cm3 = cc.load_csv(cc.DATA / "third-connector" / "radxa-cm3-j1.csv")
        cm5 = cc.load_csv(cc.DATA / "third-connector" / "radxa-cm5-j1.csv")
        self.assertEqual([int(r["pin"]) for r in cm3], list(range(1, 101)))
        self.assertEqual([int(r["pin"]) for r in cm5], list(range(1, 101)))
        # V1.32 CM3 connector 3 overrides
        c3 = {int(r["pin"]): r["signal"] for r in cm3}
        self.assertEqual((c3[14], c3[26], c3[34]), ("SARADC_IN3", "NC", "PCIE_PWREN_H"))
        self.assertEqual(c3[94], "USB_5V_IN")
        c5 = {int(r["pin"]): r["signal"] for r in cm5}
        self.assertIn("GPIO", c5[94])
        net = {int(r["pin"]): r for r in cc.load_csv(ROOT / "hardware" / "netlist" / "third-connector-netlist.csv")}
        self.assertEqual(len(net), 100)
        self.assertEqual(sum(1 for r in net.values() if r["carrier_net"] == "GND"), 25)
        for pin, want in {45: "J3_USB_DP", 47: "J3_USB_DM", 51: "J3_USB3_SSTX_P",
                          53: "J3_USB3_SSTX_N", 57: "J3_USB3_SSRX_P", 59: "J3_USB3_SSRX_N"}.items():
            self.assertEqual(net[pin]["carrier_net"], want)
        for pin in (94, 96, 98):
            self.assertEqual(net[pin]["carrier_net"], "NC_NEVER_5V")
        for pin in (63, 65, 74, 78, 80, 82, 84, 86, 88, 92):
            self.assertEqual(net[pin]["carrier_net"], "NC", pin)
        tc = cc.load_csv(ROOT / "matrix" / "third-connector-compatibility.csv")
        self.assertEqual(len(tc), 100)
        for mid, status in ((m, "optional" if m in {"radxa-cm3", "radxa-cm5", "radxa-cm5-lite"} else "no")
                            for m in cc.MODULE_ORDER):
            prof = json.loads((ROOT / "software" / "profiles" / f"{mid}.json").read_text(encoding="utf-8"))
            self.assertEqual(prof["features"]["j3_usb3_host"], status, mid)
        for mid in ("radxa-cm3", "radxa-cm5", "radxa-cm5-lite"):
            prof = json.loads((ROOT / "software" / "profiles" / f"{mid}.json").read_text(encoding="utf-8"))
            self.assertEqual(prof["features"]["usb3_host"], "optional", mid)

    def test_netlist_covers_all_pins(self):
        rows = cc.load_csv(ROOT / "hardware" / "netlist" / "interface-netlist.csv")
        self.assertEqual([int(r["pin"]) for r in rows], list(range(1, 201)))
        nets = {int(r["pin"]): r["carrier_net"] for r in rows}
        self.assertEqual(nets[167], "NC")
        self.assertEqual(nets[78], "CM_VREF")
        self.assertEqual(nets[106], "RADXA_5V_HDMI")
        self.assertEqual(nets[76], "SD_DET_VBAT")

    def test_summary_counts(self):
        summary = json.loads((ROOT / "matrix" / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["pins"], 200)
        self.assertEqual(summary["modules"], 9)
        self.assertEqual(summary["matrix_rows"], 1800)
        self.assertEqual(summary["population"].get("baseline"), 100)


class SoftwareProfileTests(unittest.TestCase):
    def test_all_profiles_valid(self):
        profiles = sorted((ROOT / "software" / "profiles").glob("*.json"))
        self.assertEqual(len(profiles), 9)
        for path in profiles:
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(capability.validate_profile(data), [], path.name)
            self.assertEqual(data["module_id"], path.stem)
        self.assertEqual({p.stem for p in profiles}, set(cc.MODULE_ORDER))

    def test_wrong_radxa_jumper_rejected(self):
        data = json.loads((ROOT / "software" / "profiles" / "radxa-cm5.json").read_text(encoding="utf-8"))
        data["jumpers"]["radxa_5v_hdmi"] = "open"
        self.assertTrue(any("radxa_5v_hdmi" in e for e in capability.validate_profile(data)))

    def test_arm_som_5v_hdmi_must_be_open(self):
        data = json.loads((ROOT / "software" / "profiles" / "armsom-cm5.json").read_text(encoding="utf-8"))
        data["jumpers"]["radxa_5v_hdmi"] = "fitted"
        self.assertTrue(any("radxa_5v_hdmi" in e for e in capability.validate_profile(data)))

    def test_pi_cm5_must_use_vbat(self):
        data = json.loads((ROOT / "software" / "profiles" / "raspberry-pi-cm5.json").read_text(encoding="utf-8"))
        data["jumpers"]["sd_det_vbat"] = "SD_DET"
        self.assertTrue(any("sd_det_vbat" in e for e in capability.validate_profile(data)))


if __name__ == "__main__":
    unittest.main()
