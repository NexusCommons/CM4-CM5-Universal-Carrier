<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# 3D Concept Viewer Notes

The Pages landing page is a self-contained WebGL configurator built with the shared
[`FortneyManufacturingLLC/hardware-viewer`](https://github.com/FortneyManufacturingLLC/hardware-viewer)
engine. This repository carries only `viewer.json`, the generated GLBs under `models/` and
first-party generator scripts. There is no third-party JavaScript dependency and no vendor CAD.

- **Live:** <https://fortneymanufacturingllc.github.io/CM4-CM5-Universal-Carrier/>
- **Matrix explorer:** <https://fortneymanufacturingllc.github.io/CM4-CM5-Universal-Carrier/matrix.html>
- **Offline copy:** `exports/carrier-viewer.html` (identical to `docs/index.html`)

## What the viewer is - and is not

The carrier GLBs are a **mechanical floorplan concept** for communication. They are not a
routed PCB, not fabrication data and not vendor CAD:

- The 110 x 90 mm outline, 4.0 mm stack, connector positions, mounting holes, J3 site and
  antenna keepout are planning positions. Exact Radxa J1 coordinates, module-side connector
  heights and antenna keepouts must be taken from vendor 2D/3D files.
- Solder mask, pads, silkscreen, component outlines and the M.2 2280 card are illustrative
  first-party artwork. **No copper routing is drawn or implied**; there are no traces, vias,
  planes or net assignments in the model.
- Module overlays approximate each module's 55 x 40 mm outline and component placement from
  published dimensions. They do not reproduce vendor silkscreen, shields, layout or CAD.
- J3 and its USB 3.0 port are **DNP by default**, Radxa-only, and must never see 5 V on J3
  pins 94/96/98. The viewer enables J3 only as an explicit option.

## Controls and presets

| Control | Default | Behaviour |
|---|---|---|
| Compute module select | Raspberry Pi CM5 | Selects one of the nine module overlays; the other eight stay hidden |
| Show module overlay | on | Canvas chip; hides the selected module to expose the carrier floorplan |
| Fit optional J3 third socket | off | Canvas chip; shows the optional J3 socket and carries the J3 safety rule |
| Fit J3 USB 3.0 port | off | Sidebar checkbox; populated only together with J3; VBUS is switched from `5V_SYS` |
| Show floorplan keepouts | off | Canvas chip; shows cyan module outline, amber antenna candidate and red J3 site |

Presets set all controls (and a camera view) together:

1. **Pi CM5 baseline** - Pi CM5, J3 DNP, keepouts off, 3/4 Top.
2. **Radxa CM5 + J3** - Radxa CM5, J3 and USB 3.0 port fitted, 4.0 V profile info.
3. **Radxa CM3 + J3** - Radxa CM3, J3 and USB 3.0 port fitted, 5.0 V profile info.
4. **Keepout plan** - Radxa CM5 selected, module overlay hidden, keepouts on, Top view.
5. **Carrier only** - module overlay hidden, J3 DNP, keepouts off, 3/4 Top.

`Lift module` moves the selected module overlay along +Y up to 24 mm while the carrier and
optional J3 stay in place. The canvas chips toggle the module overlay, J3 socket and keepouts;
camera views are `3/4 Top`, `Top`, `I/O edge`, `Side` and `3/4 Bottom`. Clicking a visible part
opens its inspector card. Non-default controls, layer visibility, camera view and lift position
are written to the URL and restored on reload.

## Live rules

The status card is driven by `constraints` and `auto_select` in `viewer.json`:

| Rule | Type | Trigger | Result |
|---|---|---|---|
| `non_radxa_clears_j3` | auto-select | Module changes to Pi CM4/CM5, ArmSoM CM5, Libre Alta/Solitude or SOQuartz | J3 socket and J3 USB port are cleared quietly |
| `j3_removed_clears_usb` | auto-select | J3 socket is unchecked | J3 USB 3.0 port is cleared |
| `j3_non_radxa` | error | J3 socket on with a non-Radxa module | Shows the Radxa-only J3 rule |
| `usb_without_j3` | error | J3 USB 3.0 port on without J3 | Explains the port is populated only with J3 |
| `j3_fitted` | info | J3 on with Radxa CM3 / CM5 / CM5 Lite | Lists the used pins and the never-5-V rule for 94/96/98 |
| `profile_5v0` | info | Pi CM4/CM5, Radxa CM3, Libre, SOQuartz | `VSEL = 5V0`; change only with input power removed |
| `profile_radxa4` | info | Radxa CM5 / CM5 Lite | `VSEL = 4V0` and `RADXA_5V_HDMI` fitted |
| `profile_armsom4` | info | ArmSoM CM5 | `VSEL = 4V0`; keep `RADXA_5V_HDMI` open because pin 106 is a USB 3 lane |

The identifier `build_id` is templated as
`CM4CM5-{module}-J3-{j3_fitted}-USB3-{j3_usb_port}`; the control codes make it stable for share
links and download filenames.

## Downloads

| Download | Format | Source |
|---|---|---|
| Visible scene | GLB (`cm4-cm5-{build_id}.glb`) | Exported in the browser from the current visible layers, transforms, lift and material colours, including embedded textures |
| Module quick card | Markdown (`{module}-quick-card.md`) | `matrix/module-cards/<module>.md`, embedded in `models/viewer-downloads.json` |
| Module pinout | CSV (`{module}-pinout.csv`) | `data/pinout/<module>.csv`, embedded in `models/viewer-downloads.json` |

The visible-scene GLB is a single merged `VisibleScene` node. It is a snapshot of the concept
view, not a manufacturing model. The quick card and CSV are the same generated data published
under `matrix/` and `data/`.

## Model conventions

- **Units and axes:** generated in millimetres with X right, Y up and Z towards the front
  edge; GLB output is metres, Y-up. Board top is Y = 1.6 mm, module PCB underside is 5.6 mm
  (4.0 mm stack) and module top is 6.8 mm.
- **Named nodes:** `carrier.glb` contains `carrier_pcb`, `mounting_hardware`, `module_sockets`,
  `power_input_and_regulators`, `ethernet_magjack`, `hdmi0`, `usb2_host`, `microsd`, `m2_nvme`
  and `profile_headers`; those names drive the inspector. Each module GLB is a single
  `module_<id>` node. `j3-optional.glb` contains `j3_socket` and `j3_usb3_port`.
- **Textures:** carrier top/bottom, module top/bottom and the M.2 card top are indexed-colour
  PNG textures embedded in the GLBs with `TEXCOORD_0` and `alphaMode: "MASK"`. One transparent
  palette entry cuts the rounded board corners and mounting-hole bores; all other entries are
  flat sRGB colours. No external image files are needed.
- **Determinism:** textures use Pillow primitives and a built-in 5x7 bitmap font, then an
  in-repo indexed PNG encoder (no system font or platform PNG filter heuristics). GLB
  vertices, normals and UVs are quantized and signed zeros normalized before float32 output,
  so Windows and Linux generate byte-identical models. The CI pins Pillow, NumPy and pygltflib
  and confirms regenerated models match the committed files.
- **First-party geometry:** connector shells, barrels, sockets, shields, passives, coin cell
  holder, VSEL switch, headers, M.2 card and module bodies are simple first-party triangle
  meshes; no STEP, vendor 3D or KiCad library model is redistributed.
- **Keepouts:** cyan `keepout_module_outline`, amber `keepout_antenna` and red
  `keepout_j3_site` are dashed annotation frames placed just above the socket bodies. They sit
  below the module overlay, so hide the module or use **Keepout plan** to see them on the
  carrier.

## Snapshots

| Screenshot | Preset / view | Shows |
|---|---|---|
| `docs/images/viewer-hero.jpg` | Pi CM5 baseline, 3/4 Top | Default configurator with sidebar, canvas chips and lift slider |
| `docs/images/radxa-cm5-j3-lift.jpg` | Radxa CM5 + J3, 3/4 Top, lift 70% | Module overlay lifted, J3 socket visible, J3 USB 3.0 port fitted |
| `docs/images/viewer-keepout-plan.jpg` | Keepout plan, Top | Module outline, antenna candidate and J3 site on the carrier |
| `docs/images/viewer-io-edge.jpg` | Radxa CM5 + J3, I/O edge, zoomed | HDMI 0, MagJack, USB 2.0, optional J3 USB 3.0 and 12 V barrel jack |
| `docs/images/viewer-bottom.jpg` | Pi CM5 baseline, 3/4 Bottom | Underside concept text and mounting holes |

<p align="center">
  <img src="images/viewer-io-edge.jpg" alt="Carrier I/O edge with HDMI 0, Gigabit Ethernet, USB 2.0, optional J3 USB 3.0 and 12 V input" width="780">
</p>
<p align="center">
  <img src="images/viewer-bottom.jpg" alt="Carrier underside showing the concept disclaimer and no copper routing implied" width="780">
</p>

## Rebuild and validation

```powershell
python tools/build_matrix.py
python tools/generate_viewer_assets.py
python ../hardware-viewer/tools/build_viewer.py viewer.json
python tools/capture_viewer_snapshots.py        # optional: recapture docs/images/viewer-*.jpg
python ../hardware-viewer/tools/build_viewer.py viewer.json --check
python -m unittest discover -s tests -v
```

Requirements: Python 3.11+, NumPy, pygltflib and Pillow for the generator; Playwright with
Chromium for snapshots; a sibling checkout of `hardware-viewer` for local builds. CI installs
`pyyaml`, `numpy==2.3.1`, `pygltflib==1.16.5` and `pillow==13.0.0`.

`tests/test_viewer.py` checks the manifest controls/presets/constraints, layer coverage, GLB
nodes and embedded textures, inspector keys, download bundle coverage for all nine modules,
generated HTML markers and the snapshot files. `tools/build_matrix.py --check` validates the
matrix and generated matrix files. The shared `hardware-viewer` Pages workflow validates the
manifest and deployable `docs/` directory on push.

## Known limits and open work

- Replace the planning positions with vendor-derived coordinates for the Radxa J1 / carrier J3
  site, module outlines, connector heights and antenna keepout before any PCB layout.
- The carrier outline, mounting holes, component floorplan and connector overhangs are
  provisional; the M.2 card is shown fitted on top for illustration only.
- The viewer does not claim electrical sign-off, ERC, DRC or thermal validity. See
  [verification-plan.md](verification-plan.md) for the bench gates.
- The carrier's underside is deliberately sparse; only the concept text, mounting holes,
  fiducials and through-hole bores are modeled.
