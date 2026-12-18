# 固件与软件包

这棵树每次构建产出两样东西：固件镜像，以及**这次构建自己的软件包仓库**。
kmod 依赖 `kernel=<版本>~<vermagic>`，只能装在同一个构建的镜像上，
所以每个构建的包放在自己的目录里，不覆盖别的构建。

本次构建 **`build-20261218_083941`**

| | |
|---|---|
| OpenWrt | `v25.12.6` (`64900e756e`) |
| 本仓库 | `766b56a` |
| 构建时间 | 2026-12-18 01:43 UTC |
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
https://Quens.github.io/openwrt-ipq50xx-QSDK-NSS/build-20261218_083941/packages.adb
```

索引：[`packages.adb`](build-20261218_083941/packages.adb)（APK v3，本构建 128 个包）。

**只 `apk add`，不要 `apk upgrade`**。源里有 `kernel-*`，整体升级等于换内核，
而这棵树的内核是打过补丁的，换上去的包没人测过。

## 固件

### 升级（已经跑 OpenWrt）

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-sysupgrade.bin` | 16.6 MB | `b684c7c33e19700f…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-sysupgrade.bin) |
| H3C Magic NX30 | `openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-sysupgrade.bin` | 16.6 MB | `0e716e61434325e9…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-sysupgrade.bin) |
| H3C Magic RC3000 HW-B | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-sysupgrade.bin` | 16.6 MB | `d957289ec96b6623…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-sysupgrade.bin) |
| H3C Magic RC3000 HW-A | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-sysupgrade.bin` | 16.6 MB | `ffb06c090b993719…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-sysupgrade.bin) |
| H3C Magic RC3000 HW-C | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-sysupgrade.bin` | 16.6 MB | `db3abd43df70d334…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-sysupgrade.bin) |

### 从厂商固件写入

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-factory.ubi` | 17.5 MB | `a75a20552bb95286…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-factory.ubi) |
| H3C Magic NX30 | `openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-factory.ubi` | 17.5 MB | `371102b2c436b50d…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-factory.ubi) |
| H3C Magic RC3000 HW-B | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-factory.ubi` | 17.5 MB | `10f8e33006ded102…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-factory.ubi) |
| H3C Magic RC3000 HW-A | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-factory.ubi` | 17.5 MB | `e82808cb3fdc7357…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-factory.ubi) |
| H3C Magic RC3000 HW-C | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-factory.ubi` | 17.5 MB | `dce3b258037c5007…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-factory.ubi) |

### U-Boot 网页恢复（同时改分区表）

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery-116m.fit` | 18.0 MB | `6403a4614c9ec839…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery-116m.fit) |

### U-Boot 网页恢复

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery.fit` | 17.5 MB | `0fd6cc5ac2bee9ef…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery.fit) |

### 内存启动

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-initramfs-uImage.itb` | 16.6 MB | `5d0d672f88832118…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-initramfs-uImage.itb) |
| H3C Magic NX30 | `openwrt-qualcommax-ipq50xx-h3c_magic-nx30-initramfs-uImage.itb` | 16.6 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-nx30-initramfs-uImage.itb) |
| H3C Magic RC3000 HW-B | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-initramfs-uImage.itb` | 16.6 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-initramfs-uImage.itb) |
| H3C Magic RC3000 HW-A | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-initramfs-uImage.itb` | 16.6 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-initramfs-uImage.itb) |
| H3C Magic RC3000 HW-C | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-initramfs-uImage.itb` | 16.6 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-initramfs-uImage.itb) |

完整的校验和：[`sha256sums`](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20261218_083941/sha256sums)。

## 其它构建

只保留最近 4 个构建；更早的目录已删除，用那些构建的镜像装包需要重新刷机。

- `build-20261218_083941` — [包索引](build-20261218_083941/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20261218_083941)
- `build-20261217_230105` — [包索引](build-20261217_230105/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20261217_230105)
- `build-20261213_162219` — [包索引](build-20261213_162219/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20261213_162219)
- `build-20261212_193337` — [包索引](build-20261212_193337/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20261212_193337)

## 文档

- [完整说明](manual.html) · [English](README.en.html)
- [刷机与恢复](docs/RECOVERY.html) · [H3C 机型](docs/H3C.html) · [WIFILI 数据面](docs/WIFILI.html)
