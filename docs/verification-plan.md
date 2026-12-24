<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Verification Plan

No module is “supported” because its pinout was transcribed. Support is earned in stages: **matrix-verified** (this repo), **bench-verified** (electrical checks on a physical module and carrier), and **release** (smoke suite passed on the released image). This page lists the checks that move a module between stages and the items that are currently unverified.

## 1. Gates

| Gate | Purpose | Exit criteria |
|---|---|---|
| **G0 — Data verification** | Confirm the matrix against physical modules and vendor clarifications | All critical/high “verify-hardware” items below are closed; any matrix correction is merged and regenerated |
| **G1 — Bench power and continuity** | Confirm no damage path and correct rail/strap behavior before schematic freeze or first power-up | Per-module continuity and power checks pass on a current-limited bench supply |
| **G2 — Schematic capture** | Complete feature sheets from `docs/schematic-plan.md` | ERC 0 errors, peer review checklist signed, BOM options documented |
| **G3 - Layout and pre-fab review** | Mechanical keepouts, connector current, differential pairs, power integrity | DRC 0 errors, SI/thermal review, optional J3 footprint/keepout and antenna keepout drawings, connector current verified |
| **G4 — Bring-up matrix** | Smoke-test every claimed feature on every module | All claimed features pass with recorded evidence; failures either fixed or moved to `no`/`verify` |

This repository is at the end of **G0 preparation**: matrix complete, bench plan defined, no physical measurements recorded yet.

## 2. G0 — open data verification items

| ID | Module | What to verify | Why | How |
|---|---|---|---|---|
| G0-01 | Libre Alta/Solitude | Pin 167 is GPIOX_9, not GND, on physical modules | Critical conflict C-002; standard carrier grounds pin 167 | Multimeter continuity from pin 167 to board GND and to SoC ball; ask Libre to confirm intent |
| G0-02 | ArmSoM CM5 | Pin 78 is NC; pin 76 is SDMMC0_DET_L; pin 100 is PCIE1_PWR_EN; pin 94/96 ADC 3.3 V; pin 1 GND | C-004, C-003, C-007, C-010, C-020; older sheet disagrees | Continuity/diode test on a physical module; compare with 2024-12-12 docs image |
| G0-03 | Radxa CM5/Lite | Pin 106 5V_HDMI requirement and current at VCC_SYSIN = 4.0 V; pin 73 VCCIO_FLASH voltage; pins 102/109 control voltage | C-005, C-011, C-019 | Measure with module on vendor IO board or bench fixture; scope 5V_HDMI current |
| G0-04 | Radxa CM5/Lite, Radxa CM3 | Third connector J1 position, orientation and projection; optional carrier J3 fit | C-001; mechanical J3 placement | Extract official 2D/3D files; measure samples; verify J3 mates with Radxa J1 and stays clear on non-Radxa modules when DNP |
| G0-05 | Radxa CM3 | Module revision V1.3 vs V1.32 at pins 37/92/93; VCCIO levels | Matrix pinned to V1.32 | Read module silkscreen revision; check vendor change log |
| G0-06 | Radxa CM5 | Verify J3 does not route J1-74 detect, so microSD boot remains unsupported; confirm eMMC/NVMe boot; verify optional J3 USB 3.0 host works with J1 45/47/51/53/57/59 | J3 optional; never 5 V on J3 94/96/98 | Read Radxa design note/FAQ; bench-test with J3 fitted on a Radxa module |
| G0-07 | Libre Alta/Solitude | Pin 78 reference voltage range and pin 76 SD detect polarity; PCIe mux control | C-004, C-003, C-019 | Measure on vendor carrier; inspect Libre schematic |
| G0-08 | SOQuartz | Pin 73 VCC3V3_SD output, pin 78 VCCIO6 reference, pin 100 nEXTRST timing | C-011, C-004, C-007 | Measure on Model A/B or BLADE baseboard |
| G0-09 | All | Connector footprint/stack height: Amphenol 10164227-1004A1RLF land pattern and 4.0 mm mating with each module | Mechanical fit | Vendor drawing + sample mating test |
| G0-10 | All | Per-contact current of six module power pins at 4 A continuous | Power/thermal | Connector datasheet and thermal test on bare connector |

## 3. G1 — per-module bench checklist (before first power-up on the carrier)

Run each with the carrier unpowered and then on a current-limited supply (e.g. 12 V / 1 A limit with module unplugged first).

1. **Continuity / no-short checks (carrier):**
   - `VSYS_CM` to `GND` not shorted; `5V_SYS`/`3V3_SYS` to GND not shorted.
   - `CM_3V3`, `CM_1V8`, `CM_VREF` not shorted to carrier `3V3_SYS` or GND.
   - Pin 167 has no continuity to GND.
   - `RADXA_5V_HDMI` open; pin 106 not connected to `5V_SYS`, M.2, or `GND`.
   - `SD_DET_VBAT` in the correct position; VBAT and SD_DET do not connect together.
   - USB2 host/device footprints: only one populated; `USB2_ID` to GND only in host build.
2. **Set the profile:** `VSEL` to 5V0 or 4V0 per module; fit `RADXA_5V_HDMI` only for Radxa 4.0 V; set `SD_DET_VBAT`; `VREF_SEL` = 3V3. Record the settings.
3. **No module fitted:** apply 12 V through a current-limited supply (limit 0.2 A). Verify `VSYS_CM` = 4.00 V or 5.00 V (matching VSEL), `5V_SYS` = 5.0 V, `3V3_SYS` = 3.3 V. Check load switches are **off** (`CM_3V3_VALID` false → M.2, SD, USB VBUS off). Check quiescent current.
4. **Power key / enable:** verify pin 99 is not held low externally; pressing the power key only pulls it to GND.
5. **Insert module (power off):** inspect connector alignment, J3 population rule (J3 fitted only for Radxa J1 modules; otherwise DNP), antenna keepout, and module seating. Re-check no shorts on `VSYS_CM` and that J3 pins 94/96/98 are open.
6. **First power-up:** current limit 1.5 A initially (Pi CM4/CM5, Radxa CM3, Libre, SOQuartz), 2.0 A for Radxa CM5/ArmSoM initial boot; raise only after checking. Verify:
   - module boots from its known-good medium,
   - `CM_3V3` rises to 3.3 V and `3V3_SYS` load switches enable,
   - `VSYS_CM` stays within the module’s allowed range under idle,
   - no abnormal heating or audible noise.
7. **Power measurement:** record idle, boot peak, CPU stress, and NVMe (if fitted) currents on `VSYS_CM` with a scope/energy monitor. Confirm the 4 A continuous / 6 A peak rail budget and connector thermal margin.
8. **Power-off:** verify OS shutdown and power-key behavior; confirm `VSYS_CM` discharge and no back-feeding of `CM_3V3` or I/O rails.

## 4. G4 — feature smoke suite (per module and image)

| Test | Pass criteria | Baseline / optional |
|---|---|---|
| Ethernet | 1 GbE link at 1000 Mb/s, ping and iperf3 for 5 min without drops | baseline |
| HDMI 0 | 1080p60 and 4K (where supported) display detect, EDID read, audio if used | baseline |
| USB 2 host | Enumerate keyboard and mass storage; copy 1 GB without error; VBUS within spec at 1.5 A limit | baseline |
| USB 2 device (DNP) | Host PC enumerates module for flashing/service | optional |
| microSD | Detect, mount, 1 GB read/write; boot from SD on `lite_only`/supported modules | baseline when `sd != no` |
| NVMe | PCIe link up, `lspci`/`nvme list`, 10 GB read/write, smart log | baseline where `nvme=yes`; `verify` until G0/G1 |
| Power key | Short press wake/sleep per module behavior; clean filesystem shutdown | baseline |
| RTC battery (Pi CM5) | Time retained across 5 min power-off with CR2032 on VBAT | profile-specific |
| USB 3 (DNP CM5) | USB 3 link at 5 Gb/s, 10 GB copy, no USB2 fallback errors | optional, CM5 only |
| HDMI 1 / DSI / eDP | Must remain absent and unconnected | excluded |
| Thermal | 30 min CPU + NPU + NVMe + USB stress: no throttle below vendor spec, connector/inductor < component rating | release gate |
| Suspend/resume | If the module supports it, cycle 20× with NVMe/USB attached | release gate |

## 5. Support status table

Fill this in as evidence arrives. Until then all rows are **candidate**.

| Module | Matrix | G0 | G1 | G4 | Status | Evidence / notes |
|---|---|---|---|---|---|---|
| Raspberry Pi CM4 | complete | open | — | — | candidate | Known-good bootstrap module; start here |
| Raspberry Pi CM5 | complete | open | — | — | candidate | USB3 optional block target |
| Radxa CM5 | complete | open (G0-03/04/06) | — | — | candidate | 4.0 V + RADXA_5V_HDMI; no microSD baseline |
| Radxa CM5 Lite | complete | open (as CM5) | — | — | candidate | Shares Radxa CM5 pinout; Lite SKU verification |
| Radxa CM3 | complete | open (G0-05) | — | — | candidate | V1.32 pinned; optional J3 third socket (DNP default) |
| ArmSoM CM5 | complete | open (G0-02) | — | — | candidate | 4.0 V; pin 78 NC; pin list revision |
| Libre Alta | complete | open (G0-01/07) | — | — | candidate | Preliminary vendor pinout; pin 167 NC |
| Libre Solitude | complete | open (G0-01/07) | — | — | candidate | Preliminary vendor pinout; pin 167 NC |
| SOQuartz | complete | open (G0-08) | — | — | candidate | Pin 73 open; eDP unused |

## 6. Reporting results

Open an issue using the “Hardware verification” form (or the closest issue template) with:

- module id, SKU, hardware revision, vendor serial/lot if present,
- carrier revision and profile (`VSEL`, jumpers, DNP options),
- test(s) run, instruments used, measured values (min/typ/max), pass/fail,
- photos/scope captures where useful, and any matrix correction.

If a bench result contradicts the matrix, update `data/pinout/<module>.csv`, `data/conflicts.yaml` and this plan in the same pull request, then rebuild.
