<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Security and Safety Policy

This repository contains hardware compatibility data, a carrier architecture baseline, generators and documentation — not production firmware or a network service.

## Reporting

If you find a **safety-relevant design error** (for example a pin assignment that could damage a module, a missing conflict rule, or an incorrect voltage/current limit), a licensing/attribution problem, or another security concern, please report it privately using GitHub's private vulnerability reporting for this repository (**Security → Report a vulnerability**) rather than opening a public issue.

Include the affected file/version, module and pin number, the source of truth you relied on, a clear description of the hazard and any suggested fix. Reports are handled on a best-effort basis by the maintainers.

## Scope

- Hardware data, carrier contract, generated matrix/netlist, schematic seed, tools and software profiles in this repository.
- Matrix/data errors that affect the carrier baseline or conflict register.
- Please do not include credentials, customer data or third-party confidential documents in reports.

## Important limitations

- This is a **matrix-first seed**. No complete schematic, layout or fabricated board exists, and no hardware has been validated by this repository.
- Do not fabricate or apply power based on this repository without independent engineering review and the bench verification in `docs/verification-plan.md`.
- A module name being listed here does not mean it is supported or safe on every carrier that claims CM4 compatibility. In particular, respect the Radxa CM3/CM5 third-connector 5 V warning (C-001).
