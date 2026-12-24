<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Carrier Design Rules

Hard rules for any carrier claiming compatibility with the modules in this matrix. Each rule states the pin(s), the required treatment and the failure it prevents. Full analysis is in [`conflicts.md`](conflicts.md); machine-readable rules are in [`data/conflicts.yaml`](../data/conflicts.yaml) and [`data/carrier-contract.yaml`](../data/carrier-contract.yaml).

## Power and ground

| # | Rule | Pins | Prevents |
|---|---|---|---|
| P1 | Bond every pin that is GND on all supported modules. Pin 167 is **not** in that set. | 50 GND pins listed in `PWR_GND` | Loss of ground return / shorting Libre GPIOX_9 (C-002) |
| P2 | Never connect pin 167 to ground, power or a pull-up. Leave it open. | 167 | Shorting Libre GPIOX_9; pi/Radxa/ArmSoM/SOQuartz do not need this ground |
| P3 | Supply module power only on pins 77, 79, 81, 83, 85, 87, all tied to one rail `VSYS_CM`. | 77, 79, 81, 83, 85, 87 | Uneven connector current, module damage |
| P4 | Never exceed 5.25 V on `VSYS_CM` for Pi modules, 5.2 V for Radxa CM5/CM3, or 5.5 V for ArmSoM. Use 5.0 V for Pi, Radxa CM3, Libre, SOQuartz; use 4.0 V for Radxa CM5/Lite and ArmSoM. | 77, 79, 81, 83, 85, 87 | Overvoltage; PMIC damage on ArmSoM; Pi undervoltage if run at 4.0 V |
| P5 | Size the module rail for at least 4 A continuous and 6 A peak, with 22 µF + 100 nF per power pin and bulk polymer near the socket. | 77, 79, 81, 83, 85, 87 | Droop and connector heating at 3 A module peaks |
| P6 | Use pins 84/86 (`CM_3V3`) and 88/90 (`CM_1V8`) only as reference or high-impedance sense. Never power the carrier, M.2, SD or USB from them. | 84, 86, 88, 90 | Overloading module regulators (Pi 600 mA total, Radxa CM3 200 mA) |
| P7 | Never short `CM_3V3` or `CM_1V8` to carrier 3.3 V/1.8 V rails. | 84, 86, 88, 90 | Back-feeding / rail contention when module is off |
| P8 | Feed pin 78 only from `CM_3V3` (3.3 V default) or `CM_1V8` (optional) through a selector. Never from carrier 3V3 or ground. | 78 | Wrong I/O reference; Pi fails to boot; overcurrent |
| P9 | Leave pin 73 open unless a Pi-only 1.8 V SD option is deliberately fitted. Never tie it to carrier 3.3 V. | 73 | Shorting Radxa CM5 `VCCIO_FLASH` / SOQuartz `VCC3V3_SD` outputs (C-011) |
| P10 | Gate carrier load-switch enables (M.2 3.3 V, microSD VDD, USB VBUS, HDMI DDC) with module `CM_3V3` present. No pull-up or driver may hit module pins before `VSYS_CM` is valid. | 84/86 sense | Back-feeding an unpowered module |

## Profile jumpers and straps

| # | Rule | Pins | Prevents |
|---|---|---|---|
| J1 | `RADXA_5V_HDMI` must be open by default and fitted **only** for Radxa CM5/Lite on the 4.0 V rail profile. It feeds 5 V to pin 106 through a fuse/switch. | 106 | 5 V into Pi/Libre `PCIE_PWR_EN` or ArmSoM USB3 `SSTX2N` (C-005) |
| J2 | `SD_DET_VBAT` is a three-way selector: `VBAT` (Pi CM5 CR2032 only), `SD_DET` (Radxa CM3/ArmSoM/Libre), `OPEN` (Pi CM4, Radxa CM5/Lite, SOQuartz). Never fit both. | 76 | Grounding RTC battery; back-feeding detect input (C-003) |
| J3 | Pin 93 is a boot/recovery strap, not a general button. Fit a recovery button only for Pi; leave open on all other modules. | 93 | Loading SARADC boot key, boot strap or eMMC clock (C-009) |
| J4 | Pin 20 is optional EEPROM write-protect only for Pi and Radxa CM3; leave open on Radxa CM5 (HP_INT), Libre/SOQuartz (boot strap). | 20 | Boot-strap disturbance; held headphone interrupt (C-015) |
| J5 | Do not connect pins 92 or 100 on a universal carrier. They mix outputs, resets, camera GPIO, SPI MISO and power enables. | 92, 100 | Output contention, unintended reset/power state (C-006/7) |
| J6 | Use pin 99 only for an open-drain NFET or pushbutton to GND. No external pull-up, no push-pull driver. | 99 | Preventing power-up; driving against internal pull-up domain (C-008) |
| J7 | Optional J3 USB 3.0 Type-A VBUS comes from `5V_SYS` through a 1.5 A current-limited switch with a manual enable jumper and `CM_3V3_VALID` gate. | J3 45/47/51/53/57/59 USB port | Back-feeding VBUS; exceeding rail budget |

## USB, display, storage, PCIe

| # | Rule | Pins | Prevents |
|---|---|---|---|
| U1 | USB 2.0 OTG baseline is host mode: pin 101 to GND through 0 Ω, pins 103/105 to USB-A with 1.5 A VBUS switch. USB-C device mode is a mutually exclusive DNP option. | 101, 103, 105 | Two roles fighting on one port; back-feeding VBUS |
| U2 | Never use pins 94/96 for a universal circuit. They are analog DAC, USB-C CC1/CC2, ADC or NC depending on module. | 94, 96 | CC misdetection; damage to 1.8 V SARADC inputs (C-010) |
| U3 | USB 3.0 on the carrier is a DNP Pi CM5-only block on pins 111, 128, 130, 134, 136, 140, 142. All 0 Ω links are open by default. | 111, 128, 130, 134, 136, 140, 142 | Loading CSI/analog audio pins on other modules (C-012/14) |
| U4 | HDMI 0 uses pins 170/172/176/178/182/184/188/190 (TMDS), 151 (CEC), 153 (HPD), 199/200 (DDC). No second HDMI, DSI or eDP on the universal site. | 143–166, 175–197 | Conflicts with HDMI1, USB3, DSI, eDP, SDIO, PCM (C-013) |
| S1 | microSD data uses pins 57/61/62/63/67/69; power enable pin 75 drives a high-side switch with pull-down; slot power is gated by `CM_3V3` valid. | 57, 61, 62, 63, 67, 69, 75 | Card power before module ready; floating enable |
| S2 | Never connect SD_DAT4–7 (64, 68, 70, 72) to a universal socket circuit; they are SPI/boot straps on Libre and NC elsewhere. | 64, 68, 70, 72 | Loading boot straps |
| C1 | PCIe lanes and refclk use pins 110/112/116/118/122/124 with AC coupling per PCIe/M.2 practice. Controls use 102 (`CLKREQ#`) and 109 (`PERST#`). Never connect pin 104 or 106 to M.2. | 102, 109, 110, 112, 116, 118, 122, 124 | Missing AC coupling; pin 104/106 conflicts |
| C2 | Treat 102/109 as 3.3 V M.2 controls. Fit 33 Ω series and DNP level-shifter footprints; verify Radxa CM5 and Libre control voltage before claiming NVMe support. | 102, 109 | 1.8 V logic into 3.3 V M.2 inputs (C-019) |
| C3 | Do not attach a universal header to GPIO/I2C pins 24–58, 80, 82, 35, 36 or activity/status pins 21, 95, 97. Fit DNP debug UART (51/55 or 54/56) or DNP aux I2C (80/82) only if the selected module's bus is known to tolerate it. | GPIO/I2C/status pins | Pin-function and voltage-domain conflicts |
| C4 | Optional J3 third socket is **DNP by default**. Fit it only with a Radxa CM3/CM5/Lite module that has J1; on all other modules J3 stays unpopulated and the site is a keepout. J3 connects only common GND and USB host pins 45/47/51/53/57/59. J3 pins 94/96/98 must stay unconnected: never route 5 V there. | Radxa J1 45/47/51/53/57/59; never 94/96/98 | Module damage (C-001); back-feeding USB VBUS |
| C5 | Do not drive or load pins 16/18/19/21 as shared Ethernet sync, fan or LED signals. Ethernet LEDs, if fitted, are optional DNP on 15/17 only. | 15, 16, 17, 18, 19, 21 | Fan/PWM/UART/USB2/LED conflicts (C-016/17/18) |

## Review checklist

- [ ] Every GND pin from `PWR_GND` is bonded; pin 167 has no copper to GND or any net.
- [ ] `VSEL` defaults to OFF; 4.0 V profile cannot be selected accidentally.
- [ ] `RADXA_5V_HDMI` is open in the default BOM and clearly labelled.
- [ ] Pin 76 selector has no position that connects VBAT and SD_DET together.
- [ ] `CM_3V3`/`CM_1V8` are not tied to carrier rails; pin 78 source is selectable and defaults to `CM_3V3`.
- [ ] All carrier load switches are off without `CM_3V3` valid.
- [ ] Pins 92 and 100 are no-connect; pin 99 is open-drain only.
- [ ] Optional USB 3, Ethernet LEDs, debug UART and aux I2C are DNP by default with 0 Ω links at the socket.
- [ ] J3 is DNP in the default BOM; J3 pins 94/96/98 have no copper to any net, especially 5 V.
- [ ] J3 optional USB 3.0 port uses only pins 45/47/51/53/57/59 and a 1.5 A VBUS switch with manual enable.
- [ ] J3 footprint/keepout and candidate antenna keepout are in the PCB floorplan.
- [ ] Bench verification items in [`verification-plan.md`](verification-plan.md) are closed for each module before claiming support.
