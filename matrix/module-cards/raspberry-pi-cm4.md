# Raspberry Pi Compute Module 4

**Vendor:** Raspberry Pi Ltd · **SoC:** BCM2711 · **CPU:** 4x Arm Cortex-A72 · **GPU:** VideoCore VI · **NPU:** —

**Connectors:** 2 · **Pinout revision:** CM4 datasheet RP-008168-DS-4 (2026-06-30), Table 6 · **Status:** candidate

**Carrier designators:** A: pins 1-100; B: pins 101-200

## Carrier profile

| Setting | Value |
|---|---|
| Rail profile | `5v0` — 5.0 V recommended, range 4.75–5.25 V |
| Module power pins | 77, 79, 81, 83, 85, 87 (`+5V`) |
| Carrier rail budget | 3.0 A |
| `VSEL` | `5V0` |
| `RADXA_5V_HDMI` (pin 106) | `open` |
| `SD_DET_VBAT` (pin 76) | `OPEN` |
| `VREF_SEL` (pin 78) | `3V3` — GPIO_VREF must be tied to CM4_3.3V (pins 84/86) or CM4_1.8V (pins 88/90); must not float or be grounded. |
| `USB2_ROLE` | `host` |
| `USB3_CM5` block | `dnp` |

Profile notes:

- microSD is available only on CM4 Lite; non-Lite modules boot from eMMC.
- Pin 76 is reserved on CM4: keep SD_DET_VBAT = OPEN.
- USB 3.0 is optional and CM5-only; CM4 has no USB 3.

## Carrier features

| Feature | Status |
|---|---|
| `eth0` | yes |
| `hdmi0` | yes |
| `usb2_host` | yes |
| `usb2_device` | optional |
| `usb3_host` | no |
| `sd` | lite_only |
| `nvme` | yes |
| `eth_leds` | optional |
| `debug_uart` | optional |
| `aux_i2c` | optional |
| `boot_recovery` | optional |
| `eeprom_wp` | optional |
| `hdmi1` | no |
| `dsi` | no |
| `csi` | no |
| `edp` | no |
| `gpio_header` | no |
| `fan` | no |
| `usb_pd` | no |
| `analog_audio` | no |
| `j3_usb3_host` | no |

Status values: `yes` (wired, bench verification tracked separately), `optional` (DNP/assembly option), `verify` (bench-verify before claiming), `lite_only`, `no`.

## Special pins and carrier rules

| Pin | Signal | Carrier net | Carrier rule / treatment | Conflicts |
|---|---|---|---|---|
| 16 | `Ethernet_SYNC_IN` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 18 | `Ethernet_SYNC_OUT` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 19 | `Ethernet_nLED1` | `NC` | Pin 19 is not used; no fan header. Ethernet LEDs only optionally on pins 15/17. | C-017 |
| 20 | `EEPROM_nWP` | `CM_EEPROM_WP` | 2-pin jumper to GND, open by default; 10 k pull-up DNP. | C-015 |
| 21 | `Pi_nLED_Activity` | `NC` | Leave pin 21 unconnected in Rev A. | C-018 |
| 73 | `SD_VDD_OVERRIDE` | `NC_OR_SD_VDD_OVERRIDE` | Leave pin 73 open; optional 0R to CM_3V3 for Pi 1.8 V SD experiments only (not baseline). | C-011 |
| 76 | `Reserved` | `SD_DET_VBAT` | 3-pin selector: SD_DET (socket switch to GND, 100 k pull-up to gated CM_3V3), VBAT (CR2032 coin cell 2.5-3.5 V), or OPEN. | — |
| 78 | `GPIO_VREF` | `CM_VREF` | Connect to CM_3V3 through VREF_SEL 0R (default 3.3 V); optional CM_1V8. Do not connect to carrier 3V3_SYS or ground. | C-004 |
| 92 | `RUN_PG` | `NC` | Leave pin 92 unconnected. No carrier reset button or supervisor on pin 92 in Rev A. | C-006 |
| 93 | `nRPIBOOT` | `CM_BOOT_N` | DNP momentary pushbutton to GND through 0R; 10 k pull-up DNP. Default open. | C-009 |
| 94 | `AnalogIP1` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 96 | `AnalogIP0` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 99 | `GLOBAL_EN` | `CM_PWR_KEY_N` | Open-drain N-channel MOSFET or momentary pushbutton to GND only; no external pull-up, no push-pull driver. ESD and 3.3 V gate clamp. Label PWR KEY. | C-008 |
| 100 | `nEXTRST` | `NC` | Leave pin 100 unconnected. No shared reset circuit. | C-007 |
| 102 | `PCIe_CLK_nREQ` | `PCIE_CLKREQ_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 106 | `Reserved` | `RADXA_5V_HDMI` | 2-pin jumper from 5V_SYS through 0.5 A fuse/load switch to pin 106. DNP/open by default. | — |
| 109 | `PCIe_nRST` | `PCIE_PERST_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 111 | `VDAC_COMP` | `USB3_CM5_VBUS_EN` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-014 |
| 128 | `CAM0_D0_N` | `USB3_CM5_RX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 130 | `CAM0_D0_P` | `USB3_CM5_RX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 134 | `CAM0_D1_N` | `USB3_CM5_DP` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 136 | `CAM0_D1_P` | `USB3_CM5_DM` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 140 | `CAM0_C_N` | `USB3_CM5_TX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 142 | `CAM0_C_P` | `USB3_CM5_TX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 143 | `HDMI1_HOTPLUG` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 145 | `HDMI1_SDA` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 146 | `HDMI1_TX2_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 147 | `HDMI1_SCL` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 148 | `HDMI1_TX2_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 149 | `HDMI1_CEC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 152 | `HDMI1_TX1_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 154 | `HDMI1_TX1_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 157 | `DSI0_D0_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 158 | `HDMI1_TX0_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 159 | `DSI0_D0_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 160 | `HDMI1_TX0_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 163 | `DSI0_D1_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 164 | `HDMI1_CLK_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 165 | `DSI0_D1_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 166 | `HDMI1_CLK_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 169 | `DSI0_C_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 171 | `DSI0_C_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |

## Boot, strap and control pins

| Pin | Signal | Boot / strap behavior | Reset / strap state |
|---|---|---|---|
| 20 | `EEPROM_nWP` | EEPROM write-protect strap: pull low before power-up to write-protect boot EEPROM | internally pulled up to 3.3 V via 100 k |
| 21 | `Pi_nLED_Activity` | activity LED output after boot | output; no boot strap |
| 73 | `SD_VDD_OVERRIDE` | SDIO voltage override: high (3.3 V) forces 1.8 V SD signalling; leave open for 3.3 V SD | not a boot source strap |
| 76 | `Reserved` | reserved: do not connect | reserved |
| 78 | `GPIO_VREF` | GPIO_VREF must be tied to CM4_3.3V (pins 84/86) or CM4_1.8V (pins 88/90); must not float or be grounded | supply reference |
| 89 | `WL_nDisable` | WL_nDisable sampled at reset; float = wireless enabled; low = disable | internally pulled up 1.8 k to 3.3 V |
| 91 | `BT_nDisable` | BT_nDisable sampled at reset; float = Bluetooth enabled; low = disable | internally pulled up 1.8 k to 3.3 V |
| 92 | `RUN_PG` | RUN_PG output rises after 3.3 V / 1.8 V rails; not a reset input | output; high after power-good |
| 93 | `nRPIBOOT` | nRPIBOOT: hold low within 2 ms of 5 V rise for USB boot; float for normal boot | internally pulled up 10 k to 3.3 V |
| 99 | `GLOBAL_EN` | GLOBAL_EN: must rise after +5 V for power-up; drive low for lowest-power shutdown | input; internal RC delay |
| 100 | `nEXTRST` | nEXTRST output: low during reset, high (3.3 V) once CPU boot begins | output; low during reset |

Blank or omitted pins are documented in the full matrix. Reset pulls for ordinary GPIOs are in [`matrix/pin-compatibility-long.csv`](../../matrix/pin-compatibility-long.csv).

## Module caveats

- Pins 89/91 WL_nDisable/BT_nDisable must stay high at boot for wireless.
- Pin 100 nEXTRST is an output, unlike CM5 pin 100.
- Pins 94/96 are analog video DAC inputs on the PMIC, not USB-C CC.
- Pins 104 and 106 are reserved: do not connect.

## Sources

- `rpi-cm4-datasheet` — [Raspberry Pi Compute Module 4 datasheet](https://pip-assets.raspberrypi.com/categories/634-raspberry-pi-compute-module-4/documents/RP-008168-DS-4-cm4-datasheet.pdf) (RP-008168-DS-4)

See [`docs/REFERENCES.md`](../../docs/REFERENCES.md) for what each source covers.
