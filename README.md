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
  <strong>Pin compatibility reference and Rev A carrier specification for nine CM4/CM5-class ARM64 compute modules on a dual 100-pin socket.</strong>
</p>

<p align="center">
  <a href="https://fortneymanufacturingllc.github.io/CM4-CM5-Universal-Carrier/"><img alt="Live matrix explorer" src="https://img.shields.io/badge/MATRIX%20EXPLORER-Open%20in%20browser-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="matrix/summary.md"><img alt="Matrix 200 pins x 9 modules" src="https://img.shields.io/badge/MATRIX-200%20pins%20%C3%97%209%20modules-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="LICENSE"><img alt="Hardware: CERN-OHL-S-2.0" src="https://img.shields.io/badge/HARDWARE-CERN--OHL--S--2.0-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="NOTICE"><img alt="Tools GPL-3.0-only, docs CC-BY-SA-4.0" src="https://img.shields.io/badge/TOOLS%20%2F%20DOCS-GPL--3.0--only%20%2F%20CC--BY--SA--4.0-19457D?style=flat-square&labelColor=BCC4CC"></a>
</p>

## Start here

| You need | Go to |
|---|---|
| Can I fit module X on carrier Y, and what breaks? | [Live matrix explorer](https://fortneymanufacturingllc.github.io/CM4-CM5-Universal-Carrier/) · [Matrix summary](matrix/summary.md) |
| A module-specific pinout and carrier rules | [Module quick cards](matrix/module-cards/README.md) |
| The carrier design rules | [Design rules](docs/design-rules.md) · [Conflict register](docs/conflicts.md) |
| The exact pin → net assignment | [Interface netlist](hardware/netlist/interface-netlist.csv) · [Carrier contract](data/carrier-contract.yaml) |
| Power, mechanical or software requirements | [Power](docs/power.md) · [Mechanical](docs/mechanical.md) · [Software](docs/software.md) |
| What still needs bench verification | [Verification plan](docs/verification-plan.md) |
| Raw data for a spreadsheet or script | [Wide CSV](matrix/pin-compatibility.csv) · [Long CSV](matrix/pin-compatibility-long.csv) · [JSON](matrix/pin-compatibility.json) |

## Status

| Area | State |
|---|---|
| 200-pin matrix for all nine modules | Complete: 1,800 pin assignments with source, kind, voltage, direction, alternate functions and boot/reset notes |
| Carrier Rev A contract | Defined: baseline, profile, optional and do-not-connect treatment for every pin |
| Conflict register | 20 entries (4 critical, 9 high, 7 medium) with carrier rules |
| Interface netlist and KiCad interface sheet | Generated; ERC 0 errors, 60 expected single-use global-label warnings |
| Feature schematics (power, Ethernet, HDMI, USB, SD, M.2) | Not captured; specified in [Schematic plan](docs/schematic-plan.md) |
| Footprints, PCB layout, fabrication data | Not started; gated on the [verification plan](docs/verification-plan.md) |
| Matrix explorer | Live at [fortneymanufacturingllc.github.io/CM4-CM5-Universal-Carrier](https://fortneymanufacturingllc.github.io/CM4-CM5-Universal-Carrier/) |

> Do not fabricate from this repository yet. The matrix is transcribed from vendor documentation and has open hardware-verification items.

## Modules covered

| Module | SoC | CPU | NPU | Connectors | Module rail |
|---|---|---|---|---|---:|
| Raspberry Pi CM4 | BCM2711 | 4× Cortex-A72 | — | 2 | 5.0 V |
| Raspberry Pi CM5 | BCM2712 | 4× Cortex-A76 | — | 2 | 5.0 V |
| Radxa CM5 | RK3588S2 | 4× A76 + 4× A55 | 6 TOPS | 3 | 4.0 V recommended (5 V allowed) |
| Radxa CM5 Lite | RK3582 | 2× A76 + 4× A55 | 5 TOPS | 3 | 4.0 V recommended (5 V allowed) |
| Radxa CM3 | RK3566 | 4× Cortex-A55 | 0.8 TOPS | 3 | 5.0 V |
| ArmSoM CM5 | RK3576 | 4× A72 + 4× A53 | 6 TOPS | 2 | 4.0 V recommended (5.5 V max) |
| Libre Computer Alta | Amlogic A311D | 4× A73 + 2× A53 | 5 TOPS | 2 | 5.0 V |
| Libre Computer Solitude | Amlogic S905D3 | 4× Cortex-A55 | 1.2 TOPS | 2 | 5.0 V |
| Pine64 SOQuartz | RK3566 | 4× Cortex-A55 | 0.8 TOPS | 2 | 5.0 V |

## Critical pin constraints

These drive the Rev A design. Every entry has a rule and a source in the [conflict register](docs/conflicts.md).

| Pin(s) | What differs | Carrier rule |
|---|---|---|
| **Radxa J1 94/96/98** | `USB_5V_IN` (5 V) on Radxa CM3, **GPIO on Radxa CM5** | No third socket, no 5 V routed to third-connector pins; keepout only |
| **167** | GND on seven modules, **GPIOX_9** on Libre Alta/Solitude | Leave unconnected; 50 other GND pins are bonded |
| **76** | Pi CM5 **RTC battery `VBAT`**; SD card detect on Radxa CM3, ArmSoM, Libre | `SD_DET_VBAT` selector: VBAT / SD_DET / OPEN; never fit both |
| **78** | `GPIO_VREF` on eight modules; **NC on ArmSoM CM5** | Tie only to the selected `CM_3V3` or `CM_1V8`; never carrier 3V3 or GND |
| **106** | Radxa **`5V_HDMI`**; Pi/Libre `PCIE_PWR_EN`; ArmSoM `USB3_OTG0_SSTX2N` | `RADXA_5V_HDMI` jumper: fitted only for Radxa CM5/Lite at 4.0 V |
| **92, 100** | `RUN_PG` output, power button, resets, sleep, `nEXTRST`, camera GPIO, SPI MISO | Leave unconnected; no universal reset button |
| **94, 96** | Analog video DAC, USB-C CC1/CC2, SARADC/ADC or NC | Leave unconnected; 12 V DC input only, no USB-C PD |
| **73** | `SD_VDD_OVERRIDE` input, `VCCIO_FLASH` output, `VCC3V3_SD` output or NC | Leave open; optional Pi 1.8 V SD link not fitted |
| **128–142** | CM5 USB 3 port 0; CSI, analog audio or NC elsewhere | USB 3 is a DNP CM5-only block |
| **143–166** | HDMI1, DSI, USB 3, eDP, SDIO, PCM, USB 2 host, GPIO across modules | No second HDMI, no DSI, no eDP; leave unconnected |
| **16, 18, 19, 21** | Ethernet sync, fan tacho/PWM, UART, USB 2 host, LEDs | Leave unconnected; Ethernet LEDs optional on 15/17 only |
| **102, 109** | PCIe `CLKREQ#`/`PERST#`; 3.3 V on Pi and SOQuartz, bank-dependent on Radxa CM5 and Libre | 33 Ω series plus DNP level-shifter footprints; verify before claiming NVMe |
| **ArmSoM pin list** | 2024-04-22 XLSX differs from 2024-12-12 docs image at pins 76, 78, 94/96, 100 | Matrix follows the 2024-12-12 image; continuity-check hardware |

## Rev A carrier

<img src="docs/images/carrier-block-diagram.svg" alt="CM4 / CM5 Universal Carrier Rev A block diagram" width="100%">

- **Baseline I/O:** Gigabit Ethernet (3–12), HDMI 0 (151/153/170–190/199/200), USB 2.0 OTG host (101/103/105), microSD 4-bit (57/61–63/67/69/75, detect/RTC on 76), M.2 M-key PCIe x1 NVMe (102/109/110/112/116/118/122/124).
- **Power:** 12 V nominal input; `VSYS_CM` buck 4.0 V or 5.0 V (4 A continuous / 6 A peak) selected by `VSEL = OFF / 5V0 / 4V0`; `5V_SYS` 3 A; `3V3_SYS` 4 A. M.2 3.3 V, microSD VDD, USB VBUS and HDMI DDC are load-switched and gated by the module's `CM_3V3` output, which is used only as a reference/sense.
- **Optional / DNP:** CM5-only USB 3.0 host, USB-C device alternative for the OTG port, Ethernet LEDs, debug UART links, auxiliary I2C header, Pi boot button, EEPROM write-protect jumper.
- **Excluded:** second HDMI, MIPI DSI, eDP, raw 40-pin GPIO, HAT ID EEPROM, USB-C PD, analog/I2S audio, fan tachometer and pin-19 fan PWM.
- **Mechanical:** 55 × 40 mm module class on top, 4.0 mm stack (2.5 mm under-module clearance), 4× M2.5 mounting holes, third-connector keepout for Radxa CM3/CM5/CM5 Lite.
- **Software:** common ARM64 userspace; per-module bootloader, kernel and device tree; install-time capability profiles in [`software/`](software/README.md).

Detailed requirements: [Architecture](docs/architecture.md) · [Power](docs/power.md) · [Schematic plan](docs/schematic-plan.md) · [Mechanical](docs/mechanical.md) · [Software](docs/software.md).

## Matrix files

| Form | Use |
|---|---|
| [Live explorer](https://fortneymanufacturingllc.github.io/CM4-CM5-Universal-Carrier/) | Search and filter all 200 pins; click a row for treatment, conflicts and per-module details |
| [Module quick cards](matrix/module-cards/README.md) | One-page per-module reference: profile, power, special pins, conflicts, features |
| [Support matrix](matrix/support-matrix.md) | Module-selection table: feature status per module |
| [By-pin pages](matrix/by-pin/README.md) | 25-pin readable slices with all nine modules side by side |
| [Matrix summary](matrix/summary.md) | Counts, pin allocation, conflict register, universal pin groups |
| [Wide CSV](matrix/pin-compatibility.csv) | One row per pin; four columns per module |
| [Long CSV](matrix/pin-compatibility-long.csv) | 1,800 rows; one per pin-module with boot notes and contract fields |
| [JSON](matrix/pin-compatibility.json) | Full structured data for tools and notebooks |
| [Conflicts CSV](matrix/conflicts.csv) · [Modules CSV](matrix/modules.csv) | Tabular conflict register and module catalog |
| [Per-module source CSVs](data/pinout/) | Editable source of truth: `data/pinout/<module>.csv` |
| [Interface netlist](hardware/netlist/interface-netlist.csv) | Pin → carrier net/block/population for schematic capture |

**Coverage:** 200 pins × 9 modules = 1,800 assignments. Each row has a signal, kind, voltage, direction, alternate functions, boot/reset notes where documented, and a source.

**Data notes:**
- Blank `boot_function` or `reset_state` means no boot-strap behavior was documented in the reviewed source; it does not prove none exists.
- Voltages and directions are transcribed where the vendor states them; otherwise they are derived from the interface class.
- Libre's pinout is marked preliminary by Libre. Radxa CM3 is pinned to V1.32. Radxa CM5 Lite shares the Radxa CM5 V2.21 pin map; its NPU is 5 TOPS per Radxa's product brief.
- The ArmSoM pin map uses the 2024-12-12 docs image; see conflict C-020.

## Repository layout

```text
CM4-CM5-Universal-Carrier/
├─ data/
│  ├─ modules.yaml              module catalog, power budgets, caveats, sources
│  ├─ sources.yaml              vendor document registry
│  ├─ carrier-contract.yaml     Rev A pin contract and net map
│  ├─ conflicts.yaml            curated hazards with carrier rules
│  └─ pinout/<module>.csv       200-pin source matrix per module
├─ matrix/                      generated: wide/long CSV, JSON, summary, module cards, by-pin pages
├─ hardware/
│  ├─ netlist/interface-netlist.csv
│  └─ CM4-CM5-Universal-Carrier/  KiCad interface sheet seed and notes
├─ docs/                        architecture, design rules, power, schematic plan, mechanical,
│                               software, conflicts, verification plan, references, explorer
├─ software/                    capability schema, profiles and reference loader
├─ tools/  tests/  reports/     generators, validation, CI artefacts
└─ .github/workflows/           validate + Pages deployment
```

## Working with the data

Requires Python 3.11+ and PyYAML.

```powershell
python tools/build_matrix.py          # regenerate matrix, module cards, netlist, schematic seed, explorer
python tools/build_matrix.py --check  # validate data + confirm generated files are current
python -m unittest discover -s tests -v
python software/capability.py --all
```

Edit sources only: `data/pinout/*.csv`, `data/modules.yaml`, `data/sources.yaml`, `data/carrier-contract.yaml`, `data/conflicts.yaml`, `software/profiles/*.json`. Do not hand-edit `matrix/`, `docs/index.html`, the block diagram, the netlist or the KiCad seed; rebuild them.

The validator fails on missing/duplicate pins, unknown sources, overlapping carrier blocks, stale generated files, or any power/ground/reference mismatch not covered by a conflict rule. See [CONTRIBUTING.md](CONTRIBUTING.md) for adding a module or correcting a pin.

## Hardware seed

`hardware/CM4-CM5-Universal-Carrier/` contains the generated KiCad 8 interface sheet: two 100-pin sockets connected to the contract nets, with every DNC pin flagged. It is a starting sheet for schematic capture, not a complete design. Feature sheets are specified in [docs/schematic-plan.md](docs/schematic-plan.md); no footprint or PCB layout exists. See [hardware/CM4-CM5-Universal-Carrier/README.md](hardware/CM4-CM5-Universal-Carrier/README.md) for ERC results and regeneration.

## Verification

Bench gates and closed/open items are tracked in [docs/verification-plan.md](docs/verification-plan.md). The highest-value contribution is a measurement or vendor clarification that closes an open item (Libre pin 167, ArmSoM pins 76/78/100, Radxa CM5 pin 106 and PCIe levels, connector footprint).

## Contributing and licensing

See [CONTRIBUTING.md](CONTRIBUTING.md), [GOVERNANCE.md](GOVERNANCE.md) and [SECURITY.md](SECURITY.md). No CLA is currently required for ordinary contributions.

`Copyright (c) 2026 Fortney Manufacturing LLC`

| Area | License | Notes |
|---|---|---|
| Hardware data and designs: `data/`, `hardware/`, `matrix/`, `reports/`, design images | **CERN-OHL-S-2.0** | [`LICENSE`](LICENSE), [`LICENSES/CERN-OHL-S-2.0.txt`](LICENSES/CERN-OHL-S-2.0.txt) |
| Tools, tests and explorer code | **GPL-3.0-only** | [`LICENSES/GPL-3.0-only.txt`](LICENSES/GPL-3.0-only.txt); embedded matrix data remains CERN-OHL-S-2.0 |
| Documentation and renders | **CC-BY-SA-4.0** | [`LICENSES/CC-BY-SA-4.0.txt`](LICENSES/CC-BY-SA-4.0.txt) |
| Names, logos and brand assets | **All rights reserved** | [`TRADEMARKS.md`](TRADEMARKS.md) |

Vendor documents are not redistributed; pinout facts are recorded with citations. Raspberry Pi, Radxa, ArmSoM, Libre Computer, Pine64, SOQuartz, HDMI, KiCad and other names are trademarks of their respective owners. See [`NOTICE`](NOTICE) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
