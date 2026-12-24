<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Carrier Architecture — Rev A

This document explains the Rev A carrier definition in [`data/carrier-contract.yaml`](../data/carrier-contract.yaml). The YAML contract is the machine-readable source of truth.

## 1. Design approach

1. **Baseline pins must have a common electrical role.** A pin enters the baseline only if all nine modules use it the same way or a documented profile selector isolates the difference.
2. **Resolve voltage and pin-role differences in hardware.** Physical jumpers and selectors select the rail and route conflicting pins; firmware is not the safety mechanism.
3. **Core functions avoid raw SoC GPIO.** GPIO-heavy functions (40-pin header, HAT EEPROM, fan control, raw UART, ADC buttons) are excluded or optional DNP.
4. **HDMI 0 and USB 2.0 are the display and USB baseline.** USB 3.0 is an optional, module-specific assembly. No MIPI DSI, eDP or second HDMI.
5. **Carrier I/O powers up only after the module is alive.** Carrier-side loads are switched and gated by the module's 3.3 V output; that output is otherwise used only as a reference/sense.
6. **Every pin cites a source.** Undocumented behavior is recorded as undocumented and tracked in the verification plan.

## 2. Connector naming

| Logical name | Pins | Pi CM4 / CM5 | Radxa CM5 / Lite | Radxa CM3 | Others |
|---|---|---|---|---|---|
| Connector A | 1–100 | Top connector, pins 1–100 | U13-A | J69 | First 100-pin connector |
| Connector B | 101–200 | Bottom connector, pins 101–200 | U13-B | J68 | Second 100-pin connector |
| Extra third | J1 1-100 on module → carrier J3 | — | J1 (optional J3, DNP) | J1 (optional J3, DNP) | — |

The main matrix always uses pin numbers **1–200** so the same `pin` key is comparable across modules. Radxa's third connector reuses pin numbers 1–100; it is tracked separately in [`data/third-connector/`](../data/third-connector/) and [`matrix/third-connector-compatibility.md`](../matrix/third-connector-compatibility.md), and maps to an **optional carrier socket J3**. J3 is DNP by default and is populated only for a Radxa CM3/CM5/Lite that has J1. See conflict C-001.

## 3. Module socket

- Two 100-pin board-to-board sockets on the carrier top, at the standard CM4/CM5 positions.
- **4.0 mm stack** (candidate Amphenol `10164227-1004A1RLF`, 2.5 mm under-module clearance) rather than the 1.5 mm option. This leaves room for low-profile decoupling and improves air flow under the module. Land pattern is not yet frozen; verify against the final vendor drawing.
- Module-side orientation keyed by the module PCB and connector asymmetry; silkscreen must show pin 1 and a "module top" outline.
- Optional third socket J3: 100-pin footprint under the Radxa J1, **DNP by default**, 4.0 mm stack like the main sockets. Fit it only when the installed Radxa module has J1. Used pins are the 25 common GND pins and the common USB host pins 45/47/51/53/57/59 (one optional USB 3.0 Type-A port). J3 pins 94/96/98 are never connected and must never see 5 V. All other J3 pins are NC. On non-Radxa modules J3 stays DNP and the site remains a keepout with no tall parts or exposed copper. Exact outline comes from Radxa 2D/3D files during mechanical design.

## 4. Rev A functional baseline

| Function | Carrier implementation | Pins | Notes |
|---|---|---|---|
| Gigabit Ethernet | RJ45 MagJack with integrated magnetics, Bob Smith termination, ESD | 3, 4, 5, 6, 9, 10, 11, 12 | PHY is on-module for all nine modules |
| HDMI 0 | HDMI Type-A, low-capacitance ESD, DDC level shifter, HPD conditioning, CEC pull-up | 151, 153, 170, 172, 176, 178, 182, 184, 188, 190, 199, 200 | Universal TMDS lane mapping |
| USB 2.0 OTG | USB-A host baseline, 1.5 A current-limited VBUS, 0R ID to GND | 101, 103, 105 | DNP USB-C device option is mutually exclusive |
| microSD | 4-bit SDMMC0, ESD, pull-ups, load-switch power, socket detect | 57, 61, 62, 63, 67, 69, 75, 76 | Pin 76 has a 3-way profile selector |
| M.2 NVMe | M-key PCIe x1 socket, 2242/2280, 3.3 V 3 A load switch, AC-coupled refclk | 102, 109, 110, 112, 116, 118, 122, 124 | Pin 104/106 intentionally not used |
| Module power | Dedicated 4 A / 6 A peak buck, 4.0 V or 5.0 V selectable | 77, 79, 81, 83, 85, 87 | 50 GND pins |
| Module reference outputs | Reference / sense only | 78, 84, 86, 88, 90 | No carrier load on CM_3V3 / CM_1V8 |
| Power key | Open-drain NFET / pushbutton to GND | 99 | No external pull-up |
| Optional J3 third socket | DNP 100-pin socket + USB 3.0 Type-A port | J1 45/47/51/53/57/59 + common GND | Radxa CM3/CM5/Lite only; 94/96/98 never 5 V |

Pins 84/86 (`CM_3V3`) and 88/90 (`CM_1V8`) are module outputs. Their current limits are 600 mA total on Pi, 200 mA on Radxa CM3 and unspecified in the reviewed pinouts for some others. The carrier therefore treats `CM_3V3` as a **sense/reference** signal: a high-impedance comparator/AND checks it before enabling M.2 3.3 V, microSD VDD, USB VBUS and DDC pull-ups. It is never used to power the carrier.

## 5. Optional and profile blocks

| Block | Status | What it does | Fit rule |
|---|---|---|---|
| `RADXA_5V_HDMI` | profile jumper | Feeds 5 V to pin 106 | **Only** Radxa CM5/Lite on the 4.0 V profile; open for everything else |
| `SD_DET_VBAT` | profile selector | Routes pin 76 to microSD detect, CR2032 VBAT, or open | VBAT: Pi CM5. SD_DET: Radxa CM3, ArmSoM, Libre. OPEN: Pi CM4, Radxa CM5/Lite, SOQuartz |
| `VREF_SEL` | profile selector | Feeds pin 78 from CM_3V3 (default) or CM_1V8 | 1.8 V only for deliberate 1.8 V I/O experiments; baseline peripherals assume 3.3 V |
| `VSEL` | 3-position switch | Selects VSYS_CM OFF / 5V0 / 4V0 | 4V0: Radxa CM5/Lite, ArmSoM. 5V0: all others |
| `BOOT_RECOVERY` | DNP button | Pulls pin 93 to GND | Pi CM4/CM5 only; open otherwise |
| `EEPROM_WP` | DNP jumper | Pulls pin 20 to GND | Pi CM4/CM5, Radxa CM3 only if write protection is wanted |
| `USB2_ROLE` | population option | USB-A host or USB-C device, not both | Host baseline; device option for service/flashing |
| `USB3_CM5` | DNP assembly | USB 3.0 Type-A on CM5 port 0 | Pi CM5 only; pins 128–142 conflict with CSI/audio elsewhere |
| `DEBUG_UART` | DNP links | 4-pin 3.3 V UART header | 51/55 (Pi, Radxa, Libre, SOQuartz) or 54/56 (ArmSoM) |
| `I2C_AUX` | DNP header | Auxiliary I2C with DNP pull-ups | Not isolated; bus numbering/devices differ per module |

## 6. Deliberately excluded

| Excluded feature | Why | What would be needed to revisit |
|---|---|---|
| Second HDMI | Only Pi has full HDMI1 on 143–166; Radxa uses those for DSI, SOQuartz for eDP, ArmSoM for USB3/PCIe1, Libre for SDIO/PCM/USB | A profile-specific DNP block with careful loading analysis, or a separate carrier variant |
| MIPI DSI / eDP | Pin maps differ heavily; user preference is HDMI for portability | Module-specific FPC connector and DNP loading review |
| Raw 40-pin GPIO / HAT EEPROM | GPIO functions, banks and reset states differ; pin 78 reference differs on ArmSoM; HAT ID EEPROM bus is camera I2C on other modules | Buffered I/O expander or profile-specific header with voltage translation |
| USB-C PD / 5 V 5 A | Only Pi CM5 exposes CC1/CC2; pins 94/96 are analog/ADC/NC elsewhere | Dedicated CM5-only input path, not a universal one |
| Analog / I2S audio | Pin functions vary; no common analog ground reference | Profile-specific codec/header, or USB audio |
| Fan tachometer / PWM | Pin 16/19 functions vary; only CM5 has a tachometer | Carrier-controlled fan with temperature sensor or profile-specific driver |
| SATA / other third-connector I/O | Not on the dual 200-pin interface; J3 only carries GND and one USB host port | Module-specific mezzanine or future J3 options |
| USB 3.0 baseline | No common pin group: Pi CM5 uses 128–142, ArmSoM uses 104/106/146–160, Radxa uses J3 pins 51/53/57/59 | Optional CM5-only DNP assembly and optional J3 USB 3.0 host for Radxa CM3/CM5/Lite |
| MIPI CSI baseline | Lanes 115–129 are a common 2-lane mapping, but camera power/control/I2C are not | Rev B candidate with standardized 3.3 V camera power and software model |

## 7. Matrix → schematic → layout flow

1. **Source data** (`data/pinout/*.csv`) is validated (200 rows, sources, kinds).
2. **Contract** (`data/carrier-contract.yaml`) assigns every pin to a block or leaves it DNC; `net_map` names each net.
3. **`tools/build_matrix.py`** emits the matrix artefacts, the optional third-connector comparison, the 200-pin interface netlist, the J3 netlist, the browser explorer, the concept schematic seed and the validation report.
4. **KiCad interface sheet** (`hardware/CM4-CM5-Universal-Carrier/`) is generated from the same contract; feature sheets are captured from `docs/schematic-plan.md`.
5. **ERC/DRC and peer review** gate layout. No layout starts until the verification-plan power checks (G0/G1) close for the modules claimed as supported.
6. **Bring-up** records pass/fail per module in the verification plan; the matrix status moves from `candidate` to `supported` only after bench evidence.

## 8. Non-goals for Rev A

- A production-ready carrier in one step.
- Drop-in compatibility across all nine modules; the matrix records the differences.
- Supporting every interface of every module. Rev A supports a conservative common subset and is honest about the rest.
- A universal firmware image. The userspace is common; bootloaders, kernels and device trees are per-module.
