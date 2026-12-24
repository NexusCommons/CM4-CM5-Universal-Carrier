# Pine64 SOQuartz

**Vendor:** Pine Store Limited (Pine64) · **SoC:** RK3566 · **CPU:** 4x Arm Cortex-A55 @ 1.8 GHz · **GPU:** Arm Mali-G52 · **NPU:** 0.8 TOPS

**Connectors:** 2 · **Pinout revision:** SOQuartz Module Connector Pin Assignments ver 1.0 (ODS) · **Status:** candidate

**Carrier designators:** A: Top connector pins 1-100; B: Bottom connector pins 101-200

## Carrier profile

| Setting | Value |
|---|---|
| Rail profile | `5v0` — 5.0 V recommended |
| Module power pins | 77, 79, 81, 83, 85, 87 (`VBUS`) |
| Carrier rail budget | 3.0 A |
| `VSEL` | `5V0` |
| `RADXA_5V_HDMI` (pin 106) | `open` |
| `SD_DET_VBAT` (pin 76) | `OPEN` |
| `VREF_SEL` (pin 78) | `3V3` — VCCIO6_1/VCCIO6_2: I/O bank 6 supply reference; SOQuartz BLADE provides a 3.3 V / 1.8 V GPIO voltage jumper. |
| `USB2_ROLE` | `host` |
| `USB3_CM5` block | `dnp` |

Profile notes:

- Pin 76 is reserved: keep SD_DET_VBAT = OPEN.
- Pin 73 is VCC3V3_SD and is left open.
- One HDMI only; pins 143-166 carry eDP and are not used.

## Carrier features

| Feature | Status |
|---|---|
| `eth0` | yes |
| `hdmi0` | yes |
| `usb2_host` | yes |
| `usb2_device` | optional |
| `usb3_host` | no |
| `sd` | yes |
| `nvme` | yes |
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
| 16 | `NC` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 18 | `NC` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 19 | `PHY0_LED0/CFG_EXT` | `NC` | Pin 19 is not used; no fan header. Ethernet LEDs only optionally on pins 15/17. | C-017 |
| 20 | `FLASH_WPn` | `CM_EEPROM_WP` | 2-pin jumper to GND, open by default; 10 k pull-up DNP. | C-015 |
| 21 | `DIY_LED` | `NC` | Leave pin 21 unconnected in Rev A. | C-018 |
| 73 | `VCC3V3_SD` | `NC_OR_SD_VDD_OVERRIDE` | Leave pin 73 open; optional 0R to CM_3V3 for Pi 1.8 V SD experiments only (not baseline). | C-011 |
| 76 | `RESERVED` | `SD_DET_VBAT` | 3-pin selector: SD_DET (socket switch to GND, 100 k pull-up to gated CM_3V3), VBAT (CR2032 coin cell 2.5-3.5 V), or OPEN. | — |
| 78 | `VCCIO6_1,VCCIO6_2` | `CM_VREF` | Connect to CM_3V3 through VREF_SEL 0R (default 3.3 V); optional CM_1V8. Do not connect to carrier 3V3_SYS or ground. | C-004 |
| 92 | `RESETn` | `NC` | Leave pin 92 unconnected. No carrier reset button or supervisor on pin 92 in Rev A. | C-006 |
| 93 | `eMMC_CLKOUT` | `CM_BOOT_N` | DNP momentary pushbutton to GND through 0R; 10 k pull-up DNP. Default open. | C-009 |
| 94 | `SARADC_VIN3` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 96 | `SARADC_VIN2` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 99 | `PMIC_PWRON` | `CM_PWR_KEY_N` | Open-drain N-channel MOSFET or momentary pushbutton to GND only; no external pull-up, no push-pull driver. ESD and 3.3 V gate clamp. Label PWR KEY. | C-008 |
| 100 | `GPIO-raise at leats 1 second after RUN_PG` | `NC` | Leave pin 100 unconnected. No shared reset circuit. | C-007 |
| 102 | `PCIE20_CLKREQn_3V3_L` | `PCIE_CLKREQ_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 106 | `RESERVED` | `RADXA_5V_HDMI` | 2-pin jumper from 5V_SYS through 0.5 A fuse/load switch to pin 106. DNP/open by default. | — |
| 109 | `PCIE20_PERSTn_3V3_L` | `PCIE_PERST_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 111 | `NC` | `USB3_CM5_VBUS_EN` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-014 |
| 128 | `MIPI_CSI_RX_D0N` | `USB3_CM5_RX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 130 | `MIPI_CSI_RX_D0P` | `USB3_CM5_RX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 134 | `MIPI_CSI_RX_D1N` | `USB3_CM5_DP` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 136 | `MIPI_CSI_RX_D1P` | `USB3_CM5_DM` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 140 | `MIPI_CSI_RX_CLK0N` | `USB3_CM5_TX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 142 | `MIPI_CSI_RX_CLK0P` | `USB3_CM5_TX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 143 | `EDP_TX_D3P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 145 | `EDP_SDA` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 146 | `EDP_TX_D2P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 147 | `EDP_SCL` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 148 | `EDP_TX_D2N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 149 | `EDP_TX_D3N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 152 | `EDP_TX_D1P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 154 | `EDP_TX_D1N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 157 | `MIPI_DSI_TX0_D0N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 158 | `EDP_TX_D0P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 159 | `MIPI_DSI_TX0_D0P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 160 | `EDP_TX_D0N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 163 | `MIPI_DSI_TX0_D1N` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 164 | `EDP_TX_AUXP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 165 | `MIPI_DSI_TX0_D1P` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 166 | `EDP_TX_AUXN` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 169 | `MIPI_DSI_TX0_CLKN` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 171 | `MIPI_DSI_TX0_CLKP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |

## Boot, strap and control pins

| Pin | Signal | Boot / strap behavior | Reset / strap state |
|---|---|---|---|
| 20 | `FLASH_WPn` | FLASH_WPn: SPI flash write protect | verify |
| 21 | `DIY_LED` | DIY_LED (transistor collector pin) | output; no boot strap |
| 75 | `SDMMC_PWR` | SDMMC_PWR: microSD power enable | verify |
| 76 | `RESERVED` | RESERVED on SOQuartz | reserved |
| 78 | `VCCIO6_1,VCCIO6_2` | VCCIO6_1/VCCIO6_2: I/O bank 6 supply reference (3.3 V default / 1.8 V option) | supply reference |
| 92 | `RESETn` | RESETn: module reset, active low | verify |
| 93 | `eMMC_CLKOUT` | eMMC_CLKOUT / nRPIBOOT strap | verify |
| 99 | `PMIC_PWRON` | PMIC_PWRON: PMIC power-on key input | verify |
| 100 | `GPIO-raise at leats 1 second after RUN_PG` | nEXTRST: raise at least 1 s after RUN_PG | verify |

Blank or omitted pins are documented in the full matrix. Reset pulls for ordinary GPIOs are in [`matrix/pin-compatibility-long.csv`](../../matrix/pin-compatibility-long.csv).

## Module caveats

- Pin 73 is VCC3V3_SD (3.3 V power output); do not tie it to Pi SD_VDD_OVERRIDE circuits.
- Pin 76 is reserved (not SD detect).
- HDMI1 pins carry eDP on SOQuartz; baseline does not use them.
- Vendor publishes no pin-level list of CM4 differences; matrix relies on the official ODS.

## Sources

- `pine-soquartz-pinout` — [SOQuartz Module Connector Pin Assignments ver 1.0](https://files.pine64.org/doc/quartz64/SOQuartz%20Connector%20Pin%20Assignments%20ver%201.0.ods) (ver 1.0 (ODS))
- `pine-soquartz-docs` — [SOQuartz documentation and pin page](https://pine64.org/documentation/SOQuartz/Pins)
- `pine-soquartz-blade` — [SOQuartz BLADE baseboard section (SOQuartz single-page documentation)](https://pine64.org/documentation/SOQuartz/_full)

See [`docs/REFERENCES.md`](../../docs/REFERENCES.md) for what each source covers.
