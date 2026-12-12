# 固件与软件包

这棵树每次构建产出两样东西：固件镜像，以及**这次构建自己的软件包仓库**。
kmod 依赖 `kernel=<版本>~<vermagic>`，只能装在同一个构建的镜像上，
所以每个构建的包放在自己的目录里，不覆盖别的构建。

本次构建 **`build-20261212_193337`**

| | |
|---|---|
| OpenWrt | `v25.12.6` (`64900e756e`) |
| 本仓库 | `137042d` |
| 构建时间 | 2026-12-12 12:25 UTC |
| 软件包 | 128 个 |
| 镜像 | 17 个文件，5 个机型 |

## 软件包源

镜像里已经把这次构建的源写在第一行，`apk update` 之后就能装本构建的 kmod：

```sh
apk update
apk add kmod-fs-ext4        # 举例，任何本构建编出来的包都可以
```

其它构建的镜像要换成自己那个目录：

```
https://Quens.github.io/openwrt-ipq50xx-QSDK-NSS/build-20261212_193337/packages.adb
```

索引：[`packages.adb`](build-20261212_193337/packages.adb)（APK v3，本构建 128 个包）。

**只 `apk add`，不要 `apk upgrade`**。源里有 `kernel-*`，整体升级等于换内核，
而这棵树的内核是打过补丁的，换上去的包没人测过。

## 固件

### 升级（已经跑 OpenWrt）

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-sysupgrade.bin` | 16.8 MB | `e92554e788f82274…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-sysupgrade.bin) |
| H3C Magic NX30 | `openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-sysupgrade.bin` | 16.8 MB | `17d7cd1594ce6d79…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-sysupgrade.bin) |
| H3C Magic RC3000 HW-B | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-sysupgrade.bin` | 16.8 MB | `54d820c3ccd666b0…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-sysupgrade.bin) |
| H3C Magic RC3000 HW-A | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-sysupgrade.bin` | 16.8 MB | `6d947f1fdcf9b7dc…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-sysupgrade.bin) |
| H3C Magic RC3000 HW-C | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-sysupgrade.bin` | 16.8 MB | `58b06968dc146087…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-sysupgrade.bin) |

### 从厂商固件写入

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-factory.ubi` | 17.8 MB | `7a5ed309cb941fd8…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-factory.ubi) |
| H3C Magic NX30 | `openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-factory.ubi` | 17.8 MB | `7739fcf087083f9f…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-factory.ubi) |
| H3C Magic RC3000 HW-B | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-factory.ubi` | 17.8 MB | `452f3f8e108705af…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-factory.ubi) |
| H3C Magic RC3000 HW-A | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-factory.ubi` | 17.8 MB | `34a6578d61cb9853…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-factory.ubi) |
| H3C Magic RC3000 HW-C | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-factory.ubi` | 17.8 MB | `ed1530ed77a47206…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-factory.ubi) |

### U-Boot 网页恢复（同时改分区表）

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery-116m.fit` | 18.3 MB | `efc5ad265bce0f15…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery-116m.fit) |

### U-Boot 网页恢复

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery.fit` | 17.8 MB | `0bfad8fd4b5abf4b…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery.fit) |

### 内存启动

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-initramfs-uImage.itb` | 16.8 MB | `cba8adbe57cffb0d…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-initramfs-uImage.itb) |
| H3C Magic NX30 | `openwrt-qualcommax-ipq50xx-h3c_magic-nx30-initramfs-uImage.itb` | 16.8 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-nx30-initramfs-uImage.itb) |
| H3C Magic RC3000 HW-B | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-initramfs-uImage.itb` | 16.8 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-initramfs-uImage.itb) |
| H3C Magic RC3000 HW-A | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-initramfs-uImage.itb` | 16.8 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-initramfs-uImage.itb) |
| H3C Magic RC3000 HW-C | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-initramfs-uImage.itb` | 16.8 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-initramfs-uImage.itb) |

完整的校验和：[`sha256sums`](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261212_193337/sha256sums)。

## 其它构建

只保留最近 4 个构建；更早的目录已删除，用那些构建的镜像装包需要重新刷机。

- `build-20261212_193337` — [包索引](build-20261212_193337/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20261212_193337)
- `build-20261212_173800` — [包索引](build-20261212_173800/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20261212_173800)
- `build-20261212_143602` — [包索引](build-20261212_143602/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20261212_143602)
- `build-20261212_081617` — [包索引](build-20261212_081617/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20261212_081617)

## 文档

- [完整说明](manual.html) · [English](README.en.html)
- [刷机与恢复](docs/RECOVERY.html) · [H3C 机型](docs/H3C.html) · [WIFILI 数据面](docs/WIFILI.html)
