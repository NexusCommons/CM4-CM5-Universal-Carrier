<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# References

Primary sources were retrieved on **2026-12-23**. Vendor documents are **not redistributed** in this repository; pinout facts and short quotations are recorded in our own schema. The machine-readable registry with URLs, revisions and use notes is [`data/sources.yaml`](../data/sources.yaml).

## Raspberry Pi

| Source | Document / revision | Used for |
|---|---|---|
| `rpi-cm5-datasheet` | [Compute Module 5 datasheet, RP-008180-DS-8 (2026-11-20)](https://pip-assets.raspberrypi.com/categories/944-raspberry-pi-compute-module-5/documents/RP-008180-DS-8-cm5-datasheet.pdf) | CM5 pinout Table 4, alias functions, GPIO/HDMI electricals, power/sequencing |
| `rpi-cm4-datasheet` | [Compute Module 4 datasheet, RP-008168-DS-4 (2026-06-30)](https://pip-assets.raspberrypi.com/categories/634-raspberry-pi-compute-module-4/documents/RP-008168-DS-4-cm4-datasheet.pdf) | CM4 pinout Table 6, GPIO alternate functions, power |
| `rpi-cm5-forward-guidance` | [CM5 forward guidance, RP-005110-WP-7 (2024-06-25)](https://pip-assets.raspberrypi.com/categories/945-forward-guidance/documents/RP-005110-WP-7-CM5%20Forward%20Guidance.pdf) | Connector stack options, Amphenol 10164227 series |
| — | [Compute Module hardware documentation](https://www.raspberrypi.com/documentation/computers/compute-module.html) | Orientation and document links |

## Radxa

| Source | Document / revision | Used for |
|---|---|---|
| `radxa-cm5-pinout` | [Radxa CM5 V2.21 pinout XLSX](https://dl.radxa.com/cm5/v2210/radxa_cm5_v2210_pinout.xlsx) | U13-A / U13-B / J1 pinout and functions |
| `radxa-cm5-design-note` | [Radxa CM5 Carrier Board design note v1.0 (2024-03-13)](https://dl.radxa.com/cm5/radxa_cm5_carrier_board_design_note.pdf) | 4.0 V recommendation, 5V_HDMI pin 106, SD detect pull-down, GPIO voltage warning |
| `radxa-cm5-schematic` | [Radxa CM5 V2.21 schematic (2024-03-25)](https://dl.radxa.com/cm5/v2210/radxa_cm5_v2210_schematic.pdf) | Cross-check of pin muxing and power nets |
| `radxa-cm5-product-brief` | [Radxa CM5 product brief (2024-09-04)](https://dl.radxa.com/cm5/radxa_cm5_product_brief.pdf) | CM5/CM5 Lite SoC, CPU, NPU, shared pinout |
| `radxa-cm5-faq` | [Radxa CM5 FAQ](https://docs.radxa.com/en/compute-module/cm5/faq) | **CM3 vs CM5 pins 94/96/98 5 V-into-GPIO damage warning**; SD detect location |
| `radxa-cm5-hardware-interface` | [Radxa CM5 hardware interface](https://docs.radxa.com/en/som/cm/cm5/hardware/hw-interface) | Damage warning; GPIO voltage limits |
| `radxa-cm3-pinout` | [Radxa CM3 V1.3 → V1.32 pinout XLSX](https://dl.radxa.com/cm3/docs/radxa_cm3_v1300_to_1320_pinout.xlsx) | J69 / J68 / J1 pinout and revision changes |
| `radxa-cm3-datasheet` | [Radxa CM3 datasheet Rev 1.2 (2024-07-12)](https://dl.radxa.com/cm3/docs/radxa_cm3_datasheet.pdf) | Power pins, 5 V 3 A, outputs, VREF, USB_5V_IN warning |
| — | [Radxa SoM carrier design files](https://github.com/radxa/radxa-som-projects) | Reference carrier repository (not copied) |

## ArmSoM

| Source | Document / revision | Used for |
|---|---|---|
| `armsom-cm5-docs` | [ArmSoM CM5 product introduction](https://docs.armsom.org/armsom-cm5) | 4.0 V recommended / 5.5 V max / 3 A peak; CPU/NPU; v1.2 pin 21 erratum |
| `armsom-cm5-pinlist` | [ArmSoM-CM5 pin table (Google Sheet)](https://docs.google.com/spreadsheets/d/1TFBTV2u73eYIFKA2MqlkeFjA-SvN_Uhu/edit) and docs pin-list image updated 2024-12-12 | 200-pin assignments; matrix uses the newer image |

## Libre Computer

| Source | Document / revision | Used for |
|---|---|---|
| `libre-hardware-gpio` | [Libre Computer hardware-gpio](https://github.com/libre-computer-project/hardware-gpio) | Official JSON pin data for AML-A311D-CM, AML-S905D3-CM; rpi-cm4/cm5 cross-check |
| `libre-pinout-alta` | [Alta Compute Module GPIO pinout](https://gpio.hardware.libre.computer/aml-a311d-cm/) | Human-readable pinout, preliminary status |
| `libre-pinout-solitude` | [Solitude Compute Module GPIO pinout](https://gpio.hardware.libre.computer/aml-s905d3-cm/) | Human-readable pinout, BOM NC notes |
| `libre-product-alta` | [Alta Compute Module product page](https://libre.computer/products/aml-a311d-cm/) | Form factor, supported/unsupported IO, RTC coin cell warning |
| `libre-product-solitude` | [Solitude Compute Module product page](https://libre.computer/products/aml-s905d3-cm/) | Form factor, supported/unsupported IO |
| `libre-cm4-compatible` | [Raspberry Pi CM4-compatible modules](https://libre.computer/products/cm4-compatible-compute-modules/) | Second HDMI / PCM / fan tachometer exceptions |
| `libre-cm4-io-compat` | [Libre CM on CM4 IO / CM5 IO notes](https://hub.libre.computer/t/libre-computer-solitude-compute-module-and-alta-compute-module-on-cm4-io/4868) | Pin 167 GPIOX_9, pin 76 SD detect, pin 73 override, boot straps |

## Pine64

| Source | Document / revision | Used for |
|---|---|---|
| `pine-soquartz-pinout` | [SOQuartz Module Connector Pin Assignments ver 1.0 (ODS)](https://files.pine64.org/doc/quartz64/SOQuartz%20Connector%20Pin%20Assignments%20ver%201.0.ods) | 200-pin assignments, alternate functions, CM4 reference |
| `pine-soquartz-docs` | [SOQuartz pins page](https://pine64.org/documentation/SOQuartz/Pins) | Pinout reference, BLADE baseboard features |
| `pine-soquartz-blade` | [SOQuartz single-page documentation](https://pine64.org/documentation/SOQuartz/_full) | 5 V 3 A input, OTG ID jumper, GPIO voltage jumper |
| `pine-soquartz-wiki` | [SOQuartz wiki](https://wiki.pine64.org/wiki/SOQuartz) | Overview |

## Secondary / methodology

- [`libretech-wiring-tool`](https://github.com/libre-computer-project/hardware-gpio) (MIT) pin data was the structured fallback for RPi CM4/CM5 rows; every Pi row was cross-checked against the official datasheet tables (CM5 Table 4 / CM4 Table 6) where names or kinds were normalized.
- Open-source carrier repositories (Raspberry Pi CM4/CM5 IO board KiCad design, Radxa SoM projects) were read only to understand conventions. **No vendor CAD, schematic or layout file is copied into this repository.** The carrier contract is derived from the compatibility matrix.

## Citation format

When referencing a fact in an issue or pull request, cite the source id from `data/sources.yaml`, for example `rpi-cm5-datasheet` or `radxa-cm5-faq`, plus the pin number. If you add a source, add it to `data/sources.yaml` with URL, revision, what it supports and a license note before citing it.
