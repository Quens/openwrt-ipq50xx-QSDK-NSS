#!/usr/bin/env python3
"""Render the index page of the gh-pages branch.

The branch is the router's package repository first and a web page second:
each build keeps its own directory, because a kmod depends on
kernel=<version>~<vermagic> and only installs on an image from that build.
Nothing here writes to the build; it reads the firmware directory and the
already assembled site tree and prints Markdown to --out.

Kept separate from the workflow so the output can be reviewed without a CI
run: build.yml only supplies the arguments.
"""

import argparse
import os
import re
import sys

# The device list the workflow builds.  Anything not listed here is still
# shown, under its file name, so a new profile is visible before this table
# catches up.
DEVICES = {
    "cmcc_pz-l8": ("CMCC PZ-L8", "IPQ5018 + QCA8337 + QCN6122"),
    "h3c_magic-nx30": ("H3C Magic NX30", "IPQ5018"),
    "h3c_magic-rc3000v1-HW-B": ("H3C Magic RC3000 HW-B", "仓库 profile 是 v1"),
    "h3c_magic-rc3000v2-HW-A": ("H3C Magic RC3000 HW-A", "仓库 profile 是 v2"),
    "h3c_magic-rc3000v3-HW-C": ("H3C Magic RC3000 HW-C", "仓库 profile 是 v3"),
}

# Kinds of file, in the order the page lists them.
KINDS = [
    ("-squashfs-sysupgrade.bin", "upgrade", "升级一台已经在跑 OpenWrt 的机器：`sysupgrade -n`"),
    ("-squashfs-factory.ubi", "factory", "从厂商固件的命令行强制写入：`sysupgrade -n -F`"),
    ("-uboot-recovery-116m.fit", "recovery-116m", "U-Boot 网页恢复，**同时改写 110M 分区表**（断电有风险）"),
    ("-uboot-recovery.fit", "recovery", "`192.168.10.10` 的 U-Boot 网页恢复，那个页面唯一接受的文件"),
    ("-initramfs-uImage.itb", "initramfs", "从内存启动，不碰 flash"),
]

TITLES = {
    "upgrade": "升级（已经跑 OpenWrt）",
    "factory": "从厂商固件写入",
    "recovery-116m": "U-Boot 网页恢复（同时改分区表）",
    "recovery": "U-Boot 网页恢复",
    "initramfs": "内存启动",
}


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024.0


def read_sums(path):
    """sha256sum -b writes "<hash> *<name>"; plain sha256sum uses two spaces."""
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            digest, _, name = line.partition(" ")
            name = name.lstrip("*").strip()
            if name:
                out[name] = digest
    return out


def classify(name):
    """Return (device, kind) for an image, or (None, None) if it is not one."""
    for suffix, kind, _ in KINDS:
        if name.endswith(suffix):
            stem = name[: -len(suffix)]
            # openwrt-<target>-<device>
            parts = stem.split("-", 3)
            device = parts[3] if len(parts) == 4 else stem
            return device, kind
    return None, None


def device_label(device):
    if device in DEVICES:
        return DEVICES[device][0]
    return "`" + device + "`"


def images(firmware):
    """Group the image files of this build by device, then by kind."""
    found = {}
    for name in sorted(os.listdir(firmware)):
        device, kind = classify(name)
        if not device:
            continue
        path = os.path.join(firmware, name)
        if not os.path.isfile(path):
            continue
        found.setdefault(device, {})[kind] = (name, os.path.getsize(path))
    return found


def prune_note(keep):
    return f"只保留最近 {keep} 个构建；更早的目录已删除，用那些构建的镜像装包需要重新刷机。"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--firmware", required=True)
    ap.add_argument("--site", required=True, help="the assembled gh-pages tree, for history")
    ap.add_argument("--out", required=True)
    ap.add_argument("--pages-base", required=True)
    ap.add_argument("--repo-url", required=True)
    ap.add_argument("--openwrt-ref", default="")
    ap.add_argument("--openwrt-commit", default="")
    ap.add_argument("--project-commit", default="")
    ap.add_argument("--built-at", default="")
    ap.add_argument("--keep", type=int, default=4)
    args = ap.parse_args()

    if not os.path.isdir(args.firmware):
        sys.exit(f"no firmware directory at {args.firmware}")

    sums = read_sums(os.path.join(args.firmware, "sha256sums"))
    imgs = images(args.firmware)
    download = f"{args.repo_url}/releases/download/{args.tag}"

    pkgdir = os.path.join(args.site, args.tag)
    pkgs = sorted(n for n in os.listdir(pkgdir) if n.endswith(".apk")) if os.path.isdir(pkgdir) else []
    if not pkgs:
        sys.exit(f"no packages in {pkgdir}")

    hist = sorted(
        (d for d in os.listdir(args.site)
         if re.fullmatch(r"build-\d{8}_\d{6}", d) and os.path.isdir(os.path.join(args.site, d))),
        reverse=True,
    )

    L = []
    add = L.append
    add("# 固件与软件包")
    add("")
    add("这棵树每次构建产出两样东西：固件镜像，以及**这次构建自己的软件包仓库**。")
    add("kmod 依赖 `kernel=<版本>~<vermagic>`，只能装在同一个构建的镜像上，")
    add("所以每个构建的包放在自己的目录里，不覆盖别的构建。")
    add("")
    add(f"本次构建 **`{args.tag}`**")
    add("")
    add("| | |")
    add("|---|---|")
    if args.openwrt_ref:
        commit = f" (`{args.openwrt_commit}`)" if args.openwrt_commit else ""
        add(f"| OpenWrt | `{args.openwrt_ref}`{commit} |")
    if args.project_commit:
        add(f"| 本仓库 | `{args.project_commit}` |")
    if args.built_at:
        add(f"| 构建时间 | {args.built_at} |")
    add(f"| 软件包 | {len(pkgs)} 个 |")
    add(f"| 镜像 | {sum(len(v) for v in imgs.values())} 个文件，{len(imgs)} 个机型 |")
    add("")

    add("## 软件包源")
    add("")
    add("镜像里已经把这次构建的源写在第一行，`apk update` 之后就能装本构建的 kmod：")
    add("")
    add("```sh")
    add("apk update")
    add("apk add kmod-fs-ext4        # 举例，任何本构建编出来的包都可以")
    add("```")
    add("")
    add("其它构建的镜像要换成自己那个目录：")
    add("")
    add("```")
    add(f"{args.pages_base}/{args.tag}/packages.adb")
    add("```")
    add("")
    add("索引：[`packages.adb`](" + f"{args.tag}/packages.adb)（APK v3，本构建 {len(pkgs)} 个包）。")
    add("")
    add("**只 `apk add`，不要 `apk upgrade`**。源里有 `kernel-*`，整体升级等于换内核，")
    add("而这棵树的内核是打过补丁的，换上去的包没人测过。")
    add("")

    add("## 固件")
    add("")
    for kind_suffix, kind, _ in KINDS:
        rows = [(dev, kinds[kind]) for dev, kinds in imgs.items() if kind in kinds]
        if not rows:
            continue
        title = TITLES[kind]
        add(f"### {title}")
        add("")
        add("| 机型 | 文件 | 大小 | sha256 | 下载 |")
        add("|---|---|---|---|---|")
        for dev, (name, size) in sorted(rows):
            digest = sums.get(name, "")
            short = f"`{digest[:16]}…`" if digest else "—"
            add(f"| {device_label(dev)} | `{name}` | {human(size)} | {short} | [下载]({download}/{name}) |")
        add("")

    add("完整的校验和：[`sha256sums`](" + f"{download}/sha256sums)。")
    add("")

    add("## 其它构建")
    add("")
    add(prune_note(args.keep))
    add("")
    for t in hist:
        release = f" · [Release]({args.repo_url}/releases/tag/{t})"
        add(f"- `{t}` — [包索引]({t}/packages.adb){release}")
    add("")

    add("## 文档")
    add("")
    add("- [完整说明](manual.html) · [English](README.en.html)")
    add("- [刷机与恢复](docs/RECOVERY.html) · [H3C 机型](docs/H3C.html) · [WIFILI 数据面](docs/WIFILI.html)")
    add("")

    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print(f"wrote {args.out}: {len(L)} lines, {len(imgs)} devices, {len(pkgs)} packages, {len(hist)} builds")


if __name__ == "__main__":
    main()
