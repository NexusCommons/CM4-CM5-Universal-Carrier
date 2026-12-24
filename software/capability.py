#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Reference loader/validator for CM4/CM5 Universal Carrier capability profiles."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE_DIR = ROOT / "software" / "profiles"
SCHEMA_PATH = ROOT / "software" / "schema" / "carrier-capability.schema.json"
FEATURE_VALUES = {"yes", "no", "optional", "verify", "lite_only"}
JUMPER_VALUES = {
    "vsel": {"OFF", "5V0", "4V0"},
    "radxa_5v_hdmi": {"open", "fitted"},
    "sd_det_vbat": {"SD_DET", "VBAT", "OPEN"},
    "vref_sel": {"3V3", "1V8"},
    "boot_recovery": {"open", "fitted"},
    "eeprom_wp": {"open", "fitted"},
    "usb2_role": {"host", "device"},
    "usb3_cm5": {"dnp", "fitted"},
}
REQUIRED_JUMPERS = ["vsel", "radxa_5v_hdmi", "sd_det_vbat", "vref_sel", "usb2_role"]

# Install-time consistency rules derived from data/conflicts.yaml and docs/power.md.
EXPECTED = {
    "raspberry-pi-cm4": {"vsel": "5V0", "radxa_5v_hdmi": "open", "sd_det_vbat": "OPEN", "rail_profile": "5v0"},
    "raspberry-pi-cm5": {"vsel": "5V0", "radxa_5v_hdmi": "open", "sd_det_vbat": "VBAT", "rail_profile": "5v0"},
    "radxa-cm5": {"vsel": "4V0", "radxa_5v_hdmi": "fitted", "sd_det_vbat": "OPEN", "rail_profile": "4v0"},
    "radxa-cm5-lite": {"vsel": "4V0", "radxa_5v_hdmi": "fitted", "sd_det_vbat": "OPEN", "rail_profile": "4v0"},
    "radxa-cm3": {"vsel": "5V0", "radxa_5v_hdmi": "open", "sd_det_vbat": "SD_DET", "rail_profile": "5v0"},
    "armsom-cm5": {"vsel": "4V0", "radxa_5v_hdmi": "open", "sd_det_vbat": "SD_DET", "rail_profile": "4v0"},
    "libre-alta": {"vsel": "5V0", "radxa_5v_hdmi": "open", "sd_det_vbat": "SD_DET", "rail_profile": "5v0"},
    "libre-solitude": {"vsel": "5V0", "radxa_5v_hdmi": "open", "sd_det_vbat": "SD_DET", "rail_profile": "5v0"},
    "pine64-soquartz": {"vsel": "5V0", "radxa_5v_hdmi": "open", "sd_det_vbat": "OPEN", "rail_profile": "5v0"},
}


def validate_profile(profile: dict, schema: dict | None = None) -> list[str]:
    """Return a list of human-readable errors; empty means valid."""
    errors: list[str] = []
    if schema is None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    required = schema.get("required", [])
    for key in required:
        if key not in profile:
            errors.append(f"missing required key {key!r}")
    allowed_top = set(schema.get("properties", {}))
    for key in profile:
        if key not in allowed_top:
            errors.append(f"unknown top-level key {key!r}")
    if profile.get("schema") != "fortney.carrier-capability/v1":
        errors.append("schema must be 'fortney.carrier-capability/v1'")
    mid = profile.get("module_id")
    props = schema["properties"]
    if mid not in props["module_id"]["enum"]:
        errors.append(f"unknown module_id {mid!r}")
    if profile.get("carrier_rev") != "rev-a":
        errors.append("carrier_rev must be 'rev-a'")
    if profile.get("rail_profile") not in {"5v0", "4v0"}:
        errors.append("rail_profile must be '5v0' or '4v0'")

    jumpers = profile.get("jumpers", {})
    if not isinstance(jumpers, dict):
        errors.append("jumpers must be an object")
        jumpers = {}
    for key in REQUIRED_JUMPERS:
        if key not in jumpers:
            errors.append(f"jumpers: missing {key!r}")
    for key, value in jumpers.items():
        if key not in JUMPER_VALUES:
            errors.append(f"jumpers: unknown key {key!r}")
        elif value not in JUMPER_VALUES[key]:
            errors.append(f"jumpers.{key}: invalid value {value!r}")

    features = profile.get("features", {})
    if not isinstance(features, dict):
        errors.append("features must be an object")
        features = {}
    required_features = set(props["features"]["required"])
    for key in required_features:
        if key not in features:
            errors.append(f"features: missing {key!r}")
    for key, value in features.items():
        if key not in required_features:
            errors.append(f"features: unknown key {key!r}")
        elif value not in FEATURE_VALUES:
            errors.append(f"features.{key}: invalid value {value!r}")

    exp = EXPECTED.get(mid)
    if exp:
        if jumpers.get("vsel") != exp["vsel"]:
            errors.append(f"jumpers.vsel must be {exp['vsel']} for {mid} (else module damage or no boot)")
        if jumpers.get("radxa_5v_hdmi") != exp["radxa_5v_hdmi"]:
            errors.append(f"jumpers.radxa_5v_hdmi must be {exp['radxa_5v_hdmi']} for {mid} (pin 106 rule)")
        if jumpers.get("sd_det_vbat") != exp["sd_det_vbat"]:
            errors.append(f"jumpers.sd_det_vbat must be {exp['sd_det_vbat']} for {mid} (pin 76 rule)")
        if profile.get("rail_profile") != exp["rail_profile"]:
            errors.append(f"rail_profile must be {exp['rail_profile']} for {mid}")
    return errors


def load_profile(path: str | Path) -> dict:
    profile = json.loads(Path(path).read_text(encoding="utf-8"))
    errors = validate_profile(profile)
    if errors:
        raise ValueError("; ".join(errors))
    return profile


def summarize(profile: dict) -> str:
    yes = [k for k, v in profile["features"].items() if v == "yes"]
    other = [f"{k}={v}" for k, v in profile["features"].items() if v not in {"yes", "no"}]
    no = [k for k, v in profile["features"].items() if v == "no"]
    j = profile["jumpers"]
    lines = [
        f"{profile['module_name']} ({profile['module_id']}) on carrier {profile['carrier_rev']}",
        f"  rail: {profile['rail_profile']}  VSEL={j['vsel']}  RADXA_5V_HDMI={j['radxa_5v_hdmi']}  SD_DET_VBAT={j['sd_det_vbat']}  VREF={j.get('vref_sel','3V3')}",
        f"  USB2 role: {j.get('usb2_role','host')}  USB3_CM5: {j.get('usb3_cm5','dnp')}",
        f"  features yes: {', '.join(yes) or '-'}",
        f"  optional/verify/lite_only: {', '.join(other) or '-'}",
        f"  not supported: {', '.join(no) or '-'}",
    ]
    for note in profile.get("notes", []):
        lines.append(f"  note: {note}")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("profile", nargs="?", help="path to a capability profile JSON")
    ap.add_argument("--all", action="store_true", help="validate and summarize every profile")
    args = ap.parse_args(argv)
    if args.all:
        failed = False
        for p in sorted(PROFILE_DIR.glob("*.json")):
            prof = json.loads(p.read_text(encoding="utf-8"))
            errs = validate_profile(prof)
            if errs:
                failed = True
                print(f"FAIL {p.name}: " + "; ".join(errs))
            else:
                print(summarize(prof))
                print()
        return 1 if failed else 0
    if not args.profile:
        ap.error("provide a profile path or --all")
    path = Path(args.profile)
    prof = json.loads(path.read_text(encoding="utf-8"))
    errs = validate_profile(prof)
    if errs:
        print("INVALID: " + "; ".join(errs), file=sys.stderr)
        return 1
    print(summarize(prof))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
