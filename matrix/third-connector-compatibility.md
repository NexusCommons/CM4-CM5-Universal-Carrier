# Optional Third Connector (Radxa J1 → Carrier J3)

Generated from `data/third-connector/radxa-cm3-j1.csv` and `radxa-cm5-j1.csv` and the `third_connector` section of `data/carrier-contract.yaml`.

**J3 is optional and DNP by default.** Populate it only with a Radxa CM3 / CM5 / CM5 Lite module that has the mating J1 connector. On modules without J1, J3 must remain unpopulated. Only common GND pins and the common USB host pins are used; pins 94/96/98 are left unconnected and must never see 5 V.

| Class | Pins | Meaning |
|---|---|---|
| shared GND | 25 | Bonded to carrier GND; same on both modules |
| shared USB host | 6 | Optional J3 USB 3.0/USB 2.0 host port |
| never 5 V | 3 | CM3 USB_5V_IN, CM5 GPIO; J3 leaves unconnected |
| both NC | 2 | Unconnected |
| divergent / other | 64 | Unconnected |

| Pin | CM3 J1 signal | CM5 J1 signal | Class | J3 net / rule |
---:|---|---|---|---|
| 1 | `GND` | `GND` | shared_gnd | J3 GND |
| 2 | `GND` | `GND` | shared_gnd | J3 GND |
| 3 | `MIPI_DSI_TX0_D2N/LVDS_TX0_D2N` | `TYPEC0_SBU1` | divergent | NC in Rev A |
| 4 | `GPIO3_A1` | `GPIO3_C0` | divergent | NC in Rev A |
| 5 | `MIPI_DSI_TX0_D2P/LVDS_TX0_D2P` | `TYPEC0_SBU2` | divergent | NC in Rev A |
| 6 | `GPIO3_B4` | `GPIO3_B7` | divergent | NC in Rev A |
| 7 | `GND` | `GND` | shared_gnd | J3 GND |
| 8 | `GPIO3_C1` | `TYPEC0_SBU1_DC` | divergent | NC in Rev A |
| 9 | `MIPI_DSI_TX0_D3N/LVDS_TX0_D3N` | `TYPEC0_SSRX1P` | divergent | NC in Rev A |
| 10 | `GPIO3_C2` | `GPIO1_B6_CAM2_CLK` | divergent | NC in Rev A |
| 11 | `MIPI_DSI_TX0_D3P/LVDS_TX0_D3P` | `TYPEC0_SSRX1N` | divergent | NC in Rev A |
| 12 | `GPIO3_C3` | `GPIO1_B7` | divergent | NC in Rev A |
| 13 | `GND` | `GND` | shared_gnd | J3 GND |
| 14 | `SARADC_IN3` | `TYPEC0_SBU2_DC` | divergent | NC in Rev A |
| 15 | `EDP_TX_D0P` | `TYPEC0_SSTX1P` | divergent | NC in Rev A |
| 16 | `NC` | `NC` | both_nc | NC |
| 17 | `EDP_TX_D0N` | `TYPEC0_SSTX1N` | divergent | NC in Rev A |
| 18 | `GPIO_D5` | `PWM11_M3` | divergent | NC in Rev A |
| 19 | `GND` | `GND` | shared_gnd | J3 GND |
| 20 | `GPIO_D6` | `GPIO1_C1` | divergent | NC in Rev A |
| 21 | `EDP_TX_D1P` | `TYPEC0_SSRX2P` | divergent | NC in Rev A |
| 22 | `GND` | `GND` | shared_gnd | J3 GND |
| 23 | `EDP_TX_D1N` | `TYPEC0_SSRX2N` | divergent | NC in Rev A |
| 24 | `GPIO2_C6` | `WIFI_PWR_EN` | divergent | NC in Rev A |
| 25 | `GND` | `GND` | shared_gnd | J3 GND |
| 26 | `NC` | `SARADC_VIN1_KEY/RECOVERY` | divergent | NC in Rev A |
| 27 | `EDP_TX_D2P` | `TYPEC0_SSTX2P` | divergent | NC in Rev A |
| 28 | `SARADC_VIN1_HW_ID` | `SARADC_VIN2_DC` | divergent | NC in Rev A |
| 29 | `EDP_TX_D2N` | `TYPEC0_SSTX2N` | divergent | NC in Rev A |
| 30 | `SARADC_VIN2_HP_HOOK` | `SARADC_VIN3_HP_HOOK` | divergent | NC in Rev A |
| 31 | `GND` | `GND` | shared_gnd | J3 GND |
| 32 | `GND` | `GND` | shared_gnd | J3 GND |
| 33 | `EDP_TX_D3P` | `NC` | divergent | NC in Rev A |
| 34 | `PCIE_PWREN_H` | `LCD_PWREN_H` | divergent | NC in Rev A |
| 35 | `EDP_TX_D3N` | `NC` | divergent | NC in Rev A |
| 36 | `HP_DET_L` | `HP_DET_L` | same | NC in Rev A |
| 37 | `GND` | `GND` | shared_gnd | J3 GND |
| 38 | `PDM_SDI2_M0_ADC` | `GPIO4_A4` | divergent | NC in Rev A |
| 39 | `EDP_TX_AUXP` | `PCIE20_2_REFCLKP` | divergent | NC in Rev A |
| 40 | `PDM_CLK1_M0` | `GPIO4_A5` | divergent | NC in Rev A |
| 41 | `EDP_TX_AUXN` | `PCIE20_2_REFCLKN` | divergent | NC in Rev A |
| 42 | `GND` | `GND` | shared_gnd | J3 GND |
| 43 | `GND` | `GND` | shared_gnd | J3 GND |
| 44 | `I2C3_SCL_ACODEC` | `GPIO1_D0` | divergent | NC in Rev A |
| 45 | `USB3_HOST1_DP` | `USB20_HOST1_DP` | shared_usb_host | J3 optional USB3-A: J3_USB_DP |
| 46 | `I2C3_SDA_ACODEC` | `GPIO1_D1` | divergent | NC in Rev A |
| 47 | `USB3_HOST1_DM` | `USB20_HOST1_DM` | shared_usb_host | J3 optional USB3-A: J3_USB_DM |
| 48 | `GND` | `GND` | shared_gnd | J3 GND |
| 49 | `GND` | `GND` | shared_gnd | J3 GND |
| 50 | `HPL_OUT` | `NC` | divergent | NC in Rev A |
| 51 | `USB3_HOST1_SSTXP` | `USB30_2_SSTXP` | shared_usb_host | J3 optional USB3-A: J3_USB3_SSTX_P |
| 52 | `HP_SNS` | `NC` | divergent | NC in Rev A |
| 53 | `USB3_HOST1_SSTXN` | `USB30_2_SSTXN` | shared_usb_host | J3 optional USB3-A: J3_USB3_SSTX_N |
| 54 | `HPR_OUT` | `NC` | divergent | NC in Rev A |
| 55 | `GND` | `GND` | shared_gnd | J3 GND |
| 56 | `GND` | `GND` | shared_gnd | J3 GND |
| 57 | `USB3_HOST1_SSRXP` | `USB30_2_SSRXP` | shared_usb_host | J3 optional USB3-A: J3_USB3_SSRX_P |
| 58 | `SPKN_OUT` | `NC` | divergent | NC in Rev A |
| 59 | `USB3_HOST1_SSRXN` | `USB30_2_SSRXN` | shared_usb_host | J3 optional USB3-A: J3_USB3_SSRX_N |
| 60 | `SPKP_OUT` | `NC` | divergent | NC in Rev A |
| 61 | `GND` | `GND` | shared_gnd | J3 GND |
| 62 | `GND` | `GND` | shared_gnd | J3 GND |
| 63 | `USB2_HOST2_DP` | `USB20_HOST0_DP` | divergent | NC in Rev A |
| 64 | `MIC1_IN` | `NC` | divergent | NC in Rev A |
| 65 | `USB2_HOST2_DM` | `USB20_HOST0_DM` | divergent | NC in Rev A |
| 66 | `MIC2_IN` | `NC` | divergent | NC in Rev A |
| 67 | `GND` | `GND` | shared_gnd | J3 GND |
| 68 | `GND` | `GND` | shared_gnd | J3 GND |
| 69 | `USB2_HOST3_DP` | `I2C6_SDA_M3` | divergent | NC in Rev A |
| 70 | `SPDIF_TX_M2` | `NC` | divergent | NC in Rev A |
| 71 | `USB2_HOST3_DM` | `I2C6_SCL_M3` | divergent | NC in Rev A |
| 72 | `GND` | `GND` | shared_gnd | J3 GND |
| 73 | `GND` | `GND` | shared_gnd | J3 GND |
| 74 | `WIFI_PWREN` | `SDMMC_DET_L` | divergent | NC in Rev A |
| 75 | `PDM_CLK0_M1` | `GPIO1_C6_S` | divergent | NC in Rev A |
| 76 | `GND` | `GND` | shared_gnd | J3 GND |
| 77 | `PDM_SDIO_M1` | `GPIO1_D5_S` | divergent | NC in Rev A |
| 78 | `VCC_BAT-` | `NC` | divergent | NC in Rev A |
| 79 | `PDM_CLK1_M1` | `GPIO1_C4_S` | divergent | NC in Rev A |
| 80 | `VCC_BAT-` | `NC` | divergent | NC in Rev A |
| 81 | `PDM_SDI1_M1` | `RTC_INT_L` | divergent | NC in Rev A |
| 82 | `VCC_BAT-` | `NC` | divergent | NC in Rev A |
| 83 | `PDM_SDI2_M1` | `GPIO1_D2` | divergent | NC in Rev A |
| 84 | `VCC_BAT+` | `NC` | divergent | NC in Rev A |
| 85 | `PDM_SDI3_M1` | `BT_HOST_WAKE` | divergent | NC in Rev A |
| 86 | `VCC_BAT+` | `NC` | divergent | NC in Rev A |
| 87 | `GPIO_B3` | `GPIO4_A7` | divergent | NC in Rev A |
| 88 | `VCC_BAT+` | `NC` | divergent | NC in Rev A |
| 89 | `GPIO_B4` | `GPIO4_A6` | divergent | NC in Rev A |
| 90 | `TS` | `NC` | divergent | NC in Rev A |
| 91 | `NC` | `NC` | both_nc | NC |
| 92 | `N17778843` | `VCC_3V3_S3` | divergent | NC in Rev A |
| 93 | `GPIO_C1` | `GPIO0_C2` | divergent | NC in Rev A |
| 94 | `USB_5V_IN` | `GPIO0_D3` | never_5v | J3 NC - NEVER 5V (USB_5V_IN on CM3, GPIO on CM5) |
| 95 | `GPIO_C4` | `TYPEC5V_PWREN_H` | divergent | NC in Rev A |
| 96 | `USB_5V_IN` | `CC_INT0_L` | never_5v | J3 NC - NEVER 5V (USB_5V_IN on CM3, GPIO on CM5) |
| 97 | `USB_OTG0_VBUSDET` | `TYPEC0_OTG_VBUSDET` | divergent | NC in Rev A |
| 98 | `USB_5V_IN` | `BT_REG_ON_H` | never_5v | J3 NC - NEVER 5V (USB_5V_IN on CM3, GPIO on CM5) |
| 99 | `GND` | `GND` | shared_gnd | J3 GND |
| 100 | `GND` | `GND` | shared_gnd | J3 GND |

J3 USB port pins: 45 D+, 47 D−, 51/53 SuperSpeed TX P/N, 57/59 SuperSpeed RX P/N. VBUS comes from `5V_SYS` through a 1.5 A current-limited switch with a manual enable jumper. 100 nF AC coupling on TX pairs, 90 Ω differential routing, ESD at the USB-A connector.
