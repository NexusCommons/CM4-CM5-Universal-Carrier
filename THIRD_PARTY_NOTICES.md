<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Third-Party Notices

`Copyright (c) 2026 Fortney Manufacturing LLC` applies only to first-party material. The
following third-party material, names and references are **not** relicensed by the first-party
licenses (CERN-OHL-S-2.0, GPL-3.0-only, CC-BY-SA-4.0). Third-party attribution and trademark
notices are preserved.

| Component | Location / use in this repo | Source | Third-party terms |
|---|---|---|---|
| Vendor pinouts, datasheets and design notes | Facts transcribed in `data/pinout/*.csv`, `data/modules.yaml`, `data/carrier-contract.yaml`, `docs/` and generated matrix files. Documents themselves are **not included**. | See `data/sources.yaml` and `docs/REFERENCES.md` | Vendor documentation remains under its own terms. Only factual pin assignments, voltage/current limits, naming and short quoted warnings are recorded, with citations. |
| Raspberry Pi CM4/CM5 datasheets and forward guidance | `rpi-cm4-datasheet`, `rpi-cm5-datasheet`, `rpi-cm5-forward-guidance` | Raspberry Pi Ltd | Referenced only; not redistributed. Raspberry Pi and Compute Module are trademarks of Raspberry Pi Ltd. |
| Radxa CM3/CM5 datasheets, pinout XLSX, schematic and design note | `radxa-cm3-*`, `radxa-cm5-*` | Radxa Computer (Shenzhen) Co., Ltd | Referenced only; not redistributed. The 5 V-into-GPIO warning is quoted as a factual safety warning with citation. |
| ArmSoM CM5 pin list and product documentation | `armsom-cm5-pinlist`, `armsom-cm5-docs` | ArmSoM | Referenced only; not redistributed. The 2024-12-12 docs pin-list image is used over the older XLSX where they differ. |
| Libre Computer pin data | `libre-hardware-gpio` JSON, product pages and forum hardware notes | Libre Computer Project / Imprecision Systems LLC | Pin data from libretech-wiring-tool is MIT-licensed; not redistributed as files. Product names and documentation remain Libre Computer's. |
| Pine64 SOQuartz connector pin assignments and docs | `pine-soquartz-pinout`, `pine-soquartz-docs`, `pine-soquartz-blade` | Pine Store Limited (Pine64) | Referenced only; not redistributed. |
| KiCad | Schematic seed file format, opened with KiCad 8 | https://www.kicad.org/ | KiCad is GPL-3.0-or-later; not bundled. No KiCad library files are copied into this repo. |
| FortneyMFG brand assets | `docs/assets/*` | Fortney Manufacturing LLC | All rights reserved (see `TRADEMARKS.md`); may be reused only to refer to this project. |

## Third-party names and marks

Raspberry Pi, Compute Module 4, Compute Module 5, Broadcom, Radxa, Radxa CM3, Radxa CM5, Rockchip, RK3566, RK3576, RK3582, RK3588S2, ArmSoM, Libre Computer, Alta, Solitude, Amlogic, Pine64, SOQuartz, HDMI, MIPI, KiCad, Amphenol, Hirose and all other product and company names are trademarks or registered trademarks of their respective owners. They are used for identification and description only. This project is not affiliated with, sponsored by, or endorsed by any of these companies.

## Tools used (not redistributed)

- **Python 3**, **PyYAML** — run the matrix generators, validators and tests.
- **NumPy**, **pygltflib** — used by `tools/generate_viewer_assets.py` to build the first-party concept GLBs; not bundled.
- **Pillow (PIL)** — HPND (MIT-CMU) license; build-time only for `tools/concept_surface.py` textures; not bundled. The viewer's bitmap lettering is built into the generator, so no system or third-party font is redistributed.
- **Playwright** — Apache-2.0; optional local tool for `tools/capture_viewer_snapshots.py`; not bundled and not required to view the viewer.
- **KiCad 8** — opens/verifies the hardware seed.
- Any modern browser reads the 3D viewer (`docs/index.html`) or matrix explorer (`docs/matrix.html`); neither has a third-party JavaScript dependency. The 3D viewer is built with the first-party `FortneyManufacturingLLC/hardware-viewer` engine.

## Notes

- No vendor CAD, schematic, layout, manual or photograph is copied into this repository.
- If you believe any third-party material is missing attribution or is included without permission, contact Fortney Manufacturing LLC through the repository or organization page so it can be corrected or removed.
