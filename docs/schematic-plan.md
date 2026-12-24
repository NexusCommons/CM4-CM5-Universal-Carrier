<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Schematic Plan — Derived from the Matrix

This is the bridge between the pin matrix and a KiCad schematic. The generated interface sheet in `hardware/CM4-CM5-Universal-Carrier/` carries the two module sockets and the contract nets and ERC-checks at 0 errors. The feature circuits in this plan are **not yet drawn, ERC-checked or laid out**; they still need schematic capture and review.

## 1. What is generated today

| Artefact | Path | Status |
|---|---|---|
| Carrier pin → net list (200 rows) | [`hardware/netlist/interface-netlist.csv`](../hardware/netlist/interface-netlist.csv) | Generated, validated |
| KiCad interface sheet / symbols seed | [`hardware/CM4-CM5-Universal-Carrier/`](../hardware/CM4-CM5-Universal-Carrier/) | Generated seed: two sockets + contract nets; **0 ERC errors**, 60 expected `global_label_dangling` warnings until feature sheets connect the nets (`reports/interface-erc.rpt`) |
| Carrier contract | [`data/carrier-contract.yaml`](../data/carrier-contract.yaml) | Source of truth for the netlist |
| Pin-by-pin matrix | [`matrix/`](../matrix/summary.md) | Generated |

The generator guarantees that the carrier socket nets cannot silently drift from the matrix. Feature circuits are hand-captured from this plan and checked against the same net names.

## 2. Sheet plan

### Sheet 01 — Module sockets and interface

- Two 100-pin receptacle symbols `J1` (Connector A, 1–100) and `J2` (Connector B, 101–200), each built from the matrix symbol generator, with pin names from the matrix or neutral `CM_A_xx` names plus a table.
- All 200 pins connect to a named net or carry a no-connect flag per `interface-netlist.csv`.
- `PWR_GND` pins go to `GND`; pin 167 is explicitly no-connect.
- Power pins 77/79/81/83/85/87 → `VSYS_CM`, with 22 µF + 100 nF per pin at the socket.
- Pins 84/86 → `CM_3V3`; 88/90 → `CM_1V8`; pin 78 → `CM_VREF` from the `VREF_SEL` pads.
- Pin 99 → `CM_PWR_KEY_N` with open-drain NFET to GND and an ESD/gate clamp.
- Optional third socket J3 is **not** part of the 200-pin interface sheet; it is specified on Sheet 10. Its footprint/keepout is also a mechanical rule.
- Add test points for `VSYS_CM`, `CM_3V3`, `CM_1V8`, `GND`, `CM_PWR_KEY_N` and `SYS_PG`.

**ERC note:** a custom module-socket symbol should mark power pins as power-input/power-output appropriately, but the only power source on `VSYS_CM` is the carrier buck. `CM_3V3` and `CM_1V8` are power outputs from the module and power inputs to the sense/reference network; use PWR_FLAG where needed, or mark them passive with a note, rather than fighting ERC.

### Sheet 02 — Input protection and power tree

| Block | Key parts / values | Notes |
|---|---|---|
| 12 V input | 2.1 × 5.5 mm barrel (5 A), P-MOS reverse protection, eFuse or fuse, SMBJ/TVS, 100 µF/35 V bulk | Input range 9–24 V; 12 V / 4 A adapter minimum |
| `VSYS_CM` buck | Synchronous buck ≥4 A continuous / 6 A peak, inductor ≥8 A saturation, input/output ceramics + 2 × 470 µF polymer | Feedback network selects 4.0 V or 5.0 V; break-before-make 3-position switch OFF/5V0/4V0 switches the set point or enable/select pins. Verify no 5 V overshoot on the 4.0 V profile. |
| `5V_SYS` buck | 5 V / 3 A | USB VBUS, HDMI +5 V, aux |
| `3V3_SYS` buck | 3.3 V / 4 A | M.2, microSD, carrier logic |
| Module sense | High-impedance divider/comparator on `CM_3V3`; output `CM_3V3_VALID` | Do not load `CM_3V3` with a relay/LED |
| Load switches | M.2 3.3 V 3 A switch; microSD VDD 0.5 A switch; USB2 VBUS 1.5 A switch; optional USB3 VBUS 1.5 A switch; HDMI +5 V 500 mA switch/fuse | Enable = `CM_3V3_VALID` AND rail PG (AND USB3 gate from pin 111 in the DNP block); pull-downs on all enables |
| Power key | NFET or pushbutton from `CM_PWR_KEY_N` to GND; gate clamp; ESD | No external pull-up; pin 99 has internal pull-ups |

**Layout-critical:** the `VSYS_CM` buck output must reach all six power pins with low impedance; use a copper pour/plane on at least two layers, not narrow traces.

### Sheet 03 — Gigabit Ethernet

- RJ45 MagJack with integrated magnetics (or discrete transformer + RJ45). 4 × 100 Ω differential pairs from pins 3–12.
- Bob Smith termination (4 × 75 Ω + 1000 pF/2 kV) at the MagJack; chassis ground option via 1 MΩ/4.7 nF or direct depending on EMC plan; keep a chassis-ground tie option.
- ESD on the cable side (MagJack-side array). Keep MDI pairs away from the module keepout and switching regulator.
- Pins 15/17 → DNP LED circuits with series resistors and polarity-select options; do not load PHY strap pins at reset unless the module PHY allows it.
- Pin 19 is not used (fan PWM on CM5, PHY LED0 on Radxa). No LED there.

### Sheet 04 — HDMI 0

- HDMI Type-A receptacle (19-pin) with low-capacitance ESD array on all four TMDS pairs, CEC, HPD, DDC, and 5 V.
- TMDS pairs from pins 170/172, 176/178, 182/184, 188/190. 100 Ω differential; keep away from module keepout and power inductors.
- DDC: 5 V connector side with 1.8 kΩ–2.2 kΩ pull-ups; bidirectional NFET level shifter to 3.3 V module side (`HDMI0_SDA`/`SCL`); module-side pull-ups to the gated `HDMI_DDC_3V3` rail. Some modules (Pi) are 5 V tolerant and direct-connect on their own reference design; the carrier still fits the shifter by default for portability. Add 0 Ω bypass footprints for direct connection if a module is proven 5 V tolerant and DDC loading is acceptable.
- HPD: 5 V from sink through a resistor divider/clamp to 3.3 V logic; Pi/Radxa accept 5 V tolerant, others are not documented as such, so divide to 3.3 V.
- CEC: 3.3 V pull-up (27 kΩ–47 kΩ) and ESD; CEC line is 3.3 V per HDMI CEC spec.
- HDMI +5 V: from `5V_SYS` through a 500 mA fuse/switch gated by `CM_3V3_VALID`.
- HDMI1 pins 143–166 are left unconnected; no second connector.

### Sheet 05 — USB 2.0 OTG host (and DNP device option)

- Default population: USB-A host receptacle. `USB2_DP`/`DM` (105/103) 90 Ω differential pair with ESD and optional 0 Ω/22 Ω series resistors. `USB2_ID` (101) through 0 Ω to GND selects host mode.
- VBUS: `5V_SYS` → 1.5 A current-limited switch → USB-A VBUS, enabled only when `CM_3V3_VALID`; 120 µF bulk at the port. Do not connect VBUS to the carrier 5 V rail directly.
- DNP alternative: USB-C UFP receptacle for device/flashing mode, with 5.1 kΩ Rd on CC1/CC2, ID open, VBUS not connected to carrier 5 V. Only one of the USB-A/USB-C footprints and their 0 Ω links may be populated. Clearly label the two population options in the BOM.
- No USB-C PD. No OTG role switch; role is a population choice.

### Sheet 06 — microSD

- microSD socket, 4-bit: `SD_CLK` 57, `SD_CMD` 62, `SD_DAT0` 63, `SD_DAT1` 67, `SD_DAT2` 69, `SD_DAT3` 61. ESD array, 22–33 Ω series options on CLK/CMD, 10–47 kΩ pull-ups on CMD and DAT0–3 to switched `SD_VDD`.
- `SD_PWR_EN` (75) drives a 3.3 V / 0.5 A load switch from `3V3_SYS` to `SD_VDD`; 100 kΩ pull-down on EN; 100 µF + 10 µF at the socket. Enable gated by `CM_3V3_VALID` so the card is not powered before the module is alive.
- Pin 76 selector `SD_DET_VBAT`:
  - `SD_DET`: socket card-detect switch to GND, 100 kΩ pull-up to gated `CM_3V3`. Fit for Radxa CM3, ArmSoM CM5, Libre Alta/Solitude.
  - `VBAT`: CR2032 coin cell holder (2.5–3.5 V) to pin 76, with a series 1 kΩ/schottky option; fit only for Pi CM5. Mark polarity.
  - `OPEN`: no connection; Pi CM4, Radxa CM5/Lite, SOQuartz.
- Pins 64/68/70/72 (SD_DAT4–7 on Pi) are boot/SPI strap pins on Libre and NC elsewhere; left unconnected.
- Pin 73 left open by default; optional 0 Ω to `CM_3V3` only for Pi 1.8 V SD experiments.

### Sheet 07 — M.2 M-key PCIe x1 NVMe

- M.2 M-key socket, 2242 and 2280 mounting holes. Single-lane PCIe.
- Reference clock: `PCIE_REFCLK_P/N` (110/112) → 0.1 µF AC coupling near the module → M.2 REFCLK. 85 Ω differential.
- Receive: `PCIE_RX_P/N` (116/118) from M.2 to module; keep 100 Ω differential.
- Transmit: `PCIE_TX_P/N` (122/124) → 0.1 µF AC coupling near the module → M.2 TX. 100 Ω differential.
- Controls: pin 102 `PCIE_CLKREQ_N` → M.2 CLKREQ#; pin 109 `PCIE_PERST_N` → M.2 PERST#. 33 Ω series and DNP level-shifter footprints; pull-ups per M.2/PCIe requirements to 3.3 V (PERST# has a 100 kΩ pull-up option). Do **not** connect pin 104 or 106 to the socket.
- Power: `3V3_SYS` → 3 A current-limited load switch → M.2 3V3 pins; enable = `CM_3V3_VALID` (not pin 106); 100 µF + 10 µF plus 100 nF array near the socket. M.2 3.3 V is independent of pin 106 so Pi CM5 and Libre still power the SSD when their `PCIE_PWR_EN` is not wired.
- Add test points on `PCIE_PERST_N`, `PCIE_CLKREQ_N`, M.2 3V3 and `GND`.
- Verify PCIe control voltage on Radxa CM5 and Libre before populating level shifters or bypasses. Until then NVMe is a “verify first” feature for those modules.

### Sheet 08 — Profile switches, jumpers and debug

| Ref | Type | Default | Fit rule |
|---|---|---|---|
| `SW1` / `VSEL` | 3-position break-before-make switch | OFF | OFF / 5V0 / 4V0 |
| `JP1` | 2-pin jumper | Open | `RADXA_5V_HDMI`: **Radxa CM5/Lite 4.0 V only** |
| `JP2` | 3-pin selector | `SD_DET` docs default | `SD_DET / VBAT / OPEN` per module |
| `JP3` | 3-pin selector | 3V3 | `VREF_SEL`: CM_3V3 / CM_1V8 |
| `SW2` / `BOOT` | Momentary button, DNP | Open | Pi CM4/CM5 only; pin 93 |
| `JP4` | 2-pin jumper, DNP | Open | `EEPROM_WP`: Pi/Radxa CM3 only; pin 20 |
| `JP5` | DNP 0 Ω links | Open | Debug UART: 51/55 or 54/56 to 4-pin 3.3 V header |
| `JP6` | DNP links | Open | Aux I2C 80/82 header with DNP pull-ups |

Silkscreen must include a compact module table and a warning triangle on `JP1` and `JP2`. Put the table on the bottom silkscreen if it does not fit on top; documentation in the repo and a printed card are not a substitute for on-board labels.

### Sheet 09 — Optional CM5 USB 3.0 host (DNP)

- Populate **only** with Raspberry Pi CM5. Pins: 128/130 (CM5 RX), 134/136 (USB2 D+/D−), 140/142 (CM5 TX), 111 (`VBUS_EN`).
- USB 3.0 Type-A receptacle; ESD array; 90 Ω differential SuperSpeed pairs; 100 nF AC coupling on TX pairs (carrier placement per USB3 spec / CM5 reference; verify whether module already includes coupling); USB2 pair 134/136 as 90 Ω differential.
- VBUS: `5V_SYS` → 1.5 A switch → USB3-A VBUS; enable = `USB3_CM5_VBUS_EN` from pin 111 AND `CM_3V3_VALID`. 120 µF bulk.
- All 0 Ω links to module pins DNP by default. On other modules those pins are CSI/audio, so unpopulated pads must not leave long stubs; place the 0 Ω links right at the socket pins.

### Sheet 10 — Optional J3 third socket + USB 3.0 host (DNP, Radxa only)

- 100-pin receptacle symbol `J3` (DNP by default), mapped from `hardware/netlist/third-connector-netlist.csv` and the `third_connector` section of `data/carrier-contract.yaml`. Fit only with a Radxa CM3 / CM5 / CM5 Lite that has the mating J1.
- 25 common GND pins → `GND`. Optional USB 3.0 Type-A port on J1 pins 45/47 (USB 2.0 D+/D−), 51/53 (SuperSpeed TX P/N), 57/59 (SuperSpeed RX P/N). ESD array, 90 Ω differential pairs, 0.1 µF AC coupling on TX pairs, 120 µF VBUS bulk.
- J3 pins 94/96/98: explicit no-connect with a “NEVER 5 V” note. They are `USB_5V_IN` on Radxa CM3 and GPIO on Radxa CM5. No carrier net, pull-up or test point may touch them.
- All other J3 pins are NC, including battery pins 78/80/82/84/86/88, pin 92 (`VCC_3V3_S3`) and second USB2 host pins 63/65. J1 pin 74 (SD detect) is not routed, so microSD boot remains unsupported on Radxa CM5.
- VBUS: `5V_SYS` → 1.5 A current-limited switch → USB3-A VBUS; enable = manual `J3_USB_VBUS` jumper AND `CM_3V3_VALID`. Add a note that the port exists only when J3 and the USB3-A connector are fitted.
- Keep all J3 0 Ω links and the USB3-A connector DNP by default. On non-Radxa modules J3 must stay unpopulated; the footprint is a mechanical keepout instead.

## 3. BOM and part selection direction (not a final BOM)

- Use jellybean, multi-source parts for the power tree and passives; exact inductor/capacitor/switch part numbers to be chosen after current and thermal verification.
- Connector: candidate Amphenol `10164227-1004A1RLF` (4.0 mm stack) from CM5 forward guidance; verify land pattern and mating height with the vendor drawing. Module-side connectors on Radxa/ArmSoM/SOQuartz are to be verified against the same footprint.
- ESD arrays: low-capacitance parts for HDMI/USB3; standard USB2/SD/Ethernet parts elsewhere. Every external connector gets ESD.
- Do not place tall components under the module; maximum 2.0 mm under the 2.5 mm clearance (keep 0.5 mm margin). The optional J3 socket is the only tall part at its site, fitted only with a Radxa module that has J1; otherwise the site stays a keepout.

## 4. ERC / review checklist

- [ ] All 200 socket pins connected to their `interface-netlist.csv` net or explicitly no-connect.
- [ ] Pin 167 has a no-connect flag, not `GND`.
- [ ] `VSYS_CM`, `5V_SYS`, `3V3_SYS`, `GND` have proper PWR_FLAGs and no source conflicts.
- [ ] `CM_3V3` / `CM_1V8` are not shorted to carrier rails; pin 78 goes only to `VREF_SEL`.
- [ ] `RADXA_5V_HDMI` is open by default and feeds only pin 106.
- [ ] Pin 76 selector has no path that connects VBAT and SD_DET simultaneously.
- [ ] USB2 host and device footprints are mutually exclusive; VBUS switch cannot be enabled before `CM_3V3_VALID`.
- [ ] DNP USB3 block’s 0 Ω links open; no long stubs.
- [ ] J3 is DNP by default; its 25 GND and six USB host pins are the only connected J3 pins; J3 94/96/98 are no-connect with no 5 V.
- [ ] J3 USB3-A VBUS switch is gated by `CM_3V3_VALID` and a manual enable; connector and 0 Ω links DNP by default.
- [ ] M.2 power switch enable does not depend on pin 106; pin 104/106 not connected to M.2.
- [ ] Every external connector has ESD and, where needed, a fuse/current-limited switch.
- [ ] ERC 0 errors; warnings reviewed and accepted in writing.
- [ ] Cross-reference: every baseline feature in contract has a sheet; every block in contract (including optional J3) has a net on the interface or J3 netlist.

## 5. Not yet done

No feature sheets, footprints, BOM, stackup or layout exist yet. The interface sheet seed is the only KiCad artefact. The next engineering step after bench verification gates G0/G1 is schematic capture of sheets 02–10, including the optional J3 third-socket sheet.
