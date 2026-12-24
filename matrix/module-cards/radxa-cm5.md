# Radxa CM5

**Vendor:** Radxa Computer (Shenzhen) Co., Ltd · **SoC:** RK3588S2 · **CPU:** 4x Arm Cortex-A76 + 4x Arm Cortex-A55 · **GPU:** Arm Mali-G610 MC4 · **NPU:** 6 TOPS (INT8)

**Connectors:** 3 (third connector not populated on carrier) · **Pinout revision:** Radxa CM5 V2.21 pinout XLSX (U13-A / U13-B) · **Status:** candidate

**Carrier designators:** A: U13-A pins 1-100; B: U13-B pins 101-200; extra: J1 pins 1-100 (optional carrier J3, DNP)

## Carrier profile

| Setting | Value |
|---|---|
| Rail profile | `4v0` — 4.0 V recommended, range 3.6–5.2 V |
| Module power pins | 77, 79, 81, 83, 85, 87 (`VCC_SYSIN`) |
| Carrier rail budget | 3.0 A |
| `VSEL` | `4V0` |
| `RADXA_5V_HDMI` (pin 106) | `fitted` |
| `SD_DET_VBAT` (pin 76) | `OPEN` |
| `VREF_SEL` (pin 78) | `3V3` — GPIO_VREF I/O reference; GPIO banks include both 1.8 V and 3.3 V types. |
| `USB2_ROLE` | `host` |
| `USB3_CM5` block | `dnp` |

Profile notes:

- RADXA_5V_HDMI must be fitted on the 4.0 V rail profile; it feeds 5 V to pin 106.
- SDMMC_DET_L is on third connector J1 pin 74, which J3 does not route; microSD boot is not supported in Rev A. Use onboard eMMC or NVMe.
- USB 3 / Type-C alternate mode on J1 is not available; one USB 3.0 host port is optional through J3.
- NVMe support is verify until PCIe control levels (pins 102/109) are measured and M.2 PERST#/CLKREQ# conditioning is confirmed.
- Optional J3 third 100-pin socket (DNP default) enables one USB 3.0/USB 2.0 host port on J1 pins 45/47/51/53/57/59; J3 pins 94/96/98 stay unconnected and must never see 5 V.

## Carrier features

| Feature | Status |
|---|---|
| `eth0` | yes |
| `hdmi0` | yes |
| `usb2_host` | yes |
| `usb2_device` | optional |
| `usb3_host` | optional |
| `sd` | no |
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
| `j3_usb3_host` | optional |

Status values: `yes` (wired, bench verification tracked separately), `optional` (DNP/assembly option), `verify` (bench-verify before claiming), `lite_only`, `no`.

## Special pins and carrier rules

| Pin | Signal | Carrier net | Carrier rule / treatment | Conflicts |
|---|---|---|---|---|
| 16 | `NC` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 18 | `NC` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 19 | `PHY1_LED0_Y1` | `NC` | Pin 19 is not used; no fan header. Ethernet LEDs only optionally on pins 15/17. | C-017 |
| 20 | `HP_INT` | `CM_EEPROM_WP` | 2-pin jumper to GND, open by default; 10 k pull-up DNP. | C-015 |
| 21 | `PWM15_M1` | `NC` | Leave pin 21 unconnected in Rev A. | C-018 |
| 73 | `VCCIO_FLASH` | `NC_OR_SD_VDD_OVERRIDE` | Leave pin 73 open; optional 0R to CM_3V3 for Pi 1.8 V SD experiments only (not baseline). | C-011 |
| 76 | `NC` | `SD_DET_VBAT` | 3-pin selector: SD_DET (socket switch to GND, 100 k pull-up to gated CM_3V3), VBAT (CR2032 coin cell 2.5-3.5 V), or OPEN. | — |
| 78 | `GPIO_VREF` | `CM_VREF` | Connect to CM_3V3 through VREF_SEL 0R (default 3.3 V); optional CM_1V8. Do not connect to carrier 3V3_SYS or ground. | C-004 |
| 92 | `RESET_L` | `NC` | Leave pin 92 unconnected. No carrier reset button or supervisor on pin 92 in Rev A. | C-006 |
| 93 | `SARADC_VIN0_BOOT` | `CM_BOOT_N` | DNP momentary pushbutton to GND through 0R; 10 k pull-up DNP. Default open. | C-009 |
| 94 | `NC` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 96 | `SARADC_VIN4` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 99 | `PWRON_L` | `CM_PWR_KEY_N` | Open-drain N-channel MOSFET or momentary pushbutton to GND only; no external pull-up, no push-pull driver. ESD and 3.3 V gate clamp. Label PWR KEY. | C-008 |
| 100 | `SPI0_MISO_M1` | `NC` | Leave pin 100 unconnected. No shared reset circuit. | C-007 |
| 102 | `PCIE20X1_2_CLKREQN_M0` | `PCIE_CLKREQ_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 106 | `5V_HDMI` | `RADXA_5V_HDMI` | 2-pin jumper from 5V_SYS through 0.5 A fuse/load switch to pin 106. DNP/open by default. | C-005 |
| 109 | `PCIE20X1_2_PERSTN_M0` | `PCIE_PERST_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 111 | `NC` | `USB3_CM5_VBUS_EN` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-014 |
| 128 | `MIPI_CSI0_RX_D0N` | `USB3_CM5_RX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 130 | `MIPI_CSI0_RX_D0P` | `USB3_CM5_RX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 134 | `MIPI_CSI0_RX_D1N` | `USB3_CM5_DP` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 136 | `MIPI_CSI0_RX_D1P` | `USB3_CM5_DM` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 140 | `MIPI_CSI0_RX_CLK0N` | `USB3_CM5_TX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 142 | `MIPI_CSI0_RX_CLK0P` | `USB3_CM5_TX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 143 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 145 | `HDMI0_TX_SBDP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 146 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 147 | `HDMI0_TX_SBDN` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 148 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 149 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 152 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 154 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 157 | `MIPI_DPHY0_TX_D0N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 158 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 159 | `MIPI_DPHY0_TX_D0P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 160 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 163 | `MIPI_DPHY0_TX_D1N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 164 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 165 | `MIPI_DPHY0_TX_D1P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 166 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 169 | `MIPI_DPHY0_TX_CLKN` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 171 | `MIPI_DPHY0_TX_CLKP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |

## Boot, strap and control pins

| Pin | Signal | Boot / strap behavior | Reset / strap state |
|---|---|---|---|
| 20 | `HP_INT` | HP_INT on Radxa CM5 (not EEPROM write-protect) | do not reuse as Pi EEPROM_nWP |
| 76 | `NC` | NC on the two 100-pin connectors; SDMMC_DET_L is on third connector J1 pin 74 | no connect on dual interface |
| 78 | `GPIO_VREF` | GPIO_VREF: I/O reference input (1.8 V or 3.3 V) | supply reference |
| 92 | `RESET_L` | RESET_L: module reset input, active low | verify |
| 93 | `SARADC_VIN0_BOOT` | SARADC_VIN0_BOOT: ADC boot/recovery key input | verify |
| 99 | `PWRON_L` | PWRON_L: PMIC power-on key input, active low | verify |
| 106 | `5V_HDMI` | 5V_HDMI: supply 5 V here when VCC_SYSIN is below 5 V (e.g. 4.0 V profile); NC when VCC_SYSIN = 5 V | power input in <5 V profile |

Blank or omitted pins are documented in the full matrix. Reset pulls for ordinary GPIOs are in [`matrix/pin-compatibility-long.csv`](../../matrix/pin-compatibility-long.csv).

## Module caveats

- CRITICAL: Radxa CM3 IO/older designs feed 5 V to J1 pins 94/96/98; those pins are GPIO on Radxa CM5 and Radxa states the module will be damaged. Optional J3 leaves them unconnected.
- Pin 20 is HP_INT, not EEPROM_nWP.
- Pin 73 is VCCIO_FLASH, not SD_VDD_OVERRIDE.
- Pin 106 is 5V_HDMI when VCC_SYSIN is below 5 V.
- SDMMC_DET_L (J1 pin 74) is not routed on J3, so microSD boot is not supported in Rev A; J1 pin 90 (RTC_32K_SOC) is already in use.

## Sources

- `radxa-cm5-pinout` — [Radxa CM5 V2.21 pinout spreadsheet](https://dl.radxa.com/cm5/v2210/radxa_cm5_v2210_pinout.xlsx) (V2.21 (file radxa_cm5_v2210_pinout.xlsx))
- `radxa-cm5-design-note` — [Radxa CM5 Carrier Board design note](https://dl.radxa.com/cm5/radxa_cm5_carrier_board_design_note.pdf) (v1.0 (2024-03-13))
- `radxa-cm5-product-brief` — [Radxa CM5 product brief](https://dl.radxa.com/cm5/radxa_cm5_product_brief.pdf) (2024-09-04)
- `radxa-cm5-faq` — [Radxa CM5 FAQ](https://docs.radxa.com/en/compute-module/cm5/faq)
- `radxa-cm5-hardware-interface` — [Radxa CM5 hardware interface](https://docs.radxa.com/en/som/cm/cm5/hardware/hw-interface)

See [`docs/REFERENCES.md`](../../docs/REFERENCES.md) for what each source covers.
