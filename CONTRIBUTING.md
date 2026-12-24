<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Contributing

Corrections from module owners, firmware maintainers and people with hardware on the bench are welcome via issues and pull requests.

## Ground rules

- Only submit material you have the right to contribute. Do not upload vendor datasheets, spreadsheets, schematics, 3D CAD, firmware or manuals unless they may lawfully be redistributed and their license is recorded in `THIRD_PARTY_NOTICES.md`. Link to the vendor document in `data/sources.yaml` instead.
- By submitting a contribution, you agree it may be distributed under the project's applicable open-source licenses: **CERN-OHL-S-2.0** for hardware data/designs, **GPL-3.0-only** for tools/tests/software, **CC-BY-SA-4.0** for documentation. You retain copyright in your contribution.
- No Contributor License Agreement is currently required for ordinary contributions. If a future use would need broader relicensing rights, maintainers will ask contributors for permission rather than assume it from a sign-off.
- Licensing, trademark and commercial-licensing changes require owner approval. See `GOVERNANCE.md`.

## Changing the matrix

1. Edit the **source** data only: `data/pinout/<module>.csv`, `data/third-connector/*.csv`, `data/modules.yaml`, `data/sources.yaml`, `data/carrier-contract.yaml`, `data/conflicts.yaml`, `software/profiles/*.json`, `tools/concept_layout.py`, `tools/concept_surface.py`, `tools/mini_glb.py`, `tools/generate_viewer_assets.py`, `viewer.json`.
2. Cite the vendor document and revision for every factual change. Add a new source to `data/sources.yaml` first if needed.
3. If a pin changes its voltage, direction or boot behavior, check whether it creates or removes a conflict; update `data/conflicts.yaml` and the relevant docs (`docs/conflicts.md`, `docs/verification-plan.md`) in the same PR.
4. If you change the carrier baseline, update `data/carrier-contract.yaml`, the affected feature description in `docs/architecture.md` / `docs/schematic-plan.md`, and the generated files.
5. Run:

   ```powershell
   python tools/build_matrix.py
   python tools/generate_viewer_assets.py
   python ../hardware-viewer/tools/build_viewer.py viewer.json
   python tools/capture_viewer_snapshots.py   # when viewer geometry or copy changes
   python tools/build_matrix.py --check
   python ../hardware-viewer/tools/build_viewer.py viewer.json --check
   python -m unittest discover -s tests -v
   python software/capability.py --all
   ```

   Snapshot capture needs Playwright with Chromium; it is optional for data-only changes. If viewer images (`docs/images/viewer-*.jpg` or `radxa-cm5-j3-lift.jpg`) change, include the refreshed images in the same PR.

6. Include a short note in the PR describing **what source changed** and **which carrier rule is affected**. A measurement photo/scope trace is ideal evidence for a conflict closure.

## Adding a module

- Add an entry in `data/modules.yaml` with power, connectors, caveats and sources.
- Add `data/pinout/<module>.csv` with exactly 200 rows, columns as in the existing files.
- Add the module id to `MODULE_ORDER` and `MODULE_KEY` in `tools/carrier_common.py`, the profile mapping in `software/capability.py`, and a profile JSON under `software/profiles/`.
- Decide its rail profile and jumpers; add any new conflicts; update `docs/verification-plan.md`.
- Rebuild and run tests. The validator will fail if a source is missing, a pin is missing, or a power/ground/reference mismatch is not covered by a conflict.

## Reporting hardware results

Open an issue with module id, SKU/revision, carrier profile/jumpers, test, instruments and pass/fail measurements. Corrections that contradict the matrix are valuable; update the data and conflicts together.

## Code style

- Python 3.11+, PyYAML for the matrix tools; NumPy, pygltflib and Pillow for the concept GLBs and embedded textures. Keep tools deterministic and offline; do not rely on system fonts or network assets.
- Add `SPDX-License-Identifier` headers to new files (`GPL-3.0-only` for tools/software, `CERN-OHL-S-2.0` for hardware where the format permits, `CC-BY-SA-4.0` for docs).
- Do not edit generated files under `matrix/`, `models/`, `exports/`, `docs/index.html`, `docs/matrix.html`, `docs/images/viewer-*.jpg`, `docs/images/radxa-cm5-j3-lift.jpg`, `docs/images/carrier-block-diagram.svg` or `hardware/netlist/` by hand. Edit sources and rebuild; snapshots are refreshed with `tools/capture_viewer_snapshots.py`.
- Mechanical-concept GLBs and textures must stay first-party approximations; do not commit vendor CAD, vendor 3D models, vendor artwork or third-party fonts. No copper routing is implied by the concept textures; do not add invented traces while the carrier is unrouted.
- Changing `viewer.json` controls, J3 layers or constraints must keep J3 DNP by default, Radxa-only, and never 5 V on J3 pins 94/96/98. Update `tests/test_viewer.py` and `docs/viewer.md` with any new control, preset or download.
- J3 safety rule: never route 5 V to J3 pins 94/96/98 and never default J3 to populated; changing that rule requires maintainer review and a conflict update.
