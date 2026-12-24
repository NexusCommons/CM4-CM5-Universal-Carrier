<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Mechanical and Thermal Plan

Mechanical dimensions are **planning inputs**, not a released drawing. The exact third-connector location, module-side connector heights and antenna keepouts must be taken from vendor 2D/3D files and confirmed on physical samples before carrier layout.

## 1. Module envelope

| Module | Vendor nominal size | Connectors | Notes |
|---|---|---|---|
| Raspberry Pi CM4 / CM5 | 55 × 40 mm | 2 | 4× M2.5 mounting holes inset 3.5 mm from module edge; PCB thickness CM5 1.24 mm ±10% |
| Radxa CM5 / CM5 Lite | 55 × 40 mm class (vendor pages also show 56 × 41 mm and 55 × 41 mm) | 3 | Use actual V2.21 2D/3D drawing for outline and third-connector position |
| Radxa CM3 | 55 × 40 mm class | 3 | J69/J68 are pins 1–200; J1 extra |
| ArmSoM CM5 | 55 × 40 mm | 2 | Vendor states CM4 format; verify mounting holes |
| Libre Alta / Solitude | CM4 form factor | 2 | 2× 100-pin connectors |
| Pine64 SOQuartz | CM4 form factor | 2 | 2× 100-pin connectors |

The carrier's module outline should be a **soft outline** (silkscreen) around the 55 × 40 mm envelope plus the Radxa 56 × 41 mm variant, not a hard board cut-out. The only hard mechanical constraint is the connector land pattern and standoff holes.

## 2. Stack height and connector

- **Chosen stack:** 4.0 mm (candidate Amphenol `10164227-1004A1RLF`), giving **2.5 mm clearance under the module**. The 1.5 mm stack (`10164227-1001A1RLF`) gives no under-module clearance and is rejected for Rev A.
- The CM5 datasheet’s forward guidance states the Amphenol 10164227 series is compatible with the existing connector footprint. Land pattern still requires vendor-drawing verification.
- Module is mounted on the **top side** of the carrier for probing and straightforward assembly.
- **Under-module component height:** keep carrier parts under the module ≤2.0 mm (0.5 mm margin). Taller parts — barrel jack, RJ45 MagJack, HDMI, USB-A, M.2 socket, bulk polymer capacitors — must sit outside the module shadow.
- **Connector current:** all module power flows through six pins of one 100-pin connector. Check the connector’s per-contact current rating and thermal derating; this is a gating mechanical/electrical check before layout. The 4 A continuous rail budget assumes the connector and PCB thermal design support it.

## 3. Optional third connector J3 (critical)

Radxa CM3 and Radxa CM5 / CM5 Lite carry a **third 100-pin connector** (J1) on the module. The carrier provides an **optional third socket footprint J3** under the Radxa J1 location, at the same 4.0 mm stack as the two main sockets. The concept model places it along the module's short edge; the exact location and orientation must be confirmed from vendor 2D/3D files.

- **J3 is DNP by default.** Fit J3 and its optional USB 3.0 port only when the installed module is a Radxa CM3 / CM5 / CM5 Lite with J1.
- **Populate only common functions:** the 25 GND pins and the common USB host pins 45/47/51/53/57/59 (one USB 3.0 Type-A port). All other J3 pins are NC.
- **Never connect J3 pins 94/96/98.** They are `USB_5V_IN` on Radxa CM3 and GPIO on Radxa CM5; any 5 V on them can damage a CM5 (conflict C-001).
- **On non-Radxa modules, J3 stays unpopulated** and the projected footprint plus 1 mm margin remains a keepout: no components taller than 1.0 mm, no exposed copper/test points/exposed vias, no silkscreen that could be mistaken for a populated connector. A 4.0 mm-tall socket cannot sit under a module that has no mating J1 without collision risk.
- **Open item:** extract the J1 position and orientation from the Radxa CM5 V2.21 and CM3 V1.32 2D/3D files into the mechanical CAD and publish a dimensioned J3 drawing before layout. Verify J3 mating on a Radxa sample and J3-DNP clearance on a non-Radxa module.

## 4. Mounting holes

- Match the module’s 4× M2.5 hole pattern: 55 × 40 mm, inset 3.5 mm from each module edge. Verify on each physical module; vendor mechanical drawings take precedence.
- Use **grounded M2.5 standoffs** with insulating washers near antenna areas. Do not rely on standoffs for module-to-carrier connector retention; they set the stacking height and must match the 4.0 mm connector height.
- Carrier-side holes are NPTH or plated with a chassis/ground ring per EMC plan. Keep mounting hardware out of the J3 footprint and antenna keepout.

## 5. Antenna and RF keepout

- Many candidates have an onboard PCB antenna or U.FL connector at one end of the module: Pi CM4/CM5, Radxa CM5, ArmSoM CM5, SOQuartz. Libre modules have no onboard wireless and expose SDIO for an external module.
- The carrier must keep copper pours, planes, metal standoffs and tall components out from directly under the module antenna region. **Use the vendor 3D/2D files to define the exact antenna keepout; do not guess from module photographs.**
- For modules with U.FL connectors, leave cable routing space toward the carrier edge and provide an antenna pigtail path if the carrier is enclosed. Do not put an antenna under the M.2 drive or metal-backed display.
- A carrier that mixes modules with different antenna locations cannot use one blanket antenna cut-out unless the union keepout is acceptable. This is an open floorplan decision: either provide a large common copper-free region under the module end, or split the carrier keepout by profile and document it.

## 6. Carrier form factor (not frozen)

A planning envelope of about **110 × 90 mm** is proposed for floorplan exploration, not as a released dimension. It must accommodate:

- the 55 × 40 mm module site plus 4 mm keepout around mounting holes,
- 2.1 × 5.5 mm barrel jack, RJ45 MagJack, HDMI-A, USB-A (USB 2 host and optional USB 3), microSD, M.2 M-key 2242/2280 and a CR2032 holder,
- optional J3 third-socket footprint and keepout, plus the candidate antenna keepout,
- 4× M3 carrier mounting holes (provisional) at the corners.

The M.2 2280 card is 80 mm long and extends beyond the 55 mm module; place it opposite the J3 site so the module and SSD do not fight for top-side height. The carrier may mount the M.2 socket on the bottom side if under-clearance and antenna keepout allow; decide after mechanical CAD.

## 7. Thermal

- The SoC is under the module shield/can; the module top is the primary thermal path. Plan for a heatsink or thermal pad on the module top, not on the carrier underside.
- The 4.0 mm stack leaves 2.5 mm under-module air gap; vents/slots in the carrier under the SoC are not assumed. Add thermal vias in the carrier under the module only if they do not compromise the antenna keepout.
- Hot carrier parts: `VSYS_CM` buck inductor/regulator, M.2 NVMe controller, Ethernet MagJack, load switches. Keep them away from the module’s thermal shadow and the antenna zone.
- Target ambient: verify at 40 °C ambient minimum for industrial users; module vendor limits vary (ArmSoM 0–80 °C, Pi −20–85 °C non-condensing). Run a thermal soak at module peak + NVMe before claiming support.

## 8. Assembly and service

- Module insertion/removal requires even pressure on the module PCB; do not lift by the connector or shield. The 100-pin board-to-board connectors have a limited mating cycle life; use a extraction tool or plastic spudger at the module edges.
- The J3 site must not be used to pry a Radxa module; remove modules evenly by the PCB edges.
- The CR2032 holder only connects when `SD_DET_VBAT = VBAT` (Pi CM5). Leave the cell out for other modules and for shipping.
- `VSEL` and `RADXA_5V_HDMI` labels must remain legible with the module installed; place them outside the module shadow or mirror them on the bottom silkscreen.

## 9. Open mechanical work

1. Extract Radxa CM5 V2.21 and Radxa CM3 V1.32 outlines, connector positions (U13-A/U13-B/J1/J69/J68), and antenna keepouts from vendor 2D/3D files.
2. Extract Pi CM4/CM5, ArmSoM CM5, Libre CM, SOQuartz mounting hole and antenna dimensions from vendor drawings.
3. Verify connector land pattern, 4.0 mm stack height, and standoff height with an Amphenol `10164227-1004A1RLF` drawing or sample.
4. Verify connector per-contact current rating for six pins at 4 A continuous / 6 A peak.
5. Build a 3D mock of the module site with each module and check J3 mating with Radxa J1, J3-DNP keepout clearance on non-Radxa modules, antenna keepout and M.2 2280 clearance; publish a dimensioned J3 keepout drawing.
6. Choose carrier outline, mounting holes and enclosure concept; freeze before PCB layout.
