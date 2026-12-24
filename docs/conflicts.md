<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Conflict Register

This page documents the hazards behind the 20 curated entries in [`data/conflicts.yaml`](../data/conflicts.yaml), their carrier rules and their sources. The generated [matrix summary](../matrix/summary.md) has the full table; each pin page in [`matrix/by-pin/`](../matrix/by-pin/README.md) shows the per-module view.

Severity: **critical** = plausible module damage or unbootable board; **high** = function failure or strap disturbance; **medium** = profile/configuration trap; **low** = documentation/usability mismatch. `status` is one of `mitigated-by-design`, `verify-hardware`, `profile-option`.

## Critical

### C-001 — Radxa CM3 vs Radxa CM5 third-connector pins 94/96/98

Radxa's own FAQ and hardware-interface warning are unambiguous: do not put a Radxa CM5 on a Radxa CM3 IO board, because the CM3 baseboard feeds 5 V to third-connector pins 94/96/98 (`USB_5V_IN`), while those pins are **GPIO** on the Radxa CM5. The result is module damage.

Rev A includes the third connector as an **optional carrier socket J3**, with these constraints:

- J3 is **DNP by default**. Fit it only with a Radxa CM3 / CM5 / CM5 Lite module that has the mating J1.
- On non-Radxa modules (and when J3 is not fitted), the site stays a no-tall-parts keepout (see [`mechanical.md`](mechanical.md)).
- J3 connects only the 25 common GND pins and the common USB host pins 45/47/51/53/57/59 (optional USB 3.0 Type-A port).
- J3 pins 94/96/98 are left unconnected. Never route 5 V, a pull-up or any carrier net to them.
- The carrier does not reuse Radxa CM3 IO board power wiring.

The full 100-pin comparison is in [`matrix/third-connector-compatibility.md`](../matrix/third-connector-compatibility.md). [Sources: `radxa-cm5-faq`, `radxa-cm5-hardware-interface`, `radxa-cm3-datasheet`, `radxa-cm3-pinout`, `radxa-cm5-pinout`.]

### C-002 — Pin 167 is GND on seven modules, GPIOX_9 on Libre

Raspberry Pi CM4/CM5, Radxa CM3/CM5, ArmSoM CM5 and SOQuartz all tie pin 167 to ground. Libre Computer’s official pin data for Alta and Solitude assigns pin 167 to **GPIOX_9** (alternates include PCM_IN and SPI_A_MISO). A standard CM4/CM5 carrier grounds that pin.

Rev A leaves **pin 167 unconnected**; 50 other ground pins remain bonded. Libre's product page notes that the modules fit CM4/CM5 IO boards “with the exceptions their specifications list”; pin 167 is one such exception. Verify with Libre before fabrication. [Sources: `libre-hardware-gpio`, `libre-pinout-alta`, `libre-pinout-solitude`, `libre-cm4-io-compat`.]

### C-003 — Pin 76 is Pi CM5 RTC battery, not SD card detect

Pin 76 has three meanings across the candidate set:

| Module | Pin 76 |
|---|---|
| Pi CM4 | Reserved — do not connect |
| Pi CM5 | **VBAT** — RTC backup battery 2.5–3.5 V (typ. 3.0 V), constant µA load |
| Radxa CM5 / Lite | NC on the dual interface (SD detect is J1 pin 74) |
| Radxa CM3 | SDMMC0_DET_L — card detect |
| ArmSoM CM5 | SDMMC0_DET_L — card detect |
| Libre Alta / Solitude | SD_DET — card detect |
| SOQuartz | Reserved |

A carrier that grounds pin 76 shorts the RTC battery. Conversely, a CR2032 on a detect input back-feeds the I/O rail and defeats card detect.

![Pin 76 conflict detail in the matrix explorer](images/pin-76-drawer.jpg)

Rev A uses a 3-position selector `SD_DET_VBAT`:

- `VBAT`: CR2032 coin cell to pin 76 — **Pi CM5 only**.
- `SD_DET`: socket switch to ground with a 100 kΩ pull-up to gated `CM_3V3` — Radxa CM3, ArmSoM CM5, Libre Alta/Solitude.
- `OPEN`: Pi CM4, Radxa CM5/Lite, SOQuartz.

Never fit both. The carrier silkscreen and the profile loader enforce the rule. [Sources: `rpi-cm5-datasheet`, `radxa-cm3-pinout`, `armsom-cm5-pinlist`, `libre-cm4-io-compat`.]

### C-005 — Pin 106 is Radxa 5V_HDMI, Pi/Libre PCIE_PWR_EN, ArmSoM USB3 lane

| Module | Pin 106 | Electrical role |
|---|---|---|
| Pi CM4 | Reserved | Do not connect |
| Pi CM5 | PCIE_PWR_EN | 3.3 V output |
| Radxa CM5 / Lite | **5V_HDMI** | 5 V input required when `VCC_SYSIN` < 5 V; may be NC at 5 V `VCC_SYSIN` |
| Radxa CM3 | NC | — |
| ArmSoM CM5 | USB3_OTG0_SSTX2N/D3N | High-speed USB 3 lane |
| Libre Alta / Solitude | PCIE_PWR_EN | VIO output |
| SOQuartz | Reserved | — |

Feeding 5 V to pin 106 on Pi CM5, Libre or ArmSoM is not allowed. Radxa CM5 needs 5 V on pin 106 only when its main rail is below 5 V; in the 4.0 V profile `RADXA_5V_HDMI` must be fitted. At 5.0 V `VCC_SYSIN`, Radxa says the pin can be NC.

Rev A provides a 2-pin jumper `RADXA_5V_HDMI` that is **open by default** and feeds 5 V to pin 106 only when fitted. The ArmSoM and all 5 V-profile installations leave it open. Pin 106 is not connected to the M.2 socket. [Sources: `radxa-cm5-design-note`, `radxa-cm5-pinout`, `rpi-cm5-datasheet`, `armsom-cm5-pinlist`, `libre-hardware-gpio`.]

## High

### C-004 — Pin 78 is GPIO_VREF on eight modules, NC on ArmSoM

Pi CM4/CM5 require `GPIO_VREF` tied to `CM_3V3` (pins 84/86) or `CM_1V8` (pins 88/90); it must not float or be grounded. Pi datasheets state this in both the pin table and the GPIO section. The same pin is `GPIO_VREF` / `VCCIO6` / `GPIOA_VIO` on Radxa, SOQuartz and Libre.

The ArmSoM docs pin-list image (2024-12-12) marks pin 78 as **NC**. The older ArmSoM XLSX had conflicting information (`VRTC` in one column, NC in another). Rev A ties pin 78 only to `CM_3V3` (default) or `CM_1V8` through `VREF_SEL`; it never connects to carrier `3V3_SYS` or ground. Because the pin is NC on ArmSoM, there is no drive contention, but this must be confirmed with a multimeter before relying on it. [Sources: `rpi-cm5-datasheet`, `radxa-cm3-datasheet`, `armsom-cm5-pinlist`, `libre-hardware-gpio`, `pine-soquartz-pinout`.]

### C-006 / C-007 — Pins 92 and 100 mix outputs, resets and boot-time signals

| Pin | Pi CM4 | Pi CM5 | Radxa CM5 | Radxa CM3 | ArmSoM | Libre | SOQuartz |
|---|---|---|---|---|---|---|---|
| 92 | RUN_PG (output) | PWR_Button (input, pull-up 5 V) | RESET_L | PMIC_SLEEP_H | RESET_L | GPIOX_7 | RESETn |
| 100 | nEXTRST (output) | CAM_GPIO1 (pulled up, low during boot to emulate nRESET) | SPI0_MISO_M1 | PMIC_RESET_KEY | PCIE1_PWR_EN | GPIOX_17 / NEXTRST | nEXTRST (“raise ≥1 s after RUN_PG”) |

No single reset or button circuit works on both. A pushbutton on pin 92 fights CM4’s `RUN_PG` output and can hold Radxa CM3 in sleep. A circuit driving pin 100 can corrupt camera boot signaling, SPI MISO, or PCIe1 power enable. Rev A leaves **both pins unconnected** and uses pin 99 only for power-key events. Reset is done by removing power or module-specific recovery methods. [Sources: see `data/conflicts.yaml` C-006, C-007.]

### C-008 / C-009 / C-015 — Power key, boot strap and EEPROM write protect

- **Pin 99** is `GLOBAL_EN` (CM4/Libre), `PMIC_Enable` (CM5, pulled up 100 kΩ to 5 V), `PWRON_L`/`PWRON_KEY`/`PMIC_PWRON` (Radxa, ArmSoM, SOQuartz). All are inputs with internal pull-ups. Rev A uses only an open-drain NFET/pushbutton to GND; no external pull-up, no push-pull driver.
- **Pin 93** is `nRPIBOOT` on Pi (low within 2 ms of 5 V rise for USB boot), but `SARADC_VIN0_BOOT` / recovery key on Radxa CM5, ArmSoM and Radxa CM3 V1.32, a boot-select strap on Libre, and `eMMC_CLKOUT` on SOQuartz. `BOOT_RECOVERY` is DNP/open and documented for Pi only.
- **Pin 20** is `EEPROM_nWP` on Pi, Radxa CM3 and ArmSoM, `HP_INT` on Radxa CM5/Lite, `BOOT_7/SPI_WPN` on Libre, and `FLASH_WPn` on SOQuartz. `EEPROM_WP` is a DNP jumper to GND, fitted only for Pi or Radxa CM3 when write protection is wanted.

### C-010 — Pins 94/96 are analog DAC, USB-C CC, or SARADC

CM4 exposes PMIC analog inputs `AnalogIP1/0` (video DAC / USB-C CC use). CM5 exposes **CC1/CC2** for USB-C PD 5 V/5 A negotiation. Radxa CM5 has 94 NC and 96 `SARADC_VIN4`; ArmSoM has `ADC_VIN4_3V3` / `ADC_VIN5_3V3`; Libre and SOQuartz have SARADC channels; Radxa CM3 has both NC. No baseline connection is safe for all of them, so both pins stay unconnected. The carrier uses a 12 V DC input, not USB-C PD. [Sources: `rpi-cm4-datasheet`, `rpi-cm5-datasheet`, `radxa-cm5-pinout`, `armsom-cm5-pinlist`, `libre-hardware-gpio`, `pine-soquartz-pinout`.]

### C-011 — Pin 73 is SD voltage override, flash I/O power or NC

`SD_VDD_OVERRIDE` on Pi/Libre is an input; tying it to 3.3 V forces 1.8 V SD signalling. On Radxa CM5/Lite pin 73 is `VCCIO_FLASH` (an output), on SOQuartz it is `VCC3V3_SD` (a 3.3 V output), and on Radxa CM3/ArmSoM it is NC. Rev A leaves pin 73 open. The optional 0 Ω link to `CM_3V3` is only for deliberate Pi 1.8 V SD experiments and is not part of the baseline. [Sources: `rpi-cm5-datasheet`, `radxa-cm5-pinout`, `pine-soquartz-pinout`, `libre-cm4-io-compat`.]

### C-012 / C-014 — USB 3.0 and pin 111

Pi CM5 exposes USB 3 port 0 on pins 128/130 (RX), 134/136 (USB2 D±), 140/142 (TX). On every other module those pins are CSI lanes, analog audio channels (Libre Alta/Solitude on 128/130/134/136) or NC. Port 1 on CM5 additionally uses pins 157/159/163/165/169/171, which are DSI0 on CM4/Radxa and PCIe1/USB3 on ArmSoM. Pin 111 is `VBUS_EN` (3.3 V output) only on CM5; it is `VDAC_COMP` on CM4, `PCIE0_WAKEn_M0` on ArmSoM, `GPIOX_19/CVBS` on Libre and NC on Radxa/SOQuartz.

Rev A supports USB 3.0 only as a **DNP, Pi CM5-only** USB-A port on port 0 (pins 111, 128, 130, 134, 136, 140, 142). All 0 Ω links are open by default. There is no USB 3 baseline and no CM5 port 1. [Sources: `rpi-cm5-datasheet`, `libre-hardware-gpio`, `radxa-cm5-pinout`, `armsom-cm5-pinlist`, `pine-soquartz-pinout`.]

### C-013 — Pins 143–166 are not a portable second display

| Pins | Pi CM4 / CM5 | Radxa CM5 / Lite | Radxa CM3 | ArmSoM | Libre | SOQuartz |
|---|---|---|---|---|---|---|
| 143–149, 152–166 | HDMI1 (and DSI0 on CM4; USB 3 port 1 on CM5 for 157/159/163/165/169/171) | DSI0 on 157–171; HDMI0 sideband on 145/147; rest NC | MIPI DSI0 / LVDS | USB3, Type-C AUX, PCIe1, HDMI sideband | SDIO, PCM, USB2 host, HDMI1 | eDP TX / AUX / SCL / SDA |

No single second-display connector can be populated without loading at least four modules' unrelated signals. Rev A has **one HDMI port only** and no DSI/eDP. [Sources: `rpi-cm5-datasheet`, `libre-cm4-io-compat`, `radxa-cm5-pinout`, `pine-soquartz-pinout`, `armsom-cm5-pinlist`.]

### C-019 — PCIe control signals may be 1.8 V on Radxa CM5 and Libre

The PCIe data/clock pins 110/112/116/118/122/124 are consistent across all nine modules, and pins 102/109 are `CLKREQ#`/`PERST#` on all of them. But the control-voltage domain is not documented as 3.3 V for Radxa CM5 (which has mixed 1.8 V/3.3 V GPIO banks) or Libre (selectable VIO banks). M.2 defines 3.3 V control levels. Radxa CM5’s design note only warns that GPIO has two voltage types and to check the schematic; Libre’s pin data gives the bank domain, not a fixed 3.3 V.

Rev A routes 102/109 through 33 Ω series resistors with **DNP level-shifter footprints**. NVMe is `verify` for Radxa CM5/Lite, Radxa CM3, ArmSoM and Libre until the pin voltages are measured and, if necessary, a level shifter is populated. Pi CM4/CM5 and SOQuartz are explicitly 3.3 V. [Sources: `radxa-cm5-design-note`, `libre-hardware-gpio`, `libre-cm4-io-compat`, `pine-soquartz-pinout`.]

## Medium

- **C-016 — pins 16/18:** CM4 `Ethernet_SYNC_IN/OUT`; CM5 `Fan_Tacho` on 16 and `SYNC_OUT` on 18; ArmSoM `USB2_HOST1_DP/DM`; Libre `LINUX_RX/TX` debug UART; Radxa CM5/Lite and SOQuartz NC; Radxa CM3 NC. No baseline connection. Debug UART, if fitted, is DNP on 51/55 or 54/56, not 16/18.
- **C-017 — pin 19:** `Ethernet_nLED1` (CM4), `Fan_PWM` (CM5), PHY LED0 (Radxa CM3/CM5, SOQuartz), PWM/GPIO (ArmSoM, Libre). Not used; no fan header.
- **C-018 — pin 21:** activity LED (Pi, Radxa CM3), `PWM15_M1` (Radxa CM5/Lite), `LED_GREEN_EN/UART4_TX/I2C6_SCL` (ArmSoM; v1.2 defect fixed in v1.3), `VDDEE_LED_GREEN` (Libre), `DIY_LED` (SOQuartz). Left open.
- **C-020 — ArmSoM pin-list revision:** the 2024-04-22 XLSX and the 2024-12-12 docs image disagree. The matrix follows the newer image. The pins that directly affect the carrier contract are 76 (SD detect vs NC), 78 (NC), 94/96 (ADC 3.3 V) and 100 (PCIE1_PWR_EN). Continuity-check a physical ArmSoM CM5.

## What the automatic checker adds

For pins without a curated entry, `tools/build_matrix.py` computes a divergence level from the nine `kind` values. Any pin where any module exposes a power, ground, output-rail or reference kind that differs from another module must be covered by a curated conflict or validation fails. The current safety-net check covers pins 73, 76, 78, 94, 96, 106, 167 and the Radxa third-connector warning. If a future module introduces a new mismatch, `build_matrix.py --check` fails until a conflict and carrier rule are written.
