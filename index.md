# 固件与软件包

这棵树每次构建产出两样东西：固件镜像，以及**这次构建自己的软件包仓库**。
kmod 依赖 `kernel=<版本>~<vermagic>`，只能装在同一个构建的镜像上，
所以每个构建的包放在自己的目录里，不覆盖别的构建。

本次构建 **`build-20270103_000920`**

| | |
|---|---|
| OpenWrt | `v25.12.7` (`9b2171e9c4`) |
| 本仓库 | `a7e55a2` |
| 构建时间 | 2027-01-02 19:00 UTC |
| 软件包 | 129 个 |
| 镜像 | 17 个文件，5 个机型 |

## 软件包源

镜像里已经把这次构建的源写在第一行，`apk update` 之后就能装本构建的 kmod：

```sh
apk update
apk add kmod-fs-ext4        # 举例，任何本构建编出来的包都可以
```

其它构建的镜像要换成自己那个目录：

```
https://Quens.github.io/openwrt-ipq50xx-QSDK-NSS/build-20270103_000920/packages.adb
```

索引：[`packages.adb`](build-20270103_000920/packages.adb)（APK v3，本构建 129 个包）。

**只 `apk add`，不要 `apk upgrade`**。源里有 `kernel-*`，整体升级等于换内核，
而这棵树的内核是打过补丁的，换上去的包没人测过。

## 固件

### 升级（已经跑 OpenWrt）

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-sysupgrade.bin` | 16.8 MB | `64b7ac4ea23031dd…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-sysupgrade.bin) |
| H3C Magic NX30 | `openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-sysupgrade.bin` | 16.8 MB | `fa32c9c1ccde2c56…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-sysupgrade.bin) |
| H3C Magic RC3000 HW-B | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-sysupgrade.bin` | 16.8 MB | `8553cc1a4ecb74db…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-sysupgrade.bin) |
| H3C Magic RC3000 HW-A | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-sysupgrade.bin` | 16.8 MB | `00a787cde01f24a5…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-sysupgrade.bin) |
| H3C Magic RC3000 HW-C | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-sysupgrade.bin` | 16.8 MB | `0879331f94d65058…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-sysupgrade.bin) |

### 从厂商固件写入

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-factory.ubi` | 17.8 MB | `58188d9d071957b4…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-squashfs-factory.ubi) |
| H3C Magic NX30 | `openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-factory.ubi` | 17.8 MB | `ea2db63e09e1df82…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-nx30-squashfs-factory.ubi) |
| H3C Magic RC3000 HW-B | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-factory.ubi` | 17.8 MB | `c7edf45bf749b94c…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-squashfs-factory.ubi) |
| H3C Magic RC3000 HW-A | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-factory.ubi` | 17.8 MB | `3b7c774245ec84a0…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-squashfs-factory.ubi) |
| H3C Magic RC3000 HW-C | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-factory.ubi` | 17.8 MB | `32876039980b53e1…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-squashfs-factory.ubi) |

### U-Boot 网页恢复（同时改分区表）

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery-116m.fit` | 18.3 MB | `3fb464b1db10f088…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery-116m.fit) |

### U-Boot 网页恢复

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery.fit` | 17.8 MB | `d14c2841ede81bb7…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-uboot-recovery.fit) |

### 内存启动

| 机型 | 文件 | 大小 | sha256 | 下载 |
|---|---|---|---|---|
| CMCC PZ-L8 | `openwrt-qualcommax-ipq50xx-cmcc_pz-l8-initramfs-uImage.itb` | 16.9 MB | `f1fc6b1793fad751…` | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-cmcc_pz-l8-initramfs-uImage.itb) |
| H3C Magic NX30 | `openwrt-qualcommax-ipq50xx-h3c_magic-nx30-initramfs-uImage.itb` | 16.9 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-nx30-initramfs-uImage.itb) |
| H3C Magic RC3000 HW-B | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-initramfs-uImage.itb` | 16.9 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v1-HW-B-initramfs-uImage.itb) |
| H3C Magic RC3000 HW-A | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-initramfs-uImage.itb` | 16.9 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v2-HW-A-initramfs-uImage.itb) |
| H3C Magic RC3000 HW-C | `openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-initramfs-uImage.itb` | 16.9 MB | — | [下载](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/openwrt-qualcommax-ipq50xx-h3c_magic-rc3000v3-HW-C-initramfs-uImage.itb) |

完整的校验和：[`sha256sums`](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/download/build-20270103_000920/sha256sums)。

## 其它构建

只保留最近 4 个构建；更早的目录已删除，用那些构建的镜像装包需要重新刷机。

- `build-20270103_000920` — [包索引](build-20270103_000920/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20270103_000920)
- `build-20270102_180537` — [包索引](build-20270102_180537/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20270102_180537)
- `build-20261228_112507` — [包索引](build-20261228_112507/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20261228_112507)
- `build-20261228_094642` — [包索引](build-20261228_094642/packages.adb) · [Release](https://github.com/Quens/openwrt-ipq50xx-QSDK-NSS/releases/tag/build-20261228_094642)

## 文档

- [完整说明](manual.html) · [English](README.en.html)
- [刷机与恢复](docs/RECOVERY.html) · [H3C 机型](docs/H3C.html) · [WIFILI 数据面](docs/WIFILI.html)
