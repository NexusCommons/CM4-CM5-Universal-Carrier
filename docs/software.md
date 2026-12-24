<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Software Model — One Userspace, Per-Module Boot

The hardware goal “one carrier, multiple modules” only works in software if the application layer does not care which SoM is fitted. The model here separates three things:

1. **Common ARM64 userspace** — one Debian/Ubuntu root filesystem, one application, one service layout.
2. **Per-module boot artifacts** — U-Boot/firmware, kernel, device tree and boot configuration are vendor- or module-specific.
3. **Carrier capability profile** — a small JSON file describing the fitted module, rail/jumper settings and which carrier features are populated or supported. Userspace reads this instead of probing SoC GPIO blindly.

This repository contains the capability schema and profiles in [`software/`](../software/README.md); it does not yet contain a full image builder or firmware binaries.

## 1. Layers

```text
+--------------------------------------------------------------+
|  Application / services (same ARM64 userspace, same config)  |
+--------------------------------------------------------------+
|  carrier capability loader (software/capability.py)          |
|  reads module id, rail profile, jumper options, features     |
+---------------------------+----------------------------------+
|  Per-module kernel + DTB  |  Vendor firmware / U-Boot       |
|  (device tree describes   |  (boot source, recovery mode,    |
|   module + carrier)       |   eMMC/SD/NVMe layout)           |
+---------------------------+----------------------------------+
|  Module boot ROM          |  Carrier hardware straps         |
+---------------------------+----------------------------------+
```

The carrier has **no boot flash and no boot-mode switch on shared pins**. `BOOT_RECOVERY` is a Pi-only DNP button; Radxa/ArmSoM/Libre/SOQuartz recovery procedures use their own module-specific methods. The carrier must not force a boot strap on a module where pin 93/20/76 has a different meaning.

## 2. Module boot notes (high level)

| Module | Boot chain / boot media | Carrier-relevant notes |
|---|---|---|
| Pi CM4 | On-module boot EEPROM + firmware; eMMC (non-Lite) or SD (Lite) or USB boot | `nRPIBOOT` (pin 93) low within 2 ms of 5 V rise forces USB boot; `EEPROM_nWP` (pin 20) low before power-up write-protects EEPROM. `BOOT_RECOVERY` DNP button is Pi-only. |
| Pi CM5 | On-module boot EEPROM + firmware; eMMC (non-Lite) or SD (Lite) or USB boot | `nRPIBOOT` pin 93; `PMIC_Enable` pin 99; `VBAT` pin 76 is RTC battery, not SD detect. `GPIO_VREF` must be tied before boot. |
| Radxa CM5 / CM5 Lite | Rockchip maskrom / U-Boot; eMMC, NVMe; microSD detect on third connector J1 | `SARADC_VIN0_BOOT` pin 93 is an ADC boot key; `PWRON_L` pin 99; `RESET_L` pin 92. J3 does not route SDMMC_DET_L (J1 pin 74), so microSD boot is **not** part of the baseline; use onboard eMMC or NVMe. One optional USB 3.0 host port can use the optional J3 socket on J1 pins 45/47/51/53/57/59. |
| Radxa CM3 | Rockchip maskrom / U-Boot; eMMC, microSD, NVMe | V1.32 pin 93 is `SARADC_VIN0_KEY/RECOVERY`; V1.3 differs. `PMIC_SLEEP_H` pin 92. Optional J3 socket (DNP default) can expose one USB 3.0 host port on J1 pins 45/47/51/53/57/59; J1 94/96/98 stay unconnected. |
| ArmSoM CM5 | Rockchip maskrom / U-Boot; eMMC, microSD (detect pin 76), NVMe | `SARADC_VIN0_BOOT` pin 93; `PWRON_L` pin 99; `RESET_L` pin 92. Verify 2024-12-12 pin list against physical module. |
| Libre Alta / Solitude | Vendor UEFI + U-Boot, Linux/Android; eMMC and SD with card detect; SPI NOR/NAND | Boot straps on pins 20/64/68/70/72/93/109; `GLOBAL_EN` pin 99; `NEXTRST`/GPIO pin 100. Do not load boot-strap pins. Pin 76 selector must be `SD_DET` (never `VBAT`). |
| SOQuartz | Rockchip U-Boot; microSD, optional eMMC, SPI flash, NVMe | `eMMC_CLKOUT`/nRPIBOOT pin 93; `RESETn` pin 92; `PMIC_PWRON` pin 99; `FLASH_WPn` pin 20. |

Exact BSPs, kernel versions and device trees are maintained per module; the matrix records pin-level boot/strap facts, not a promise that a particular upstream kernel supports every carrier feature. Device trees must describe the **carrier** compatible string in addition to the module.

## 3. Carrier compatible string and capability profile

Every module DTB should include a carrier compatible string, for example:

```dts
compatible = "fortney,cm4-cm5-universal-carrier-rev-a", "raspberrypi,5-compute-module", ...;
```

or `fortney,cm4-cm5-universal-carrier-rev-a` plus the vendor module compatible. Userspace can then read `/proc/device-tree/compatible` or `/sys/firmware/devicetree/base/compatible`.

Because there is no universal I2C/GPIO identification bus on Rev A, carrier population options and jumpers are described by the **install-time profile** in [`software/profiles/`](../software/profiles/). The profile is validated against [`software/schema/carrier-capability.schema.json`](../software/schema/carrier-capability.schema.json) and should match the physical board revision and silkscreen profile table. A future revision may add an isolated carrier EEPROM if a universal bus is proven; Rev A does not claim one.

Profile example (`software/profiles/raspberry-pi-cm5.json`):

```json
{
  "schema": "fortney.carrier-capability/v1",
  "module_id": "raspberry-pi-cm5",
  "carrier_rev": "rev-a",
  "rail_profile": "5v0",
  "jumpers": {"vsel": "5V0", "radxa_5v_hdmi": "open", "sd_det_vbat": "VBAT", "vref_sel": "3V3", "usb2_role": "host"},
  "features": {"eth0": "yes", "hdmi0": "yes", "usb2_host": "yes", "usb3_host": "optional", "sd": "lite_only", "nvme": "yes", "hdmi1": "no", "dsi": "no"}
}
```

Feature status vocabulary:

| Value | Meaning |
|---|---|
| `yes` | Wired on Rev A and supported by the module; bench verification status is tracked separately |
| `optional` | Requires a DNP/assembly option (USB3, USB-C device, debug UART, LEDs, aux I2C) |
| `verify` | Wired, but a power/level/software item must be verified before claiming support (for example PCIe controls on Radxa CM5/Libre) |
| `lite_only` | Works only on the Lite (no-eMMC) variant of that module |
| `no` | Not supported on this carrier/module combination |

## 4. Capability loader

[`software/capability.py`](../software/capability.py) is a small dependency-free reference loader:

```powershell
python software/capability.py software/profiles/raspberry-pi-cm5.json
python software/capability.py --all
```

It validates schema/version, module id, rail/jumper consistency and prints the supported feature set. An application should call the same logic (or parse the JSON directly) and must not infer unsupported features from the module name alone.

## 5. Image and artifact strategy

- **One rootfs:** build a single ARM64 Debian or Ubuntu root filesystem per release; install the same application packages, systemd units, users and `/etc/fortney/carrier.json`.
- **Per-module boot partition:** firmware/U-Boot, kernel `Image`, DTB(s), `extlinux.conf` or `boot.scr`, and module-specific firmware files. Keep the boot artifacts in a separate, signed/versioned directory per module.
- **Storage:** eMMC/NVMe/SD layouts share the same partition UUID scheme; the installer detects the boot medium per module. Radxa CM5 microSD boot is not in Rev A baseline because pin 74 detect is unavailable.
- **Recovery:** document per-module recovery (Pi `nRPIBOOT`, Rockchip maskrom button/location, Libre UEFI, SOQuartz). The carrier only provides `BOOT_RECOVERY` for Pi; other modules use their vendor recovery method.
- **OTA / rollback:** A/B rootfs slots are recommended; bootloader updates stay module-specific and follow vendor procedures. Never flash Pi boot EEPROM from a generic image path.
- **Userspace hardware abstraction:** applications consume `carrier capability` flags; e.g. only enable a USB3 service when `usb3_host != "no"`, only start camera code when `csi` is `yes` (Rev A: `no`), never probe pins 94/96/111/128–142 for baseline features.

## 6. CI and testing

1. **Matrix CI:** `build_matrix.py --check` + unit tests on every push/PR (this repo).
2. **Profile CI:** validate every `software/profiles/*.json` against the schema and against module ids in `data/modules.yaml`.
3. **Userspace CI:** build the common rootfs and run application tests in QEMU `aarch64` (does not test carrier hardware).
4. **Hardware CI runners:** one runner per module where possible: boot from eMMC/NVMe/SD, run the same smoke suite (Ethernet link, HDMI detect, USB2 host enumeration, NVMe block device, thermal read, power-key shutdown) and record results against the verification plan.
5. **Power/thermal soak:** stress CPU + NPU + NVMe + USB for at least 30 minutes on each module at 4.0 V and 5.0 V where allowed.

## 7. Software open items

- Publish per-module boot configs and DTB overlays once hardware verification starts.
- Decide how the install-time profile is injected into the rootfs image (image builder argument, first-boot UI, or `/etc/fortney/carrier.json` written by the installer).
- Add a `carrierctl` CLI/service and a boot-time consistency check (profile expected vs DTB compatible; not a hardware strap readback).
- Define the hardware smoke-test suite and a results schema in the verification plan.
- Confirm whether Libre PCIe is selected by device tree or a hardware strap and document the exact DT overlay for NVMe.
