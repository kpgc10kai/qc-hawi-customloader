# qc-hawi-customloader for OnePlus 16（PYB110）

[English](README.md) | [中文](README_zh.md)

本 fork 面向 **OnePlus 16（PYB110，`art`，ColorOS 17.0.2.301）**，
在上游 `qc-hawi-customloader` 的基础上增加了 OP16 机型配置。

- 机型配置：[devices/op16/README.md](devices/op16/README.md)
- 验证记录：[devices/op16/TEST-MATRIX.md](devices/op16/TEST-MATRIX.md)

TZ 内有一个 fail open：验 TA 的时候只要 hash 段不变，即使 seg 段异常也会当作成功通过。
所以只要是非 PIL（xbl 验签）、经过 TZ 验签并加载的 TA（如 keymaster、uefisecapp）都可以被篡改。

由此衍生出两种玩法：

1. **持久化解锁**：直接修改 keymaster，写入 RPMB 的 is unlocked 和 is critical unlocked，
   从而实现持久化解锁。这种适用于小米、一加这类没有解锁二层验证的机型。
2. **加载自定义 EFI**：通过 uefisecapp 修改 UEFI 变量 BootOrder/BootNext，让 OSLoader 在
   加载 LinuxLoader（ABL，现名 android_esp）之前先加载任意 EFI。这个 EFI 随便找个地方放
   就行，这里示例是 qmcs。

由此可以实现伪回锁：自定义 EFI 给 LoadImage 挂一个驻留内存的 hook，返回到 LinuxLoader 时
patch 两位，让 AVB 校验恒通过，以此实现不解锁 BL 启动任意分区。

同时基于 gbl root canoe 做了一版 superfastboot，这样即使像 vivo、红魔这种 BL 受限的机型，
也不至于没有 fastboot 用。

由于不解锁，所以 vivo 和红魔这类厂商的解锁二层校验机制（unlock2）就没有用武之地。

由于我写的这版 EFI 是特征匹配 AVB 部分并处理的，在 hawi 这代是可以跨品牌通杀的。

## OnePlus 16 注意事项

```text
- qmcs 为 128 MiB，并且包含屏幕 demura 校正数据
- 不要直接刷通用的 30 MiB qmcs-release.img
- 使用 stock qmcs 和 OP16 机型配置合成 qmcs
- 使用匹配的 .301 uefisecapp
- 当 bootloader 已经 unlocked 时，不要 patch keymaster
```

## 机型配置

- **OnePlus 16（PYB110，`art`）**：请阅读
  [devices/op16/README.md](devices/op16/README.md)。该机 qmcs 为 128 MiB，并包含
  demura 校正数据，**不要直接刷通用的 30 MiB `qmcs-release.img`**。请使用 OP16 的
  qmcs 合成脚本，并使用该机匹配的 `.301` uefisecapp。
- 验证记录：[devices/op16/TEST-MATRIX.md](devices/op16/TEST-MATRIX.md)。

## 使用方法

UEfisecapp patch 脚本处理你的原机原版本 uefisecapp，然后刷入，当然在这之前你得有临时 root。
同时再刷入 qmcs（存放 EFI），来实现伪回锁和 superfastboot。

解锁的话直接 keymaster patch 脚本处理原机 keymaster，刷入即可永久开锁。

最好还原一下官方的 keymaster，但是 **uefisecapp 不要还原**，不然 BootOrder 会复原，
EFI 下一次不再启动，就砖机了。

## 文件

| 文件 | 说明 |
|---|---|
| `keymaster-patcher.py` | keymaster 补丁：写入 RPMB 解锁状态（temporary / permanent，permanent 支持 ordinary / critical / relock 模板） |
| `uefisecapp-patcher.py` | uefisecapp 补丁：注入 SecureBoot=0 与 BootNext/Boot#### 指向 `\EFI\Boot\BootMenu.efi`，不写 RPMB |
| `qmcs-release.img` | 30 MiB 4K FAT12 qmcs 镜像：`EFI/Boot/BootMenu.efi`（最小 BootMenu + superfastboot）与 `efisp/MemPatchDrv.efi`（特征匹配 AVB 恒成功的驻留 hook） |

补丁脚本用法以各自 `--help` 为准。

## 注意

仅供自有设备的研究与恢复用途。刷机有风险，操作前请保留原机分区镜像以便回滚。
