<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Power Architecture and Budget

The universal carrier must power nine modules whose ideal input voltage is not the same. Raspberry Pi CM4/CM5 require 4.75–5.25 V. Radxa CM5 and ArmSoM CM5 recommend 4.0 V, with ArmSoM warning that 5 V is the top of the range rather than a design target. Radxa CM3, Libre Alta/Solitude and SOQuartz run from 5 V. The carrier therefore has a **selectable module rail** and keeps every other rail independent of the module's internal regulators.

## 1. Module power requirements

| Module | Module rail pins | Pin name | Vendor voltage | Typical / test current | Carrier budget | Profile | Source |
|---|---|---|---|---|---|---|---|
| Pi CM4 | 77, 79, 81, 83, 85, 87 | +5V | 4.75–5.25 V | 1.4 A operating, 0.4 A idle; 2 A test load | 3.0 A | 5V0 | `rpi-cm4-datasheet` |
| Pi CM5 | 77, 79, 81, 83, 85, 87 | 5V | 4.75–5.25 V | 0.9 A operating, 0.4 A idle; 2 A test load | 3.0 A | 5V0 | `rpi-cm5-datasheet` |
| Radxa CM5 / Lite | 77, 79, 81, 83, 85, 87 | VCC_SYSIN | 3.6–5.2 V; **4.0 V recommended** | 2 A typical; vendor recommends 4 V / 3 A supply | 3.0 A | 4V0 (5V0 allowed) | `radxa-cm5-design-note`, `radxa-cm5-pinout` |
| Radxa CM3 | 77, 79, 81, 83, 85, 87 | +5V_INPUT | 3.8–5.2 V (5.0 V nom.) | 3 A max | 3.0 A | 5V0 | `radxa-cm3-datasheet` |
| ArmSoM CM5 | 77, 79, 81, 83, 85, 87 | VCC5V0_SYS_S5 | 4.0 V recommended; 5.5 V ceiling | 1.04 A CPU stress measured; **3 A peak** | 3.0 A | 4V0 | `armsom-cm5-docs` |
| Libre Alta | 77, 79, 81, 83, 85, 87 | 5V_IN | 5.0 V | not published in reviewed pinout | 3.0 A | 5V0 | `libre-pinout-alta` |
| Libre Solitude | 77, 79, 81, 83, 85, 87 | 5V_IN | 5.0 V | not published in reviewed pinout | 3.0 A | 5V0 | `libre-pinout-solitude` |
| SOQuartz | 77, 79, 81, 83, 85, 87 | VBUS | 5.0 V | BLADE baseboard input 5 V / 3 A | 3.0 A | 5V0 | `pine-soquartz-blade` |

“Carrier budget” is the rail-sizing allocation, not a vendor maximum. Where the vendor publishes no module peak, 3.0 A is a conservative allocation based on the other modules and the SOQuartz BLADE 3 A supply.

### Module reference outputs

| Output | Pins | Vendor limit / note | Carrier use |
|---|---|---|---|
| `CM_3V3` | 84, 86 | Pi: 600 mA total, 300 mA per pin; Radxa CM3: 200 mA; others not stated | Pin 78 reference source (through `VREF_SEL`), high-impedance power-good sense. **No carrier load.** |
| `CM_1V8` | 88, 90 | Pi: 600 mA total; Radxa CM3: 200 mA | Optional 1.8 V reference only. **No carrier load.** |
| `GPIO_VREF` / reference | 78 | Input; Pi requires 3.3 V or 1.8 V before boot; ArmSoM NC | `VREF_SEL` links to CM_3V3 (default) or CM_1V8. Never carrier 3.3 V, never ground. |

## 2. Carrier power tree

```text
12 V DC input (9-24 V, 2.1 x 5.5 mm, centre positive)
  └─ reverse-polarity FET → eFuse / fuse → TVS → bulk
       ├─ Buck A: VSYS_CM  4.0 V or 5.0 V, 4 A continuous / 6 A peak  ──► pins 77/79/81/83/85/87
       ├─ Buck B: 5V_SYS   5.0 V / 3 A  ──► USB2 VBUS, USB3_CM5 VBUS, HDMI +5 V, aux
       └─ Buck C: 3V3_SYS  3.3 V / 4 A  ──► M.2 3.3 V (3 A switch), microSD VDD switch,
                                            ESD arrays, level shifters, pull-ups, LEDs
```

### Input

- **Connector:** 2.1 × 5.5 mm barrel, centre positive, rated at least 5 A.
- **Range:** 9–24 V nominal; 12 V recommended.
- **Adapter:** 12 V / 4 A (48 W) minimum, 12 V / 5 A preferred. The worst-case load (module peak 3 A at 5 V = 15 W, plus NVMe ~8 W, plus USB/HDMI ~10 W, plus conversion losses) lands around 35–40 W; 48 W gives margin for transients and a 90% efficient design.
- **Protection:** reverse-polarity P/N MOSFET, resettable eFuse or fuse, bidirectional TVS, input bulk capacitors. Do not rely on the barrel jack alone.

### Module rail `VSYS_CM`

- Dedicated buck converter from VIN, not cascaded from `5V_SYS`. This keeps USB load transients out of the module rail and avoids a 5 A input demand on the 5 V converter.
- **Output:** 4.0 V or 5.0 V, selected by a break-before-make 3-position switch `OFF / 5V0 / 4V0`. Use a 0.5% feedback divider or a 2-channel regulator with separate set resistors; verify no intermediate voltage overshoot during switching.
- **Current:** 4 A continuous, 6 A peak, inductor saturation at least 8 A. Every module’s documented peak is ≤3 A, so this gives at least 33% headroom. The Pi docs use a 2 A load test; Radxa recommends a 3 A supply; ArmSoM specifies a 3 A peak.
- **Decoupling:** 22 µF + 100 nF per power pin at the socket (six places) plus 2 × 470 µF polymer bulk near the connectors. Keep loop inductance low; the 100-pin connector pins are the only path.
- **Discharge:** bleeder/active discharge on `VSYS_CM` so that changing profile cannot leave a stale charge. The selector is changed only with input power removed and the module unplugged.

### 5 V rail `5V_SYS`

- 5.0 V / 3 A buck from VIN.
- Loads: USB 2 host VBUS (1.5 A current limit), optional CM5 USB 3 VBUS (1.5 A current limit), HDMI +5 V (500 mA fuse/switch), auxiliary headers. USB host and USB3 VBUS switches are interlocked/gated so they cannot draw more than the 3 A budget simultaneously.

### 3.3 V rail `3V3_SYS`

- 3.3 V / 4 A buck from VIN.
- Loads: M.2 NVMe 3.3 V through a 3 A load switch (2242/2280 cards; 100 µF + 10 µF at socket), microSD VDD through a 0.5 A load switch (100 µF + 10 µF), carrier ESD/level shifters/pull-ups/LEDs.
- Never short `3V3_SYS` to module output pins 84/86 (`CM_3V3`) or 88/90 (`CM_1V8`).

## 3. Power sequencing and back-feed prevention

Power-good chain:

1. `VIN` valid → all three bucks soft-start. `VSYS_CM`, `5V_SYS`, `3V3_SYS` rise; `VSYS_CM` must not lag in a way that lets carrier I/O drive the module.
2. No carrier-side signal may drive or pull up a module pin before `VSYS_CM` is valid. In particular, no pull-ups to `3V3_SYS` on module-connected nets that are not load-switched.
3. Module runs its internal sequence and releases `CM_3V3` (pins 84/86). Carrier senses `CM_3V3` with a high-impedance divider/comparator.
4. `CM_3V3_VALID` AND `3V3_SYS_PG` enables:
   - M.2 3.3 V load switch (does not depend on pin 106),
   - microSD VDD load switch in series with pin 75 (`SD_PWR_ON`),
   - USB2 host VBUS load switch,
   - optional USB3 VBUS load switch (also requires pin 111 `USB3_CM5_VBUS_EN` from the module),
   - HDMI DDC pull-up rail.
5. `VREF_SEL` feeds pin 78 from `CM_3V3` (default) or `CM_1V8`. Because the selector only connects to module outputs, pin 78 is never driven by carrier `3V3_SYS`.

Power-down is the reverse: carrier load switches off when `CM_3V3` drops or input fails. A TVS/clamp on each switch output prevents inductive kick from cables.

### Why gate on `CM_3V3` and not on `VSYS_CM` alone?

`VSYS_CM` being valid does not mean the module has finished its own internal power-up. Pi CM4/CM5 explicitly require no pin to be powered before the 5 V rail and sequence 3.3 V before 1.8 V. Using the module's own 3.3 V output as the “module is alive” indicator is simple, vendor-agnostic and avoids a carrier-side timer that would be wrong for at least one module. The sense input must not load the module output: use a MOSFET gate or comparator input, not a relay or LED.

## 4. Profile controls and their power implications

| Setting | 5V0 modules | Radxa CM5 / Lite (4V0) | ArmSoM CM5 (4V0) | Why |
|---|---|---|---|---|
| `VSEL` | 5V0 | 4V0 | 4V0 | Pi requires ≥4.75 V; Radxa/ArmSoM recommend 4.0 V |
| `RADXA_5V_HDMI` (pin 106) | Open | **Fitted** | **Open** | Radxa needs 5 V on pin 106 when VCC_SYSIN <5 V; pin 106 is a USB3 lane on ArmSoM and a 3.3 V output on Pi CM5/Libre |
| `SD_DET_VBAT` (pin 76) | Pi CM4 open, Libre SD_DET | Open | SD_DET | Pin 76 is VBAT only on Pi CM5; SD detect on Radxa CM3, ArmSoM, Libre |
| `VREF_SEL` (pin 78) | CM_3V3 (3.3 V) | CM_3V3 | CM_3V3 (pin 78 is NC on ArmSoM) | Baseline peripherals assume 3.3 V I/O |
| `BOOT_RECOVERY` (pin 93) | Pi only | Open | Open | Pi nRPIBOOT vs SARADC boot keys / boot straps |
| `EEPROM_WP` (pin 20) | Pi/Radxa CM3 optional | Open | Open | HP_INT on Radxa CM5; boot strap on Libre/SOQuartz |
| `USB3_CM5` | Not populated (Pi CM5 may populate) | Not populated | Not populated | Pins 128–142 are CSI/audio/NC elsewhere |

The install guide must make the Radxa/ArmSoM 4.0 V profile unmistakable: a silkscreen table on the carrier bottom plus a printed card. The `RADXA_5V_HDMI` jumper must sit next to pin 106's label and be open by default.

## 5. Current budget worksheet

| Load | Rail | Budget | Basis |
|---|---|---:|---|
| Module (worst case) | VSYS_CM | 3.0 A peak | Pi 2 A test, Radxa 3 A supply recommendation, ArmSoM 3 A peak |
| Module rail design | VSYS_CM | 4.0 A continuous / 6.0 A peak | ≥33% headroom over highest documented peak |
| M.2 NVMe | 3V3_SYS | 2.0–2.5 A peak | M.2 M-key slot capability; 3 A switch |
| microSD | 3V3_SYS → SD VDD | 0.5 A | 0.5 A load switch, 100 µF |
| USB 2 host VBUS | 5V_SYS | 1.5 A | Current-limited switch |
| Optional CM5 USB 3 VBUS | 5V_SYS | 1.5 A | Current-limited switch; not simultaneous with full USB2 load beyond 3 A rail |
| HDMI +5 V, LEDs, logic | 5V_SYS / 3V3_SYS | <0.5 A | Fuse/switch, ESD, pull-ups |
| Carrier 3.3 V design | 3V3_SYS | 4.0 A | NVMe peak + SD + logic margin |

At 12 V input, 4 A adapter = 48 W; estimated worst-case draw before losses is 15 W (module) + 8.25 W (NVMe at 2.5 A × 3.3 V) + 7.5 W (USB) + ~1.5 W (HDMI/logic) ≈ 32 W. With 85–90% conversion efficiency this is ~36–38 W, leaving margin under 48 W. If both USB ports are loaded at 1.5 A and NVMe peaks simultaneously, use a 5 A adapter.

## 6. Module-specific power and sequencing notes

- **Raspberry Pi CM4:** single +5 V; monotonic rise to 4.75 V; no pin powered before +5 V. `GLOBAL_EN` has an internal RC delay and rises after +5 V. `nRPIBOOT` must be low within 2 ms of +5 V rise for USB boot. 3.3 V output rises before 1.8 V; `RUN_PG` ≥10 ms after 1.8 V; `nEXTRST` ≥1 s after `RUN_PG`. Deep shutdown is ~15 µA with `GLOBAL_EN` low.
- **Raspberry Pi CM5:** regulated 5 V; no pin powered before 5 V; `PMIC_EN` rises after 5 V; 3.3 V then 1.8 V ≥1 ms later. `GPIO_VREF` must not float or be grounded. Pin 94/96 CC1/CC2 are not used because the carrier has a 12 V input, not USB-C PD.
- **Radxa CM5 / CM5 Lite:** `VCC_SYSIN` 3.6–5.2 V, 4.0 V recommended. 5 V is allowed but can reduce efficiency and cause audible DC-DC noise. If `VCC_SYSIN` is below 5 V, pin 106 `5V_HDMI` must be supplied with 5 V; at 5 V it may be NC. The optional J3 socket uses this module's GND pins and the optional USB 3.0 port on J1 45/47/51/53/57/59, but **J1-74 SD detect is not routed**, so **microSD boot is not supported on Radxa CM5 in Rev A** (eMMC boot and NVMe are unaffected).
- **Radxa CM3:** +5V_INPUT 3.8–5.2 V, 3 A. Do not power `USB_5V_IN` (J1 pins 94/96/98) at the same time as +5V_INPUT. The optional carrier J3 never connects those pins to power. Outputs +3V3/+1V8 are limited to 200 mA each.
- **Optional J3 third socket (all Radxa modules):** J3 has no power input pins connected. Its optional USB 3.0 Type-A port takes VBUS from `5V_SYS` through a 1.5 A current-limited switch with a manual `J3_USB_VBUS` enable jumper, gated by `CM_3V3_VALID`. J3 pins 94/96/98 are unconnected and must never see 5 V.
- **ArmSoM CM5:** 4.0 V recommended, 5.5 V ceiling, 3 A peak input current. Use the 4.0 V profile with `RADXA_5V_HDMI` open. Pin 78 is NC on the updated pin list; `VREF_SEL` therefore has no load on ArmSoM.
- **Libre Alta/Solitude:** 5 V input; module peak not published in the reviewed pinout. The carrier gates all I/O until `CM_3V3` is present. Vendor warns the CM5 IO board RTC coin cell must be removed before fitting the module — on this carrier the CR2032 is only connected if `SD_DET_VBAT = VBAT`, which must **not** be selected for Libre.
- **SOQuartz:** 5 V input; BLADE baseboard uses a 5 V / 3 A supply. Pin 73 is `VCC3V3_SD` output and is left open. Pin 78 is the VCCIO6 reference; `VREF_SEL` connects it to `CM_3V3` by default.

## 7. Open power verification items

1. Measure inrush and peak current on each module during boot, CPU stress and NVMe access at both 4.0 V and 5.0 V profiles.
2. Confirm Radxa CM5 3 A recommendation is a real peak including NVMe/HDMI; check 4.0 V buck transient response.
3. Confirm `CM_3V3` rise time and loading on each module; verify the sense comparator does not load it.
4. Verify the Radxa CM5 5 V_HDMI current requirement and that the 0.5 A switch is adequate.
5. Check ArmSoM pin 78 is NC with a multimeter before relying on it; check pin 1/76/78/100 against the 2024-12-12 pin list.
6. Measure USB VBUS and SD VDD inrush with the load switches gated by `CM_3V3`.
7. Thermal check of the VSYS_CM inductor and connectors at 3 A continuous.
8. Verify SD card detect polarity and pull-up on Radxa CM3, ArmSoM and Libre; confirm Pi CM5 `SD_PWR_ON` polarity.
