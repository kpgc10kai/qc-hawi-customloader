# qc-hawi-customloader for OnePlus 16 (PYB110)

[English](README.md) | [中文](README_zh.md)

This fork is maintained for the **OnePlus 16 (PYB110, `art`, ColorOS
17.0.2.301)**. It adds an OP16 device profile to the upstream
`qc-hawi-customloader` design.

- Device profile: [devices/op16/README.md](devices/op16/README.md)
- Validation matrix: [devices/op16/TEST-MATRIX.md](devices/op16/TEST-MATRIX.md)

TZ has a fail-open in TA verification: as long as the hash segment is
unchanged, an abnormal code segment is still accepted. Therefore any TA that
is not PIL-signed by XBL but is verified and loaded by TZ — such as
`keymaster` and `uefisecapp` — can be modified.

This leads to two approaches:

1. **Persistent unlock**: modify `keymaster` directly and write
   `is_unlocked` and `is_unlock_critical` to RPMB. This gives a persistent
   unlock and applies to devices without a second-stage unlock check, such as
   Xiaomi and OnePlus.
2. **Load a custom EFI**: modify `uefisecapp` to change the UEFI
   `BootOrder` / `BootNext` variables so OSLoader loads an arbitrary EFI
   before LinuxLoader (ABL, now called `android_esp`). The EFI can be placed
   anywhere; this release uses `qmcs` as the example.

This also allows a pseudo-relock: the custom EFI installs a resident
in-memory hook on `LoadImage`, patches two bits when control returns to
LinuxLoader, and makes AVB verification always succeed. Arbitrary partitions
can then boot without unlocking the bootloader.

It also includes a superfastboot based on gbl root canoe, so BL-restricted
devices such as vivo and Redmi still have a usable fastboot.

Because the bootloader is not unlocked, vendor second-stage unlock checks
(`unlock2`) are irrelevant.

The EFI performs feature matching against the AVB code, so it can work across
brands on the hawi generation.

## OnePlus 16 notes

```text
- qmcs is 128 MiB and also contains panel demura calibration.
- Do not flash the generic 30 MiB qmcs-release.img on OP16.
- Compose the OP16 qmcs from the stock qmcs and the OP16 device profile.
- Use the matching stock .301 uefisecapp.
- Do not patch keymaster when the bootloader is already unlocked.
```

## Device profiles

- **OnePlus 16 (PYB110, `art`)**: see
  [devices/op16/README.md](devices/op16/README.md). The generic 30 MiB
  `qmcs-release.img` must not be flashed directly on this device because the
  128 MiB qmcs partition also holds the panel demura calibration. Use the
  OP16 composition helper and the matching `.301` uefisecapp.
- Validation results: [devices/op16/TEST-MATRIX.md](devices/op16/TEST-MATRIX.md).

## Usage

### Locked device: actual unlock

Use this when the bootloader is locked and the goal is a real unlock.

```text
1. Obtain temporary root.
2. Back up the current keymaster_<slot>.
3. Patch the matching stock keymaster:
     keymaster-patcher.py -m permanent -t critical
4. Write the patched image to keymaster_<slot>.
5. Reboot.
6. Verify the RPMB unlock state and Android boot.
7. Optionally restore the official keymaster.
   The RPMB unlock state remains after the restore.
```

`uefisecapp` and `qmcs` are **not required** for this unlock path. They are
for pseudo-relock, Superfastboot, and AVB hooking.

### Already unlocked: pseudo-relock / Superfastboot

Do **not** patch keymaster on an already unlocked device unless you have a
specific reason.

```text
1. Obtain temporary root.
2. Patch the matching stock uefisecapp:
     uefisecapp-patcher.py
3. Compose and flash qmcs.
4. Reboot.
```

**Do not restore `uefisecapp`** while the qmcs entry is in use. Restoring it
restores `BootOrder`; the EFI will not start on the next boot, and the device
can be bricked.

For OP16, use the OP16 qmcs composition helper and the matching `.301`
uefisecapp. Do not flash the generic 30 MiB qmcs image.

## Files

| File | Purpose |
|---|---|
| `keymaster-patcher.py` | Keymaster patch: writes the RPMB unlock state (`temporary` / `permanent`; permanent supports the `ordinary` / `critical` / `relock` templates) |
| `uefisecapp-patcher.py` | UefiSecApp patch: injects `SecureBoot=0` and `BootNext` / `Boot####` pointing to `\EFI\Boot\BootMenu.efi`; does not write RPMB |
| `qmcs-release.img` | 30 MiB, 4K FAT12 qmcs image: `EFI/Boot/BootMenu.efi` (minimal BootMenu + superfastboot) and `efisp/MemPatchDrv.efi` (resident hook that makes the feature-matched AVB path always succeed) |

Use each patch script's `--help` for its exact options.

## Warning

For research and recovery on devices you own only. Flashing carries risk;
keep a partition-level backup of the original device before any operation so
you can roll back.
