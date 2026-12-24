# Radxa CM3

**Vendor:** Radxa Computer (Shenzhen) Co., Ltd · **SoC:** RK3566 · **CPU:** 4x Arm Cortex-A55 @ up to 1.8 GHz · **GPU:** Arm Mali-G52 · **NPU:** 0.8 TOPS (vendor also lists 1 TOPS for some variants)

**Connectors:** 3 (third connector not populated on carrier) · **Pinout revision:** V1.32 (v1.3 pinout XLSX + V1.32 change log on the same sheet) · **Status:** candidate

**Carrier designators:** A: J69 pins 1-100; B: J68 pins 101-200; extra: J1 pins 1-100 (optional carrier J3, DNP)

## Carrier profile

| Setting | Value |
|---|---|
| Rail profile | `5v0` — 5.0 V recommended, range 3.8–5.2 V |
| Module power pins | 77, 79, 81, 83, 85, 87 (`+5V_INPUT`) |
| Carrier rail budget | 3.0 A |
| `VSEL` | `5V0` |
| `RADXA_5V_HDMI` (pin 106) | `open` |
| `SD_DET_VBAT` (pin 76) | `SD_DET` |
| `VREF_SEL` (pin 78) | `3V3` — GPIO_VREF input, 3.3 V default or 1.8 V; tie to pins 84/86 or 88/90. |
| `USB2_ROLE` | `host` |
| `USB3_CM5` block | `dnp` |

Profile notes:

- Pinout pinned to V1.32; V1.3 modules differ at pins 37/93.
- Optional J3 leaves J1 pins 94/96/98 unconnected (USB_5V_IN on CM3; GPIO on CM5).
- NVMe is verify until the PCIe control voltage on pins 102/109 is confirmed.
- Optional J3 third 100-pin socket (DNP default) enables one USB 3.0/USB 2.0 host port on J1 pins 45/47/51/53/57/59; J3 pins 94/96/98 stay unconnected and must never see 5 V.

## Carrier features

| Feature | Status |
|---|---|
| `eth0` | yes |
| `hdmi0` | yes |
| `usb2_host` | yes |
| `usb2_device` | optional |
| `usb3_host` | optional |
| `sd` | yes |
| `nvme` | verify |
| `eth_leds` | optional |
| `debug_uart` | optional |
| `aux_i2c` | optional |
| `boot_recovery` | no |
| `eeprom_wp` | optional |
| `hdmi1` | no |
| `dsi` | no |
| `csi` | no |
| `edp` | no |
| `gpio_header` | no |
| `fan` | no |
| `usb_pd` | no |
| `analog_audio` | no |
| `j3_usb3_host` | optional |

Status values: `yes` (wired, bench verification tracked separately), `optional` (DNP/assembly option), `verify` (bench-verify before claiming), `lite_only`, `no`.

## Special pins and carrier rules

| Pin | Signal | Carrier net | Carrier rule / treatment | Conflicts |
|---|---|---|---|---|
| 16 | `NC` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 18 | `NC` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 19 | `PHY1_LED0_Y1` | `NC` | Pin 19 is not used; no fan header. Ethernet LEDs only optionally on pins 15/17. | C-017 |
| 20 | `EEPROM_NWP` | `CM_EEPROM_WP` | 2-pin jumper to GND, open by default; 10 k pull-up DNP. | C-015 |
| 21 | `PI_NLED_ACTIVITY` | `NC` | Leave pin 21 unconnected in Rev A. | C-018 |
| 73 | `NC` | `NC_OR_SD_VDD_OVERRIDE` | Leave pin 73 open; optional 0R to CM_3V3 for Pi 1.8 V SD experiments only (not baseline). | C-011 |
| 76 | `SDMMC0_DET_L` | `SD_DET_VBAT` | 3-pin selector: SD_DET (socket switch to GND, 100 k pull-up to gated CM_3V3), VBAT (CR2032 coin cell 2.5-3.5 V), or OPEN. | C-003 |
| 78 | `GPIO_VREF` | `CM_VREF` | Connect to CM_3V3 through VREF_SEL 0R (default 3.3 V); optional CM_1V8. Do not connect to carrier 3V3_SYS or ground. | C-004 |
| 92 | `PMIC_SLEEP_H` | `NC` | Leave pin 92 unconnected. No carrier reset button or supervisor on pin 92 in Rev A. | C-006 |
| 93 | `SARADC_VIN0_KEY/RECOVERY` | `CM_BOOT_N` | DNP momentary pushbutton to GND through 0R; 10 k pull-up DNP. Default open. | C-009 |
| 94 | `NC` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 96 | `NC` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 99 | `PWRON_KEY` | `CM_PWR_KEY_N` | Open-drain N-channel MOSFET or momentary pushbutton to GND only; no external pull-up, no push-pull driver. ESD and 3.3 V gate clamp. Label PWR KEY. | C-008 |
| 100 | `PMIC_RESET_KEY` | `NC` | Leave pin 100 unconnected. No shared reset circuit. | C-007 |
| 102 | `PCIE20_CLKREQN_M2` | `PCIE_CLKREQ_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 106 | `NC` | `RADXA_5V_HDMI` | 2-pin jumper from 5V_SYS through 0.5 A fuse/load switch to pin 106. DNP/open by default. | — |
| 109 | `PCIE_NRST` | `PCIE_PERST_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 111 | `NC` | `USB3_CM5_VBUS_EN` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-014 |
| 128 | `MIPI_CSI_RX_D2N` | `USB3_CM5_RX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 130 | `MIPI_CSI_RX_D2P` | `USB3_CM5_RX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 134 | `MIPI_CSI_RX_D3N` | `USB3_CM5_DP` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 136 | `MIPI_CSI_RX_D3P` | `USB3_CM5_DM` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 140 | `MIPI_CSI_RX_CLK1N` | `USB3_CM5_TX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 142 | `MIPI_CSI_RX_CLK1P` | `USB3_CM5_TX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 143 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 145 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 146 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 147 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 148 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 149 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 152 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 154 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 157 | `MIPI_DSI_TX0_D0N/LVDS_TX0_D0N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 158 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 159 | `MIPI_DSI_TX0_D0P/LVDS_TX0_D0P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 160 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 163 | `MIPI_DSI_TX0_D1N/LVDS_TX0_D1N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 164 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 165 | `MIPI_DSI_TX0_D1P/LVDS_TX0_D1P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 166 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 169 | `MIPI_DSI_TX0_CLKN/LVDS_TX0_CLKN` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 171 | `MIPI_DSI_TX0_CLKP/LVDS_TX0_CLKP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |

## Boot, strap and control pins

| Pin | Signal | Boot / strap behavior | Reset / strap state |
|---|---|---|---|
| 20 | `EEPROM_NWP` | EEPROM_NWP: boot EEPROM write-protect input | verify |
| 37 | `4G_DISABLE` | V1.32: 4G_DISABLE (V1.3: SARADC_IN3; V1.32 moved ADC input to third connector J1 pin 14) | revision-dependent |
| 76 | `SDMMC0_DET_L` | SDMMC0_DET_L: microSD card detect input; pull low by default for SD boot | verify |
| 78 | `GPIO_VREF` | GPIO_VREF: default 3.3 V or 1.8 V; tie to pins 84/86 or 88/90 | supply reference |
| 92 | `PMIC_SLEEP_H` | PMIC_SLEEP_H: DSB sleep signal; external CPU status | V1.1/V1.2 NC; output on V1.3+ |
| 93 | `SARADC_VIN0_KEY/RECOVERY` | V1.32: SARADC_VIN0_KEY/RECOVERY boot key input (V1.3: NC) | revision-dependent |
| 99 | `PWRON_KEY` | PWRON_KEY: power key input | verify |
| 100 | `PMIC_RESET_KEY` | PMIC_RESET_KEY: reset key input | verify |

Blank or omitted pins are documented in the full matrix. Reset pulls for ordinary GPIOs are in [`matrix/pin-compatibility-long.csv`](../../matrix/pin-compatibility-long.csv).

## Module caveats

- V1.32 swaps functions between J69 pin 37/93 and J1 pin 14/26; older V1.3 modules differ.
- SD card detect is pin 76 on Radxa CM3 but third connector J1 pin 74 on Radxa CM5.
- J1 pins 94/96/98 are USB_5V_IN; never feed 5 V to those pins on a Radxa CM5. J3 leaves them unconnected.
- Datasheet states +5V_INPUT range 3.8-5.2 V; use the 5.0 V profile.

## Sources

- `radxa-cm3-datasheet` — [Radxa CM3 datasheet](https://dl.radxa.com/cm3/docs/radxa_cm3_datasheet.pdf) (Revision 1.2 (2024-07-12))
- `radxa-cm3-pinout` — [Radxa CM3 V1.3 to V1.32 pinout spreadsheet](https://dl.radxa.com/cm3/docs/radxa_cm3_v1300_to_1320_pinout.xlsx) (V1.3 base + V1.32 change log)
- `radxa-cm5-faq` — [Radxa CM5 FAQ](https://docs.radxa.com/en/compute-module/cm5/faq)

See [`docs/REFERENCES.md`](../../docs/REFERENCES.md) for what each source covers.
