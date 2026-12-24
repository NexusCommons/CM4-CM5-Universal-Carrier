# Libre Computer Alta Compute Module (AML-A311D-CM)

**Vendor:** Libre Computer (Imprecision Systems LLC) · **SoC:** Amlogic A311D · **CPU:** 4x Arm Cortex-A73 + 2x Arm Cortex-A53 · **GPU:** Arm Mali-G52 MC2 · **NPU:** 5 TOPS

**Connectors:** 2 · **Pinout revision:** Libre Computer hardware-gpio data/aml-a311d-cm.json (vendor pinout marked preliminary and not final) · **Status:** candidate

**Carrier designators:** A: J1 pins 1-100; B: J2 pins 101-200

## Carrier profile

| Setting | Value |
|---|---|
| Rail profile | `5v0` — 5.0 V recommended, range 5.0–5.5 V |
| Module power pins | 77, 79, 81, 83, 85, 87 (`5V_IN`) |
| Carrier rail budget | 3.0 A |
| `VSEL` | `5V0` |
| `RADXA_5V_HDMI` (pin 106) | `open` |
| `SD_DET_VBAT` (pin 76) | `SD_DET` |
| `VREF_SEL` (pin 78) | `3V3` — GPIO_VREF / GPIOA_VIO sets the voltage of GPIOA bank (1.8 V, 2.5 V or 3.3 V). |
| `USB2_ROLE` | `host` |
| `USB3_CM5` block | `dnp` |

Profile notes:

- Pin 167 is GPIOX_9, not GND; the carrier leaves pin 167 unconnected.
- SD_DET_VBAT must be SD_DET; never fit VBAT (vendor warns the RTC coin cell must be removed on CM5 IO).
- Libre pinout is marked preliminary by the vendor.
- PCIe is muxed with USB 3: nvme is verify until the device tree and control levels are validated.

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
| 16 | `LINUX_RX` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 18 | `LINUX_TX` | `NC` | Leave pins 16/18 unconnected. Optional debug UART uses 51/55 or 54/56 instead. | C-016 |
| 19 | `FAN_PWM` | `NC` | Pin 19 is not used; no fan header. Ethernet LEDs only optionally on pins 15/17. | C-017 |
| 20 | `SPI_WPN` | `CM_EEPROM_WP` | 2-pin jumper to GND, open by default; 10 k pull-up DNP. | C-015 |
| 21 | `VDDEE_LED_GREEN` | `NC` | Leave pin 21 unconnected in Rev A. | C-018 |
| 73 | `SD_VDD_OVERRIDE` | `NC_OR_SD_VDD_OVERRIDE` | Leave pin 73 open; optional 0R to CM_3V3 for Pi 1.8 V SD experiments only (not baseline). | C-011 |
| 76 | `SD_DET` | `SD_DET_VBAT` | 3-pin selector: SD_DET (socket switch to GND, 100 k pull-up to gated CM_3V3), VBAT (CR2032 coin cell 2.5-3.5 V), or OPEN. | C-003 |
| 78 | `GPIOA_VIO` | `CM_VREF` | Connect to CM_3V3 through VREF_SEL 0R (default 3.3 V); optional CM_1V8. Do not connect to carrier 3V3_SYS or ground. | C-004 |
| 92 | `GPIOX_7` | `NC` | Leave pin 92 unconnected. No carrier reset button or supervisor on pin 92 in Rev A. | C-006 |
| 93 | `BOOT_SEL` | `CM_BOOT_N` | DNP momentary pushbutton to GND through 0R; 10 k pull-up DNP. Default open. | C-009 |
| 94 | `SARADC_CH2` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 96 | `SARADC_CH3` | `NC` | Leave pins 94/96 unconnected in the baseline; no USB-C PD, no ADC divider network. Optional unpopulated test pads only with a series 0R DNP. | C-010 |
| 99 | `GLOBAL_EN` | `CM_PWR_KEY_N` | Open-drain N-channel MOSFET or momentary pushbutton to GND only; no external pull-up, no push-pull driver. ESD and 3.3 V gate clamp. Label PWR KEY. | C-008 |
| 100 | `NEXTRST` | `NC` | Leave pin 100 unconnected. No shared reset circuit. | C-007 |
| 102 | `PCIE_CLK_REQ_N` | `PCIE_CLKREQ_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 106 | `PCIE_PWR_EN` | `RADXA_5V_HDMI` | 2-pin jumper from 5V_SYS through 0.5 A fuse/load switch to pin 106. DNP/open by default. | C-005 |
| 109 | `PCIE_RST_N` | `PCIE_PERST_N` | Connect 102 to M.2 CLKREQ# and 109 to M.2 PERST# through 33 ohm series resistors with 3.3 V pull-ups (PERST#) as required; optional unpopulated level-shifter footprints if a module controls… | C-019 |
| 111 | `GPIOX_19` | `USB3_CM5_VBUS_EN` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-014 |
| 128 | `AL_CH_N` | `USB3_CM5_RX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 130 | `AL_CH_P` | `USB3_CM5_RX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 134 | `AR_CH_N` | `USB3_CM5_DP` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 136 | `AR_CH_P` | `USB3_CM5_DM` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 140 | `CSI_CLKB_N` | `USB3_CM5_TX_N` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 142 | `CSI_CLKB_P` | `USB3_CM5_TX_P` | DNP block: USB3-A receptacle, ESD, 0.1 uF AC coupling on TX pairs, 90 ohm differential routing. 111 enables 5V_SYS load switch for VBUS (3.3 V VBUS_EN from CM5). | C-012 |
| 143 | `HDMI1_HPD` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 145 | `HDMI1_SDA` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 146 | `SDIO_CLK` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 147 | `HDMI1_SCL` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 148 | `SDIO_CMD` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 149 | `HDMI1_CEC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 152 | `SDIO_D0` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 154 | `SDIO_D1` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 157 | `PCM_CLK` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 158 | `SDIO_D2` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 159 | `PCM_SYNC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 160 | `SDIO_D3` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 163 | `USBHOST_A_DP` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 164 | `GPIOX_14` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 165 | `USBHOST_A_DM` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 166 | `GPIOX_15` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 167 | `GPIOX_9` | `NC` | Pin 167 is NOT in the carrier ground group. Leave pin 167 unconnected on the carrier; enough other ground pins (50) remain. Verify with Libre before fabricating. | C-002 |
| 169 | `PCM_OUT` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |
| 171 | `NC` | `NC` | No second HDMI, no DSI, no eDP in Rev A. All of these pins stay unconnected. | C-013 |

## Boot, strap and control pins

| Pin | Signal | Boot / strap behavior | Reset / strap state |
|---|---|---|---|
| 20 | `SPI_WPN` | BOOT_7 / SPI_WPN: eMMC D7 and SPI NOR write-protect strap | boot strap; do not load |
| 64 | `SPI_HOLD` | BOOT_3 / SPI_HOLD (via R76 0R): eMMC D3 / NOR hold | boot strap |
| 68 | `SPI_D` | BOOT_4 / SPI_D (via R77 0R): eMMC D4 / NOR data | boot strap |
| 70 | `SPI_Q` | BOOT_5 / SPI_Q (via R78 0R): eMMC D5 / NOR data | boot strap |
| 72 | `SPI_C` | BOOT_6 / SPI_C (via R79 0R): eMMC D6 / NOR data | boot strap |
| 73 | `SD_VDD_OVERRIDE` | SD_VDD_OVERRIDE: SDIO voltage override | verify |
| 75 | `SD_PWR_ON` | BOOT_9 / SD_PWR_ON via Q14: microSD power enable | boot strap / output |
| 76 | `SD_DET` | GPIOX_6 / SD_DET: microSD card detect | verify |
| 78 | `GPIOA_VIO` | GPIO_VREF / GPIOA_VIO: sets voltage of GPIOA bank (1.8/3.3 V; 2.5 V possible) | supply reference |
| 92 | `GPIOX_7` | GPIOX_7 (not RUN_PG); boot/reset behavior per Libre firmware | verify |
| 93 | `BOOT_SEL` | BOOT_5 / BOOT_SEL via R88 4.7K: boot select strap | boot strap |
| 99 | `GLOBAL_EN` | GLOBAL_EN: power enable input | verify |
| 100 | `NEXTRST` | GPIOX_17 / NEXTRST: reset (I2C_EE_M2_SDA alt); active low | verify |
| 109 | `PCIE_RST_N` | BOOT_15 / PCIE_RST_N via Q8: PCIe reset (also boot strap) | boot strap / output |
| 167 | `GPIOX_9` | GPIOX_9 (PCM_IN/SPI): NOT ground; do not bond pin 167 to carrier ground | GPIO; conflicts with Pi/Radxa/SOQuartz GND |

Blank or omitted pins are documented in the full matrix. Reset pulls for ordinary GPIOs are in [`matrix/pin-compatibility-long.csv`](../../matrix/pin-compatibility-long.csv).

## Module caveats

- Vendor pinout is explicitly preliminary and not final.
- Pin 167 is GPIOX_9, not GND; a standard CM4/CM5 carrier grounds it. This carrier leaves pin 167 open.
- Second HDMI not supported; do not connect a display to it (vendor).
- PCM input not supported; USB-A power/USB-A port 0, USB 3, USB-C PD, fan tachometer and RTC coin cell are not supported on the CM5 IO board per vendor.
- On the CM5 IO board the RTC coin cell must be removed before fitting the module.
- GPIO bank voltage is selectable; matrix gives 1.8/3.3 V (VIO) unless the pin is a fixed function.

## Sources

- `libre-pinout-alta` — [Libre Computer Alta Compute Module (AML-A311D-CM) GPIO pinout](https://gpio.hardware.libre.computer/aml-a311d-cm/)
- `libre-hardware-gpio` — [Libre Computer hardware-gpio pinout data](https://github.com/libre-computer-project/hardware-gpio)
- `libre-product-alta` — [Alta Compute Module AML-A311D-CM product page](https://libre.computer/products/aml-a311d-cm/)
- `libre-cm4-compatible` — [Raspberry Pi CM4-compatible compute modules (Alta / Solitude)](https://libre.computer/products/cm4-compatible-compute-modules/)
- `libre-cm4-io-compat` — [Libre Computer Solitude and Alta Compute Module on CM4 IO and CM5 IO (forum hardware notes)](https://hub.libre.computer/t/libre-computer-solitude-compute-module-and-alta-compute-module-on-cm4-io/4868)

See [`docs/REFERENCES.md`](../../docs/REFERENCES.md) for what each source covers.
