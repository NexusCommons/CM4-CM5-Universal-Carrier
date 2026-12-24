<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Software Seed — Carrier Capability Profiles

This directory holds the small software contract between the carrier hardware and the common ARM64 userspace. See [`docs/software.md`](../docs/software.md) for the architecture and boot-chain notes.

| Path | Purpose |
|---|---|
| `schema/carrier-capability.schema.json` | JSON Schema for `fortney.carrier-capability/v1` |
| `profiles/<module>.json` | Install-time capability profile for each of the nine modules |
| `capability.py` | Dependency-free reference validator/loader and CLI |

## Use

```powershell
python software/capability.py --all
python software/capability.py software/profiles/radxa-cm5.json
```

The loader enforces install-time safety rules derived from the conflict register:

- `radxa-cm5` / `radxa-cm5-lite`: `vsel = 4V0`, `radxa_5v_hdmi = fitted`, `sd_det_vbat = OPEN`
- `armsom-cm5`: `vsel = 4V0`, `radxa_5v_hdmi = open`, `sd_det_vbat = SD_DET`
- `raspberry-pi-cm5`: `vsel = 5V0`, `radxa_5v_hdmi = open`, `sd_det_vbat = VBAT`
- `libre-alta` / `libre-solitude`: `vsel = 5V0`, `radxa_5v_hdmi = open`, `sd_det_vbat = SD_DET`
- `raspberry-pi-cm4`, `radxa-cm3`, `pine64-soquartz`: `vsel = 5V0`, `radxa_5v_hdmi = open`

A profile is a **declaration of how the board was built**, not a measurement. The boot-time check should compare the profile's `module_id` with the module detected by the firmware/device tree and refuse to start hardware services if they disagree. There is no universal carrier ID EEPROM on Rev A.

Feature values: `yes`, `no`, `optional` (requires DNP/assembly option), `verify` (must be bench-verified before claiming support), `lite_only`.

`j3_usb3_host = optional` marks the Radxa CM3/CM5/Lite combination where the optional J3 third socket and its USB 3.0 Type-A port can be fitted. J3 is DNP by default and must remain unpopulated on every other module.

Profiles use the same module ids as `data/modules.yaml`. If you add a module, add a profile and update `EXPECTED` in `capability.py` and its tests.
