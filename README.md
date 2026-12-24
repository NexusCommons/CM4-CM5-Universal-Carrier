<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/fortneymfg-wordmark-white.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/fortneymfg-wordmark-color.svg">
    <img src="docs/assets/fortneymfg-wordmark-color.svg" alt="FortneyMFG" width="420">
  </picture>
</p>

<h1 align="center">CM4 / CM5 Universal Carrier</h1>

<p align="center">
  <strong>One dual 100-pin carrier socket. Nine ARM64 compute modules. A 200-pin compatibility matrix built before any copper.</strong>
</p>

<p align="center">
  <a href="https://fortneymanufacturingllc.github.io/CM4-CM5-Universal-Carrier/"><img alt="Live matrix explorer" src="https://img.shields.io/badge/LIVE%20MATRIX%20EXPLORER-Open%20in%20browser-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="matrix/summary.md"><img alt="Matrix 200 pins x 9 modules" src="https://img.shields.io/badge/MATRIX-200%20pins%20%C3%97%209%20modules-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="LICENSE"><img alt="Hardware: CERN-OHL-S-2.0" src="https://img.shields.io/badge/HARDWARE-CERN--OHL--S--2.0-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="NOTICE"><img alt="Tools GPL-3.0-only, docs CC-BY-SA-4.0" src="https://img.shields.io/badge/TOOLS%20%2F%20DOCS-GPL--3.0--only%20%2F%20CC--BY--SA--4.0-19457D?style=flat-square&labelColor=BCC4CC"></a>
</p>

<p align="center">
  <a href="https://fortneymanufacturingllc.github.io/CM4-CM5-Universal-Carrier/">
    <img src="docs/images/explorer-hero.jpg" alt="FortneyMFG CM4 / CM5 Universal Carrier matrix explorer" width="920">
  </a>
</p>

<p align="center">
  <sub><strong><a href="https://fortneymanufacturingllc.github.io/CM4-CM5-Universal-Carrier/">Open the live matrix explorer &rarr;</a></strong> &nbsp;&middot;&nbsp; filter 200 pins &times; 9 modules, click any pin for carrier treatment and conflicts</sub>
</p>

## What this is

A **seed repository for a single open-hardware carrier board** that can host any of these compute modules on the same two 100-pin mezzanine connectors:

| Module | SoC | CPU | NPU | Connectors | Module rail |
|---|---|---|---|---|---:|
| Raspberry Pi CM4 | BCM2711 | 4&times; Cortex-A72 | — | 2 | 5.0 V |
| Raspberry Pi CM5 | BCM2712 | 4&times; Cortex-A76 | — | 2 | 5.0 V |
| Radxa CM5 | RK3588S2 | 4&times; A76 + 4&times; A55 | 6 TOPS | 3 | 4.0 V recommended (5 V allowed) |
| Radxa CM5 Lite | RK3582 | 2&times; A76 + 4&times; A55 | 5 TOPS &sup1; | 3 | 4.0 V recommended (5 V allowed) |
| Radxa CM3 | RK3566 | 4&times; Cortex-A55 | 0.8 TOPS | 3 | 5.0 V |
| ArmSoM CM5 | RK3576 | 4&times; A72 + 4&times; A53 | 6 TOPS | 2 | 4.0 V recommended (5.5 V max) |
| Libre Computer Alta | Amlogic A311D | 4&times; A73 + 2&times; A53 | 5 TOPS | 2 | 5.0 V |
| Libre Computer Solitude | Amlogic S905D3 | 4&times; Cortex-A55 | 1.2 TOPS | 2 | 5.0 V |
| Pine64 SOQuartz | RK3566 | 4&times; Cortex-A55 | 0.8 TOPS | 2 | 5.0 V |

&sup1; The comparison table this project started from listed no NPU for the Radxa CM5 Lite; Radxa's own product brief and launch post state RK3582 with a **5 TOPS NPU and no GPU**. The matrix records the vendor figure and flags the discrepancy.

The goal is **one carrier PCB, one application codebase, multiple supported compute modules** — valuable for an open-source project whose contributors cannot standardise on one vendor or price point. The first deliverable is not a schematic copied from the Raspberry Pi reference carrier; it is the **[pin-by-pin compatibility matrix](matrix/summary.md)** that the carrier schematic is derived from.

### Status: matrix-first architecture seed (no PCB yet)

| Area | State |
|---|---|
| 200-pin matrix for all nine modules | **Complete** — 1,800 pin assignments, alternate functions, boot notes, sources |
| Carrier Rev A contract | **Defined** — baseline, optional, profile and DNC treatment for every pin |
| Conflict register | **20 curated conflicts** (4 critical, 9 high, 7 medium) with carrier rules |
| Schematic source netlist | **Generated** — 200-pin interface netlist in [`hardware/netlist/interface-netlist.csv`](hardware/netlist/interface-netlist.csv) |
| KiCad schematic / footprint | **Skeleton only** — interface sheet and notes in [`hardware/`](hardware/CM4-CM5-Universal-Carrier/) |
| PCB layout / fabrication | **Not started** — intentionally blocked on physical verification gates |
| Matrix explorer | **Live** — self-contained [docs/index.html](docs/index.html), deployed to GitHub Pages |

> **Do not fabricate from this repository yet.** The matrix is transcribed from vendor documentation and the carrier contract is a design baseline; no schematic or layout has been ERC/DRC-checked as a complete board. Bench-verify the items in [`docs/verification-plan.md`](docs/verification-plan.md) first.

## The findings that shaped Rev A

These are the reasons the carrier is **not** a copy of the Raspberry Pi CM4/CM5 IO board. The full list, with hazards and carrier rules, is in the [conflict register](docs/conflicts.md).

| # | Finding | Why it matters | Carrier rule |
|---|---|---|---|
| C-001 | **Radxa CM3 vs CM5 third-connector pins 94/96/98**: 5 V `USB_5V_IN` on CM3, **GPIO on CM5** | Radxa explicitly warns that a Radxa CM5 on a baseboard feeding 5 V there **will be damaged** | Never fit a third socket, never route 5 V to third-connector pins; mechanical keepout only |
| C-002 | **Pin 167 is GND on seven modules but `GPIOX_9` on Libre Alta/Solitude** | Standard CM4/CM5 carriers bond pin 167 to ground, shorting a Libre GPIO | Pin 167 is **not** in the ground group; leave it unconnected (50 other GND pins remain) |
| C-003 | **Pin 76 is Pi CM5 `VBAT`** (RTC coin cell, 2.5–3.5 V) but **SD card detect** on Radxa CM3, ArmSoM and Libre | A grounded card-detect switch shorts the RTC battery; a coin cell back-feeds `VIO` on detect inputs | 3-pin selector `SD_DET_VBAT`: VBAT / SD_DET / OPEN; never fit both |
| C-004 | **Pin 78 is `GPIO_VREF` on eight modules but NC on ArmSoM CM5** | Pi requires the pin tied to its 3.3 V or 1.8 V output before boot; older ArmSoM sheet listed `VRTC` | Tie pin 78 only to selected `CM_3V3` / `CM_1V8`; never to carrier 3.3 V or ground; verify NC on hardware |
| C-005 | **Pin 106 is Radxa `5V_HDMI`**, Pi/Libre `PCIE_PWR_EN` (3.3 V), ArmSoM `USB3_OTG0_SSTX2N` | Radxa needs 5 V here when `VCC_SYSIN` is 4.0 V; 5 V on the other modules damages a control output or USB 3 lane | `RADXA_5V_HDMI` 2-pin jumper, open by default, fitted **only** for Radxa CM5/Lite on the 4.0 V profile |
| C-006/7 | **Pins 92 and 100** mix `RUN_PG` output, power button, resets, sleep, `nEXTRST`, camera GPIO and SPI MISO | A shared reset button fights an output or puts a module to sleep | Both pins stay unconnected; no universal reset button |
| C-010 | **Pins 94/96** are analog video DAC (CM4), USB-C CC1/CC2 (CM5), SARADC/ADC or NC | Only CM5 uses USB-C PD; other modules are 1.8 V/3.3 V analog or NC | Unconnected; 12 V DC input instead of USB-C PD |
| C-011 | **Pin 73** is `SD_VDD_OVERRIDE` input, `VCCIO_FLASH` output, `VCC3V3_SD` output or NC | Two modules can drive power outputs onto the same net | Leave pin 73 open; no 1.8 V SD override in baseline |
| C-012/13 | **Pins 128–142** are CM5 USB 3 port 0, but CSI / analog audio / NC elsewhere; **143–166** mix HDMI1, DSI, eDP, USB3, SDIO | Optional USB 3 or a second display port is not portable | USB 3 is a **DNP CM5-only** block; no second HDMI / DSI / eDP |
| C-016/17/18 | **Pins 16/18/19/21** mix Ethernet sync, fan tacho/PWM, UART, USB 2 host and LEDs | No single function is common | Left unconnected; Ethernet LEDs optional on pins 15/17 only |
| C-019 | **PCIe control pins 102/109** may be 1.8 V on Radxa CM5 or selectable VIO on Libre | M.2 expects 3.3 V `PERST#`/`CLKREQ#` | 33 &Omega; series + DNP level-shifter footprints; bench verify before claiming NVMe support |
| C-020 | **ArmSoM vendor pin list changed** between the 2024-04-22 XLSX and the 2024-12-12 docs image | Pin 76, 78, 94/96 and 100 changed meaning | Matrix uses the newer image; continuity-check a physical module |

## Rev A carrier at a glance

<p align="center">
  <img src="docs/images/carrier-block-diagram.svg" alt="CM4 / CM5 Universal Carrier Rev A architecture block diagram" width="100%">
</p>

The [carrier contract](data/carrier-contract.yaml) is deliberately conservative:

- **Universal baseline:** Gigabit Ethernet (pins 3–12), HDMI 0 (151/153/170–190/199/200), USB 2.0 OTG host (101/103/105), microSD 4-bit (57/61–63/67/69/75, detect/RTC on 76), and M.2 M-key PCIe x1 NVMe (102/109/110/112/116/118/122/124).
- **Power:** 12 V nominal input → dedicated `VSYS_CM` buck (4.0 V or 5.0 V selected by a physical `OFF / 5V0 / 4V0` switch, 4 A continuous / 6 A peak), `5V_SYS` 3 A, `3V3_SYS` 4 A. All carrier-side I/O power (M.2 3.3 V, SD VDD, USB VBUS, HDMI DDC) is load-switched and gated by the module's own `CM_3V3` output, which is sense/reference only.
- **Optional / DNP:** CM5-only USB 3.0 host port, USB-C device alternative for the OTG port, Ethernet LEDs, debug UART links, auxiliary I2C header, boot-recovery button, EEPROM write-protect jumper.
- **Deliberately excluded:** second HDMI, all MIPI DSI, eDP, raw 40-pin GPIO header, HAT ID EEPROM, USB-C PD, analog/I2S audio, fan tachometer and pin-19 fan PWM.
- **Mechanical:** 55 &times; 40 mm module class on top, 4.0 mm stack (2.5 mm under-module clearance), 4&times; M2.5 mounting holes, and a **third-connector keepout** for Radxa CM3 / CM5 / CM5 Lite.
- **Software:** one common ARM64 userspace; per-module U-Boot, kernel and device tree; a carrier capability descriptor that tells userspace which features are fitted.

See [`docs/architecture.md`](docs/architecture.md) for the complete rationale and [`docs/schematic-plan.md`](docs/schematic-plan.md) for the derived sheet-by-sheet schematic plan.

## Pin-by-pin matrix

| Form | Use it for |
|---|---|
| [**Live explorer**](https://fortneymanufacturingllc.github.io/CM4-CM5-Universal-Carrier/) | Search/filter all 200 pins, click a row for treatment, conflicts, boot notes and alternate functions |
| [**Matrix summary**](matrix/summary.md) | Counts, module table, feature list, pin allocation, conflict register, universal pin groups |
| [**By-pin pages**](matrix/by-pin/README.md) | 25-pin readable slices with all nine modules side by side |
| [**Wide CSV**](matrix/pin-compatibility.csv) | One row per pin, four columns per module (signal, kind, voltage, direction) |
| [**Long CSV**](matrix/pin-compatibility-long.csv) | 1,800 rows: one per pin-module, with alt functions, boot/reset notes and contract fields |
| [**JSON**](matrix/pin-compatibility.json) | Full structured matrix for tools and notebooks |
| [**Per-module source CSVs**](data/pinout/) | Editable source of truth: `data/pinout/<module>.csv` (200 rows each) |
| [**Interface netlist**](hardware/netlist/interface-netlist.csv) | 200 pins → carrier net, block and population for schematic capture |

Coverage: **200 pins &times; 9 modules = 1,800 assignments**. Every pin has signal, kind, voltage, direction, alternate functions, boot/reset notes where documented, and a vendor source. Every power/ground/reference mismatch is required by the validator to be covered by a curated conflict.

**Data honesty:** blank `boot_function` / `reset_state` means no boot-strap behavior was documented in the reviewed vendor source for that pin — it is not proof that none exists. Voltages and directions are transcribed where the vendor states them and otherwise derived from the pin's interface class. The Libre pinout is marked **preliminary and not final** by its vendor. The ArmSoM pinout follows the newer 2024-12-12 docs image and is flagged for hardware verification. See [`docs/verification-plan.md`](docs/verification-plan.md).

## Repository layout

```text
CM4-CM5-Universal-Carrier/
├─ data/
│  ├─ modules.yaml                  module catalog, power budgets, caveats, sources
│  ├─ sources.yaml                  vendor document registry (URLs, revisions, use)
│  ├─ carrier-contract.yaml         Rev A pin contract: baseline / profile / optional / DNC
│  ├─ conflicts.yaml                20 curated hazards with carrier rules
│  └─ pinout/<module>.csv           200-pin source matrix per module (editable truth)
├─ matrix/                          generated: wide/long CSV, JSON, summary, 25-pin slices
├─ hardware/
│  ├─ netlist/interface-netlist.csv generated 200-pin carrier netlist
│  └─ CM4-CM5-Universal-Carrier/    KiCad interface sheet / hardware notes
├─ docs/
│  ├─ index.html                    generated self-contained matrix explorer (Pages)
│  ├─ architecture.md, power.md, schematic-plan.md, mechanical.md
│  ├─ software.md, conflicts.md, verification-plan.md, REFERENCES.md
│  ├─ images/carrier-block-diagram.svg
│  └─ assets/                       FortneyMFG wordmark and favicon
├─ tools/                           matrix builder, explorer builder, diagram, validators
├─ tests/                           matrix invariants and regression tests
├─ reports/validation.json          generated validation report
├─ .github/workflows/               validate + Pages deployment
└─ NOTICE, LICENSES/, CONTRIBUTING.md, GOVERNANCE.md, SECURITY.md, TRADEMARKS.md
```

## Quick start

Requires Python 3.11+ and PyYAML (`pip install pyyaml`).

```powershell
python tools/build_matrix.py          # regenerate matrix, netlist, explorer and diagram
python tools/build_matrix.py --check  # validate data + confirm generated files are current
python -m unittest discover -s tests -v
```

Edit only the source data (`data/pinout/*.csv`, `modules.yaml`, `sources.yaml`, `carrier-contract.yaml`, `conflicts.yaml`), then rebuild. The validator fails on missing pins, duplicate contract assignments, unknown sources, uncovered power/ground mismatches, or stale generated files.

To edit the carrier baseline, change the relevant block in `data/carrier-contract.yaml` and/or add a `net_map` entry. To add a module, add its metadata, a 200-row pinout CSV, profile assignment, and rebuild. To add a conflict, add an entry to `data/conflicts.yaml` with pins, modules, severity, hazard, carrier rule and sources.

## KiCad hardware seed

`hardware/CM4-CM5-Universal-Carrier/` contains the matrix-derived KiCad 8 interface sheet and hardware notes. It is a **design seed, not a finished schematic**: the interface sheet instantiates the two 100-pin sockets and maps every pin to the carrier contract netlist, while the feature circuits are specified in [`docs/schematic-plan.md`](docs/schematic-plan.md). No PCB layout exists.

## Contributing

Corrections from module owners and people with hardware on the bench are especially welcome. See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`GOVERNANCE.md`](GOVERNANCE.md) and [`SECURITY.md`](SECURITY.md). No contributor license agreement is currently required for ordinary contributions. If you have a physical module, the highest-value contribution is a continuity/power measurement that closes an item in the verification plan.

## Licensing

`Copyright (c) 2026 Fortney Manufacturing LLC`

| Area | License | Notes |
|---|---|---|
| Hardware: `data/` facts + schematics, `hardware/`, `matrix/`, `reports/`, images of the design | **CERN-OHL-S-2.0** | Primary license in [`LICENSE`](LICENSE); commercial manufacture and sale permitted under its terms |
| Tools: `tools/`, `tests/`, explorer code in `docs/index.html` | **GPL-3.0-only** | [`LICENSES/GPL-3.0-only.txt`](LICENSES/GPL-3.0-only.txt); embedded matrix data stays CERN-OHL-S-2.0 |
| Documentation: `README.md`, `docs/*.md`, policy documents, renders | **CC-BY-SA-4.0** | [`LICENSES/CC-BY-SA-4.0.txt`](LICENSES/CC-BY-SA-4.0.txt) |
| Names, logos and brand assets | **All rights reserved** | [`TRADEMARKS.md`](TRADEMARKS.md) |

Third-party vendor documents are **not redistributed**; only pinout facts and citations are recorded. Raspberry Pi, Radxa, ArmSoM, Libre Computer, Pine64, SOQuartz, HDMI, KiCad and all other names are trademarks of their respective owners; no affiliation or endorsement is implied. See [`NOTICE`](NOTICE) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
