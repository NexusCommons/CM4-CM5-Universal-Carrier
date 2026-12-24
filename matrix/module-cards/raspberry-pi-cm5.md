# Raspberry Pi Compute Module 5

**Vendor:** Raspberry Pi Ltd · **SoC:** BCM2712 · **CPU:** 4x Arm Cortex-A76 @ 2.4 GHz · **GPU:** VideoCore VII · **NPU:** —

**Connectors:** 2 · **Pinout revision:** CM5 datasheet RP-008180-DS-8 (2026-11-20), Table 4 · **Status:** candidate

**Carrier designators:** A: pins 1-100; B: pins 101-200

## Carrier profile

| Setting | Value |
|---|---|
| Rail profile | `5v0` — 5.0 V recommended, range 4.75–5.25 V |
| Module power pins | 77, 79, 81, 83, 85, 87 (`5V`) |
| Carrier rail budget | 3.0 A |
| `VSEL` | `5V0` |
| `RADXA_5V_HDMI` (pin 106) | `open` |
| `SD_DET_VBAT` (pin 76) | `VBAT` |
| `VREF_SEL` (pin 78) | `3V3` — GPIO_VREF must be tied to CM5_3.3V (pins 84/86) or CM5_1.8V (pins 88/90); must not float or be grounded. |
| `USB2_ROLE` | `host` |
| `USB3_CM5` block | `dnp` |

Profile notes:

- SD_DET_VBAT = VBAT connects the CR2032 holder to pin 76; never fit SD_DET here.
- microSD is available only on CM5 Lite; non-Lite modules boot from eMMC.
- USB 3.0 host is the DNP CM5-only assembly on pins 111/128/130/134/136/140/142 (port 0); fit usb3_cm5 = fitted only with the DNP parts populated.
- Pins 94/96 (USB-C CC/PD) are not connected; the carrier does not negotiate 5 V/5 A.

## Carrier features

| Feature | Status |
|---|---|
| `eth0` | yes |
| `hdmi0` | yes |
| `usb2_host` | yes |
| `usb2_device` | optional |
| `usb3_host` | optional |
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
| 16 | `Fan_Tacho` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 18 | `Ethernet_SYNC_OUT` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 19 | `Fan_PWM` | `NC` | Pin 19 is not used; no fan header. Ethernet LEDs only optionally on pins 15/17. | C-017 |
| 20 | `EEPROM_nWP` | `CM_EEPROM_WP` | 2-pin jumper to GND, open by default; 10 k pull-up DNP. | C-015 |
| 21 | `LED_nACT` | `NC` | Leave pin 21 unconnected in Rev A. | C-018 |
| 73 | `SD_VDD_OVERRIDE` | `NC_OR_SD_VDD_OVERRIDE` | Leave pin 73 open; optional 0R to CM_3V3 for Pi 1.8 V SD experiments only (not baseline). | C-011 |
| 76 | `VBAT` | `SD_DET_VBAT` | 3-pin selector: SD_DET (socket switch to GND, 100 k pull-up to gated CM_3V3), VBAT (CR2032 coin cell 2.5-3.5 V), or OPEN. | C-003 |
| 78 | `GPIO_VREF` | `CM_VREF` | Connect to CM_3V3 through VREF_SEL 0R (default 3.3 V); optional CM_1V8. Do not connect to carrier 3V3_SYS or ground. | C-004 |
| 92 | `PWR_Button` | `NC` | Leave pin 92 unconnected. No carrier reset button or supervisor on pin 92 in Rev A. | C-006 |
| 93 | `nRPIBOOT` | `CM_BOOT_N` | DNP momentary pushbutton to GND through 0R; 10 k pull-up DNP. Default open. | C-009 |
| 94 | `CC1` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 96 | `CC2` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 99 | `PMIC_Enable` | `CM_PWR_KEY_N` | Open-drain N-channel MOSFET or momentary pushbutton to GND only; no external pull-up, no push-pull driver. ESD and 3.3 V gate clamp. Label PWR KEY. | C-008 |
| 100 | `CAM_GPIO1` | `NC` | Leave pin 100 unconnected. No shared reset circuit. | C-007 |
| 102 | `PCIe_CLK_nREQ` | `PCIE_CLKREQ_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 106 | `PCIE_PWR_EN` | `RADXA_5V_HDMI` | 2-pin jumper from 5V_SYS through 0.5 A fuse/load switch to pin 106. DNP/open by default. | C-005 |
| 109 | `PCIe_nRST` | `PCIE_PERST_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 111 | `VBUS_EN` | `USB3_CM5_VBUS_EN` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-014 |
| 128 | `USB3-0-RX_N` | `USB3_CM5_RX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 130 | `USB3-0-RX_P` | `USB3_CM5_RX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 134 | `USB3-0-DP` | `USB3_CM5_DP` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 136 | `USB3-0-DM` | `USB3_CM5_DM` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 140 | `USB3-0-TX_N` | `USB3_CM5_TX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 142 | `USB3-0-TX_P` | `USB3_CM5_TX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 143 | `HDMI1_HOTPLUG` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 145 | `HDMI1_SDA` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 146 | `HDMI1_TX2_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 147 | `HDMI1_SCL` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 148 | `HDMI1_TX2_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 149 | `HDMI1_CEC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 152 | `HDMI1_TX1_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 154 | `HDMI1_TX1_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 157 | `USB3-1-RX_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 158 | `HDMI1_TX0_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 159 | `USB3-1-RX_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 160 | `HDMI1_TX0_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 163 | `USB3-1-DP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 164 | `HDMI1_CLK_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 165 | `USB3-1-DM` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 166 | `HDMI1_CLK_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 169 | `USB3-1-TX_N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 171 | `USB3-1-TX_P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |

## Boot, strap and control pins

| Pin | Signal | Boot / strap behavior | Reset / strap state |
|---|---|---|---|
| 20 | `EEPROM_nWP` | EEPROM write-protect strap: pull low before power-up to write-protect boot EEPROM | internally pulled up to 3.3 V via 100 k |
| 21 | `LED_nACT` | LED_nACT output after boot (activity / error flash codes) | output; no boot strap |
| 73 | `SD_VDD_OVERRIDE` | SD_VDD_OVERRIDE: connect to CM5_3.3V only to force 1.8 V SD/eMMC signalling; otherwise leave open | not a boot source strap |
| 76 | `VBAT` | VBAT: RTC backup battery 2.5-3.5 V (typ. 3.0 V); constant uA load; do not ground | RTC domain, not a boot strap |
| 78 | `GPIO_VREF` | GPIO_VREF must be tied to CM5_3.3V (pins 84/86) or CM5_1.8V (pins 88/90); must not float or be grounded | supply reference |
| 89 | `WL_nDisable` | WL_nDisable: float = wireless enabled; low = disable Wi-Fi | internally pulled up 1.8 k to 3.3 V |
| 91 | `BT_nDisable` | BT_nDisable: float = Bluetooth enabled; low = disable Bluetooth | internally pulled up 1.8 k to 3.3 V |
| 92 | `PWR_Button` | PWR_Button: short press toggles power on/off; hold >5 s forces shutdown | pulled up to 5 V via 10 k |
| 93 | `nRPIBOOT` | nRPIBOOT: hold low within 2 ms of 5 V rise for USB boot; float for normal boot | internally pulled up 10 k to 3.3 V |
| 94 | `CC1` | CC1: USB-C PD configuration channel (5 A at 5 V negotiation); not a boot strap | analog / CC |
| 96 | `CC2` | CC2: USB-C PD configuration channel (5 A at 5 V negotiation); not a boot strap | analog / CC |
| 99 | `PMIC_Enable` | PMIC_Enable: must rise after 5 V rail; drive low for lowest-power shutdown | input; internally pulled up 100 k to 5 V |
| 100 | `CAM_GPIO1` | CAM_GPIO1: pulled up, driven low during boot to emulate nRESET; optional camera power control | pulled up; low pulse during boot |
| 104 | `PCIE_nWAKE` | PCIE_nWAKE: 3.3 V; pull up to CM5_3.3V with 8.2 k (or leave NC if wake unused) | pulled up; can be left unconnected |
| 106 | `PCIE_PWR_EN` | PCIE_PWR_EN: active-high output indicating PCIe device may be powered | output; no boot strap |

Blank or omitted pins are documented in the full matrix. Reset pulls for ordinary GPIOs are in [`matrix/pin-compatibility-long.csv`](../../matrix/pin-compatibility-long.csv).

## Module caveats

- Pin 76 is VBAT (RTC backup battery, 2.5-3.5 V), not an SD detect input.
- Pins 94/96 are USB-C CC1/CC2 for PD negotiation; baseline carrier does not connect them.
- Pin 100 is CAM_GPIO1 (pulled up, driven low during boot to emulate nRESET), not an nEXTRST input.
- Pins 16/19 are Fan_Tacho/Fan_PWM, not Ethernet SYNC_IN/nLED1.
- USB 3 port 0 pins 128-142 overlap CSI/audio pins on other modules; optional USB3 circuit must stay DNP unless a CM5 is fitted.

## Sources

- `rpi-cm5-datasheet` — [Raspberry Pi Compute Module 5 datasheet](https://pip-assets.raspberrypi.com/categories/944-raspberry-pi-compute-module-5/documents/RP-008180-DS-8-cm5-datasheet.pdf) (RP-008180-DS-8)
- `rpi-cm5-forward-guidance` — [Raspberry Pi Compute Module 5 forward guidance](https://pip-assets.raspberrypi.com/categories/945-forward-guidance/documents/RP-005110-WP-7-CM5%20Forward%20Guidance.pdf) (RP-005110-WP-7)

See [`docs/REFERENCES.md`](../../docs/REFERENCES.md) for what each source covers.
