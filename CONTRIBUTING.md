<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Contributing

Corrections from module owners, firmware maintainers and people with hardware on the bench are welcome via issues and pull requests.

## Ground rules

- Only submit material you have the right to contribute. Do not upload vendor datasheets, spreadsheets, schematics, 3D CAD, firmware or manuals unless they may lawfully be redistributed and their license is recorded in `THIRD_PARTY_NOTICES.md`. Link to the vendor document in `data/sources.yaml` instead.
- By submitting a contribution, you agree it may be distributed under the project's applicable open-source licenses: **CERN-OHL-S-2.0** for hardware data/designs, **GPL-3.0-only** for tools/tests/software, **CC-BY-SA-4.0** for documentation. You retain copyright in your contribution.
- No Contributor License Agreement is currently required for ordinary contributions. If a future use would need broader relicensing rights, maintainers will ask contributors for permission rather than assume it from a sign-off.
- Licensing, trademark and commercial-licensing changes require owner approval. See `GOVERNANCE.md`.

## Changing the matrix

1. Edit the **source** data only: `data/pinout/<module>.csv`, `data/modules.yaml`, `data/sources.yaml`, `data/carrier-contract.yaml`, `data/conflicts.yaml`.
2. Cite the vendor document and revision for every factual change. Add a new source to `data/sources.yaml` first if needed.
3. If a pin changes its voltage, direction or boot behavior, check whether it creates or removes a conflict; update `data/conflicts.yaml` and the relevant docs (`docs/conflicts.md`, `docs/verification-plan.md`) in the same PR.
4. If you change the carrier baseline, update `data/carrier-contract.yaml`, the affected feature description in `docs/architecture.md` / `docs/schematic-plan.md`, and the generated files.
5. Run:

   ```powershell
   python tools/build_matrix.py
   python tools/build_matrix.py --check
   python -m unittest discover -s tests -v
   python software/capability.py --all
   ```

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

- Python 3.11+, standard library plus PyYAML; keep tools deterministic and offline.
- Add `SPDX-License-Identifier` headers to new files (`GPL-3.0-only` for tools/software, `CERN-OHL-S-2.0` for hardware where the format permits, `CC-BY-SA-4.0` for docs).
- Do not edit generated files under `matrix/`, `docs/index.html`, `docs/images/carrier-block-diagram.svg` or `hardware/netlist/` by hand. Edit sources and rebuild.
