# OnePlus 16 (PYB110) profile

This profile covers the OnePlus 16 `art` / PYB110 on ColorOS 17.0.2.301.
It does **not** change the upstream patchers or the generic hawi payload.

## Do not flash qmcs-release.img directly

`qmcs-release.img` is a generic 30 MiB EFI image.  On the OnePlus 16 the qmcs
partition is 128 MiB and also contains the panel's `demura_*` calibration
files.  Flashing the generic image can make those files unreachable and can
degrade the display.

Compose an OP16 qmcs from the device's stock qmcs instead:

```sh
python3 devices/op16/compose_qmcs.py \
  --stock-qmcs stock-qmcs.img \
  --bootmenu BootMenu.efi \
  --mempatch MemPatchDrv.efi \
  --output qmcs-op16.img
```

`BootMenu.efi` and `MemPatchDrv.efi` can be extracted from the generic image:

```sh
mcopy -i qmcs-release.img ::/EFI/Boot/BootMenu.efi BootMenu.efi
mcopy -i qmcs-release.img ::/efisp/MemPatchDrv.efi MemPatchDrv.efi
```

The helper preserves every existing qmcs file, including `demura_config_*`,
`demura_signature_*`, and `demura_publickey_*`.

## UefiSecApp

Patch the **matching stock** `.301` uefisecapp with the upstream patcher:

```sh
python3 uefisecapp-patcher.py \
  -i uefisecapp-stock-301.img \
  -p '\EFI\Boot\BootMenu.efi' \
  -o uefisecapp-301-patched.img
```

Do not reuse another firmware's uefisecapp image.

## Install (Skyward/AERA recovery root)

The customloader path writes only `uefisecapp` and `qmcs`; **persist is not
modified** by this profile.

```sh
# current slot is _a; use the matching slot names on the device
dd if=uefisecapp-301-patched.img of=/dev/block/by-name/uefisecapp_a bs=4096 conv=fsync
dd if=qmcs-op16.img of=/dev/block/by-name/qmcs bs=4M conv=fsync
sync
```

Do not patch/restore keymaster when the bootloader is already unlocked.

## BootMenu / Superfastboot

The generic BootMenu is entered with **Volume Down** after power-on.  It
offers `fastboot` and `exit`; if no key is pressed it times out and Android
boots.  `exit` returns to the stock ABL bootloader.  On a unit that is
DeepTest-approved the stock fastboot is reachable there; on a unit without
that approval it can fall back to Android, so exit is not a DeepTest bypass.

## Rollback

Restore the stock `.301` uefisecapp and stock qmcs **together**.  Do not
restore only uefisecapp while leaving the customloader qmcs in place.

```sh
dd if=uefisecapp-301-stock.img of=/dev/block/by-name/uefisecapp_a bs=4096 conv=fsync
dd if=qmcs-stock.img of=/dev/block/by-name/qmcs bs=4M conv=fsync
sync
```

Never re-lock the bootloader as part of this procedure.

## Verified state

See [TEST-MATRIX.md](TEST-MATRIX.md).  The current OP16 `.301` test uses:

```text
uefisecapp  CED7B818466799B5999B8D8ABD925BD224A18AC87C01B1EE69EAF4E990135936
qmcs        C0503BC1B29554D5C7A59D7AF4366AC10183262A65B0DA7F231D32091D2F4086
persist     stock (144737AAFE81627561C97433C0FEEFC1D39A8D9B0FC4CD7D4D2E83C154E9DA8B)
```

Android boots normally with this combination.  The gbl_root_hawi module and
the 1.1.7 Windows toolkit were tested separately and did **not** boot Android
on this unit; those tests are recorded in the matrix.
