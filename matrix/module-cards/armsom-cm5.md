# ArmSoM CM5

**Vendor:** ArmSoM · **SoC:** RK3576 · **CPU:** 4x Arm Cortex-A72 @ 2.2 GHz + 4x Arm Cortex-A53 @ 1.8 GHz · **GPU:** Arm Mali-G52 MC3 · **NPU:** 6 TOPS (INT8)

**Connectors:** 2 · **Pinout revision:** ArmSoM-CM5 pin list updated 2024-12-12 (vendor docs image); older 2024-04-22 XLSX differs · **Status:** candidate

**Carrier designators:** A: CON1 pins 1-100; B: pins 101-200

## Carrier profile

| Setting | Value |
|---|---|
| Rail profile | `4v0` — 4.0 V recommended, range 4.0–5.5 V |
| Module power pins | 77, 79, 81, 83, 85, 87 (`VCC5V0_SYS_S5`) |
| Carrier rail budget | 3.0 A |
| `VSEL` | `4V0` |
| `RADXA_5V_HDMI` (pin 106) | `open` |
| `SD_DET_VBAT` (pin 76) | `SD_DET` |
| `VREF_SEL` (pin 78) | `3V3` — Pin 78 is NC on ArmSoM CM5 per updated vendor pin list; it is not the GPIO_VREF input. GPIO/I2C/ADC pins are 3.3 V. |
| `USB2_ROLE` | `host` |
| `USB3_CM5` block | `dnp` |

Profile notes:

- RADXA_5V_HDMI must be open: pin 106 is USB3_OTG0_SSTX2N on ArmSoM.
- Pin 78 is NC; VREF_SEL has no effect on ArmSoM.
- Pin 76 is SDMMC0_DET_L: SD_DET_VBAT = SD_DET.
- NVMe is verify until PCIe0 control levels and pin 100 PCIE1_PWR_EN handling are confirmed.

## Carrier features

| Feature | Status |
|---|---|
| `eth0` | yes |
| `hdmi0` | yes |
| `usb2_host` | yes |
| `usb2_device` | optional |
| `usb3_host` | no |
| `sd` | yes |
| `nvme` | verify |
| `eth_leds` | optional |
| `debug_uart` | optional |
| `aux_i2c` | optional |
| `boot_recovery` | no |
| `eeprom_wp` | no |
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
| 16 | `USB2_HOST1_DP` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 18 | `USB2_HOST1_DM` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 19 | `PWM2_CH6_M2` | `NC` | Pin 19 is not used; no fan header. Ethernet LEDs only optionally on pins 15/17. | C-017 |
| 20 | `EEPROM_NWP` | `CM_EEPROM_WP` | 2-pin jumper to GND, open by default; 10 k pull-up DNP. | C-015 |
| 21 | `LED_GREEN_EN` | `NC` | Leave pin 21 unconnected in Rev A. | C-018 |
| 73 | `NC` | `NC_OR_SD_VDD_OVERRIDE` | Leave pin 73 open; optional 0R to CM_3V3 for Pi 1.8 V SD experiments only (not baseline). | C-011 |
| 76 | `SDMMC0_DET_L` | `SD_DET_VBAT` | 3-pin selector: SD_DET (socket switch to GND, 100 k pull-up to gated CM_3V3), VBAT (CR2032 coin cell 2.5-3.5 V), or OPEN. | C-003, C-020 |
| 78 | `NC` | `CM_VREF` | Connect to CM_3V3 through VREF_SEL 0R (default 3.3 V); optional CM_1V8. Do not connect to carrier 3V3_SYS or ground. | C-004, C-020 |
| 92 | `RESET_L` | `NC` | Leave pin 92 unconnected. No carrier reset button or supervisor on pin 92 in Rev A. | C-006 |
| 93 | `SARADC_VIN0_BOOT` | `CM_BOOT_N` | DNP momentary pushbutton to GND through 0R; 10 k pull-up DNP. Default open. | C-009 |
| 94 | `ADC_VIN4_3V3` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010, C-020 |
| 96 | `ADC_VIN5_3V3` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010, C-020 |
| 99 | `PWRON_L` | `CM_PWR_KEY_N` | Open-drain N-channel MOSFET or momentary pushbutton to GND only; no external pull-up, no push-pull driver. ESD and 3.3 V gate clamp. Label PWR KEY. | C-008 |
| 100 | `PCIE1_PWR_EN` | `NC` | Leave pin 100 unconnected. No shared reset circuit. | C-007, C-020 |
| 102 | `PCIE0_CLKREQn_M0` | `PCIE_CLKREQ_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 106 | `USB3_OTG0_SSTX2N/D3N` | `RADXA_5V_HDMI` | 2-pin jumper from 5V_SYS through 0.5 A fuse/load switch to pin 106. DNP/open by default. | C-005 |
| 109 | `PCIE0_PERSTn` | `PCIE_PERST_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 111 | `PCIE0_WAKEn_M0` | `USB3_CM5_VBUS_EN` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-014 |
| 128 | `MIPI_DPHY_CSI3_RX_D0N` | `USB3_CM5_RX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 130 | `MIPI_DPHY_CSI3_RX_D0P` | `USB3_CM5_RX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 134 | `MIPI_DPHY_CSI3_RX_D1N` | `USB3_CM5_DP` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 136 | `MIPI_DPHY_CSI3_RX_D1P` | `USB3_CM5_DM` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 140 | `MIPI_DPHY_CSI3_RX_CLKN` | `USB3_CM5_TX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 142 | `MIPI_DPHY_CSI3_RX_CLKP` | `USB3_CM5_TX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 143 | `MIPI_DPHY_CSI_CAM2_PDN_3V3` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 145 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 146 | `USB3_OTG0_SSRX2P/D2P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 147 | `HDMI_TX_SBDP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 148 | `USB3_OTG0_SSRX2N/D2N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 149 | `HDMI_TX_SBDN` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 152 | `USB3_OTG0_SSTX1P/D1P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 154 | `USB3_OTG0_SSTX1N/D1N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 157 | `PCIE1_REFCLKP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 158 | `USB3_OTG0_SSRX1P/D0P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 159 | `PCIE1_REFCLKN` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 160 | `USB3_OTG0_SSRX1N/D0N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 163 | `PCIE1_RXP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 164 | `TYPEC_AUXP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 165 | `PCIE1_RXN` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 166 | `TYPEC_AUXN` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 169 | `PCIE1_TXP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 171 | `PCIE1_TXN` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |

## Boot, strap and control pins

| Pin | Signal | Boot / strap behavior | Reset / strap state |
|---|---|---|---|
| 1 | `GND` | GND (updated vendor pin list); older 2024-04-22 sheet marked NC | verify |
| 21 | `LED_GREEN_EN` | LED_GREEN_EN / UART4_TX / I2C6_SCL; v1.2 pin issue fixed in v1.3 | module revision dependent |
| 51 | `CAM1_CLKI_OUT_1V8` | CAM1_CLKI_OUT_1V8 (1.8 V camera clock output) | 1.8 V output |
| 76 | `SDMMC0_DET_L` | SDMMC0_DET_L: microSD card detect input | verify |
| 78 | `NC` | NC on ArmSoM CM5: not connected to GPIO_VREF; carrier must not rely on this pin as an output | NC on module |
| 92 | `RESET_L` | RESET_L: module reset input, active low | verify |
| 93 | `SARADC_VIN0_BOOT` | SARADC_VIN0_BOOT: ADC boot key input | verify |
| 99 | `PWRON_L` | PWRON_L: power key input, active low | verify |
| 100 | `PCIE1_PWR_EN` | PCIE1_PWR_EN: PCIe 1 power enable output | verify |
| 106 | `USB3_OTG0_SSTX2N/D3N` | USB3_OTG0_SSTX2N/D3N: high-speed USB3 lane, not a power pin | do not feed 5 V |

Blank or omitted pins are documented in the full matrix. Reset pulls for ordinary GPIOs are in [`matrix/pin-compatibility-long.csv`](../../matrix/pin-compatibility-long.csv).

## Module caveats

- Pin 76 is SDMMC0_DET_L (unlike Pi CM5 VBAT).
- Pin 78 is NC; do not depend on an internal GPIO_VREF connection.
- Pin 100 is PCIE1_PWR_EN; pin 100 is not a reset pin.
- Pins 16/18 are USB2_HOST1_DP/DM, not Ethernet SYNC/NC.
- Updated 2024-12-12 vendor pin list differs from the 2024-04-22 XLSX at pins including 1, 21, 76, 78, 94-97, 100; matrix uses the 2024-12-12 image.
- v1.2 modules had a pin 21 defect; fixed in v1.3.

## Sources

- `armsom-cm5-docs` — [ArmSoM CM5 product introduction](https://docs.armsom.org/armsom-cm5)
- `armsom-cm5-pinlist` — [ArmSoM-CM5 pin list (vendor spreadsheet 2024-04-22 and docs image updated 2024-12-12)](https://docs.google.com/spreadsheets/d/1TFBTV2u73eYIFKA2MqlkeFjA-SvN_Uhu/edit) (XLSX 2024-04-22; docs image 2024-12-12 (matrix uses the image where they differ))

See [`docs/REFERENCES.md`](../../docs/REFERENCES.md) for what each source covers.
