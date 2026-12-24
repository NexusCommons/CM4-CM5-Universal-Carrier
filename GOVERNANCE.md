<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Governance

This repository is maintained by Fortney Manufacturing LLC as an open-hardware, community-oriented reference design seed for a multi-module compute carrier. It is not affiliated with or endorsed by Raspberry Pi, Radxa, ArmSoM, Libre Computer, Pine64 or any other vendor.

## Stewardship

- Fortney Manufacturing LLC serves as maintainer and steward of the repository's first-party work: matrix, carrier contract, tools, documentation and any future KiCad design.
- Vendor pinouts, datasheets and product designs remain the property of their respective owners. The repository records pinout facts and citations; it does not claim ownership of vendor designs or documentation.
- The project follows the Fortney Manufacturing LLC Open Source, Community Stewardship & Intellectual Property Policy: <https://github.com/FortneyManufacturingLLC/governance#readme>.

## Decisions and changes

- Technical changes are made through issues and pull requests. Maintainers review for source accuracy, matrix consistency, conflict coverage and license compliance.
- A change to `data/pinout/` or `data/carrier-contract.yaml` requires regenerated derived files and passing checks.
- Breaking a carrier safety rule (pin 167 open, pin 76 selector, pin 106 jumper, optional J3 DNP / never-5-V-on-94-96-98 / Radxa-only population) requires explicit maintainer review and a documented conflict update.
- Licensing stays component-specific as described in `README.md`, `NOTICE` and `THIRD_PARTY_NOTICES.md`. Changes to licensing or commercial terms require owner approval.

## Community

- Contributions and corrections are welcome; see `CONTRIBUTING.md`.
- No contributor license agreement is currently required for ordinary open-source contributions. Before any use that requires broader commercial relicensing rights, maintainers will discuss permissions with affected contributors.
- Independent forks and alternative implementations are welcome under the applicable open-source licenses. Forks should remove Fortney trademarked branding.

## Safety and security

Hardware safety is the first priority. A known hazard with no documented carrier rule blocks a release. See `SECURITY.md` for private reporting and `docs/verification-plan.md` for the evidence required before calling a module supported.
