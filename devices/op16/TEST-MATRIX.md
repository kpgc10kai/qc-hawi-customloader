# OP16 / PYB110 test matrix

All tests are on OnePlus 16 `art` / PYB110, ColorOS 17.0.2.301
(`C.545fbdf-2d227cf-2d27968`), bootloader unlocked.  No test re-locked the
bootloader.

## Working: customloader profile

| Item | Value |
|---|---|
| uefisecapp | `CED7B818466799B5999B8D8ABD925BD224A18AC87C01B1EE69EAF4E990135936` |
| qmcs | `C0503BC1B29554D5C7A59D7AF4366AC10183262A65B0DA7F231D32091D2F4086` |
| persist | stock `144737AAFE81627561C97433C0FEEFC1D39A8D9B0FC4CD7D4D2E83C154E9DA8B` |
| vendor_boot | Skyward recovery (not part of this profile) |
| Android boot | OK |
| Superfastboot | Volume Down; `fastboot` / `exit` menu |
| BootMenu timeout | Android boots if untouched |
| `exit` | returns to stock ABL |

The qmcs image was composed from the stock qmcs with `compose_qmcs.py`; the
`demura_*` files are preserved.

## Failed: gbl_root_hawi module 1.1.7

| Item | Value |
|---|---|
| uefisecapp | module-generated |
| qmcs | module `bds.efi` |
| persist/efisp | module `boot.efi`, `BOOTENTRIES`, `settings.fat`, tools |
| Android boot | fail, recovery |
| pstore | empty |
| Result | rolled back to customloader |

## Failed: gbl_root_hawi 1.1.7 Windows toolkit with `.301` inputs

| Item | Value |
|---|---|
| uefisecapp | `B0EB9E9AFE3FF15CF519F14F265B32E0D27062FF33708F195517BF8DD473A33B` |
| qmcs | `1EBF38EA030A90FEC8CACF44735E9D6499E6821945E20FDEBF2F1E92A04E2F59` |
| persist/efisp boot.efi | `0F8E8658C5509F7E282F9BD529DE95ADD5AD443BCB4147F877FDDF9B2E8CDF50` |
| Android boot | fail, recovery |
| BCB | was `boot-recovery`; cleared, still recovered |
| Result | rolled back to customloader |

The toolkit `hawi_ta` output and the `.301` `android_esp`-derived `boot.efi`
were used; this is not the older module `boot.efi` hash.

## Notes

- `hawi_ta` itself exits 0 and produces the uefisecapp image.  The
  `Patching failed` line in `build.bat` comes from the first
  `patch_abl android_esp.img` attempt, which is retried after `extractfv`.
- gbl failure was reproduced on a unit already unlocked.  Whether the
  22-byte state spoof is incompatible with an actually unlocked unit, or
  whether the BDS/efisp loader path is the problem, is still unproven.
- Next experiment (not performed): keep gbl uefisecapp/qmcs/persist and swap
  only `persist/efisp/boot.efi` for the stock `.301` LinuxLoader, then test
  Android boot.
