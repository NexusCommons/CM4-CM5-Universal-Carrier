# Module Support Matrix

Generated from `software/profiles/*.json` and `data/modules.yaml`. `yes` = wired on Rev A; `optional` = requires a DNP/assembly option; `verify` = bench-verify before claiming; `lite_only` = only on the Lite (no-eMMC) SKU; `no` = not supported.

| Module | SoC | NPU | Rail | `eth0` | `hdmi0` | `usb2_host` | `usb2_device` | `usb3_host` | `sd` | `nvme` | `hdmi1` | `dsi` | `gpio_header` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [Pi CM4](module-cards/raspberry-pi-cm4.md) | BCM2711 | — | 5v0 | yes | yes | yes | optional | no | lite_only | yes | no | no | no |
| [Pi CM5](module-cards/raspberry-pi-cm5.md) | BCM2712 | — | 5v0 | yes | yes | yes | optional | optional | lite_only | yes | no | no | no |
| [Radxa CM5](module-cards/radxa-cm5.md) | RK3588S2 | 6 TOPS (INT8) | 4v0 | yes | yes | yes | optional | optional | no | verify | no | no | no |
| [Radxa CM5 Lite](module-cards/radxa-cm5-lite.md) | RK3582 | 5 TOPS (INT8) | 4v0 | yes | yes | yes | optional | optional | no | verify | no | no | no |
| [Radxa CM3](module-cards/radxa-cm3.md) | RK3566 | 0.8 TOPS (vendor also lists 1 TOPS for some variants) | 5v0 | yes | yes | yes | optional | optional | yes | verify | no | no | no |
| [ArmSoM CM5](module-cards/armsom-cm5.md) | RK3576 | 6 TOPS (INT8) | 4v0 | yes | yes | yes | optional | no | yes | verify | no | no | no |
| [Libre Alta](module-cards/libre-alta.md) | Amlogic A311D | 5 TOPS | 5v0 | yes | yes | yes | optional | no | yes | verify | no | no | no |
| [Libre Solitude](module-cards/libre-solitude.md) | Amlogic S905D3 | 1.2 TOPS | 5v0 | yes | yes | yes | optional | no | yes | verify | no | no | no |
| [SOQuartz](module-cards/pine64-soquartz.md) | RK3566 | 0.8 TOPS | 5v0 | yes | yes | yes | optional | no | yes | yes | no | no | no |

Full per-feature status (including `eth_leds`, `debug_uart`, `aux_i2c`, `boot_recovery`, `eeprom_wp`, `csi`, `edp`, `fan`, `usb_pd`, `analog_audio`) is in [`support-matrix.csv`](support-matrix.csv).
