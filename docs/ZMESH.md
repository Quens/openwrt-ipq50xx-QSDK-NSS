# ZMesh：跨厂商 Mesh 控制端与受控代理

这两个上游仓库塞进了 `feed/`，和 NSS 那套包走同一个 `src-link pzl8` 源，
`scripts/setup.sh` 不需要改。

| 上游 | 提交 | 留在这里 |
|---|---|---|
| [fxfall/zmesh](https://github.com/fxfall/zmesh) | `026dd49` | `feed/zmesh/`、`feed/luci-app-zmesh/` |
| [fxfall/zmesh-agent](https://github.com/fxfall/zmesh-agent) | `f8e42e1` | `feed/zmesh-agent/` |

锁定关系另有一份机器可读的：`manifest/zmesh-pinned.tsv`。目录是**原样拷贝**，
没有本地补丁；每个目录里的 `UPSTREAM.md` 记了来源。

## 谁是谁

| 包 | 内容 |
|---|---|
| `zmeshd-ir` | `libzmeshd_ir.so` + `/usr/share/zmesh/profiles/*.json`（协议翻译器与机型 profile） |
| `zmeshd` | 主控守护进程 `zmeshd`、`zmesh-upgrade`、procd 服务、`sync-local-wifi`、`agent-net-*`、漫游钩子 `roam.d/10-bridge-fdb.sh` |
| `zmesh-ctl` | JSON-RPC CLI（`/usr/bin/zmesh-ctl`） |
| `zmesh-mod-*` | 8 个可选 `.so`：`easymesh`、`tplink-tpds`、`zte-oem`、`zml2`、`zmesh-ext`、`owrt-ubus`、`aimesh`、`xxeasymesh`（默认全静态编进 `zmeshd-ir`，这几个包不用装） |
| `zmesh-agent` | 受控微代理，纯 OpenWrt backend（`mac80211`/UCI/ubus/hostapd），与 `zmeshd` 互斥。**编进包仓库，默认不进镜像**（它开机自启，只在检测到本机主控时让位） |
| `luci-app-zmesh` | LuCI 四个页面（overview / nodes / advanced / quick）+ rpcd-ucode 后端；中文包 `luci-i18n-zmesh-zh-cn` 由 `po/` 生成，`CONFIG_LUCI_LANG_zh_Hans` 已经在种子里，翻译会跟着装 |

`zmeshd` 是主控，管本机射频（README 里叫 `slot=0`）并翻译 7 种 Mesh 协议；
`zmesh-agent` 是被管的那一端。同一台机器上两个都装没问题——`zmeshd` 起主控
模式时会自己停掉本机 `zmesh-agent`。

## 怎么接的

1. `scripts/setup.sh` 把 `feed/` 注册成 `src-link pzl8`，`feeds update -a` /
   `feeds install -a` 会把三个新目录一起收进去，workflow 不用动。
2. 两个种子里各加了 4 行：

   ```
   CONFIG_PACKAGE_luci-app-zmesh=y
   CONFIG_PACKAGE_zmesh-ctl=y
   CONFIG_PACKAGE_zmeshd-ir=y
   CONFIG_PACKAGE_zmeshd=y
   ```

   `zmeshd-ir` / `zmesh-ctl` 本来是依赖，写进种子只为把选择固定下来；
   `zmeshd` 的 Kconfig 默认 `CONFIG_ZMESH_BUILD_FULL=y`，7 个协议模块全静态进
   `libzmeshd_ir.so`，`zmesh-mod-*` 不会进镜像。
3. `zmesh-agent` 不进镜像，理由在它自己的 init 里：*"Always enabled at boot"*
   —— 开机就起，只有 `zmesh.global.enabled=1`（本机在当主控）时才让位。
   默认给每台机器挂一个 1905 受控端没有意义，要用时再装：

   ```sh
   apk add zmesh-agent                 # 从本构建的包仓库装
   # 或者写进种子：CONFIG_PACKAGE_zmesh-agent=y
   ```

4. 包都是 `PKGARCH:=all` / `LUCI_PKGARCH:=all`，一次编译跨机型通用；所以
   `apk add zmesh-agent` 拿到的就是这次构建编的那一份，不会和 `zmeshd` 版本对不上。

## 和 NSS / 802.11s 的关系

- 纯用户态，不碰内核与 NSS 固件；`ip-bridge` 是给 L0 漫游清 FDB 用的
  （`bridge fdb del ... master/self`），种子里的 `ip-full` 不含这个命令，所以
  依赖里单独拉 `+ip-bridge`。
- `roam.d/` 是留给平台钩子的：目前只有通用的 `10-bridge-fdb.sh`，没有 NSS
  专用脚本。NSS 卸载下 ECM 持有加速流，漫游后旧流什么时候释放得单独实测，
  别把它当成和 DSA 转发一样的场景。
- **调 802.11s 的时候不要同时开 `zmeshd`。** `sync-local-wifi` 会按 zmesh 的
  意图同步 `/etc/config/wireless`（SSID/加密/双频合一/访客/IoT/ACL/信道功率），
  还会拉起出厂禁用的射频；这和本仓库的 mesh 实验是抢同一份配置。

## 已知坑

| 坑 | 说明 |
|---|---|
| `-Werror` | 上游 `TARGET_CFLAGS += -std=gnu11 -Wall -Wextra -Werror -Os`。工具链一升级、冒出一个新警告，这里就编不过。真撞上了，优先反馈上游；临时可以在 `feed/zmesh/patches/` 里加一条去掉 `-Werror` 的补丁，并在这里记一笔 |
| `ucode` 没进依赖 | `zmeshd` 装的是 `#!/usr/bin/env ucode` 的 `sync-local-wifi`，而 `DEPENDS` 只有 `+ip-bridge +zmeshd-ir`。带 LuCI 的镜像里有 ucode，单独 `apk add zmeshd` 的镜像要自己补 `ucode` |
| 版本耦合 | `zmeshd` ↔ `zmeshd-ir`、`zmesh-mod-*` 必须同一 release（apk 版本约束 `=1.1.0-r9`）。只升其中一个会装不上，或运行期 ABI 对不上 |
| sysupgrade | `/lib/upgrade/keep.d/zmeshd` 只保住 zmesh 自己的文件；自定义 profile 不会跟着升级 |
| 主控默认关 | `zmesh.config` 自带 `option enabled '0'`，刷完不会自动接管射频。启动 `zmeshd` 前先在 LuCI 选角色、配 SSID；否则 `/etc/init.d/zmeshd start` 会直接返回，还会把之前同步过的无线意图 `--restore` 掉 |
| 体积 | host 全量编译 `zmeshd` 481 KB（`-O2 -g`、未 strip）；LuCI 侧 `htdocs` 约 145 KB + rpcd-ucode 后端 172 KB。目标上 `-Os` + strip 后会小一些，首次构建完请核对 release 里的镜像大小 |

## 刷完怎么用

```sh
zmesh-ctl status          # 主控状态
zmesh-ctl modules         # 7 个模块的加载情况
zmesh-ctl nodes           # 已纳管节点
zmesh-ctl roam-status     # L0/L1/L2 漫游可观测指标
```

LuCI 里在 **网络 → 无线 → ZMesh**（四个页面）。零注入纳管别的路由时密码只留
在 `zmeshd` 内存里，不落盘：

```sh
zmesh-ctl adopt 192.168.1.2 --proto owrt_ubus --user root --pass '管理员密码'
zmesh-ctl adopt 192.168.1.3 --proto aimesh
```

## 怎么升级

```sh
git clone --depth 1 https://github.com/fxfall/zmesh /tmp/xxmesh
rsync -a --delete --exclude .git --exclude UPSTREAM.md /tmp/xxmesh/zmesh/ feed/zmesh/
rsync -a --delete --exclude .git --exclude UPSTREAM.md /tmp/xxmesh/luci-app-zmesh/ feed/luci-app-zmesh/

git clone --depth 1 https://github.com/fxfall/zmesh-agent /tmp/xxmesh-agent
rsync -a --delete --exclude .git --exclude UPSTREAM.md /tmp/xxmesh-agent/zmesh-agent/ feed/zmesh-agent/

git -C /tmp/xxmesh rev-parse HEAD          # 写回 manifest/zmesh-pinned.tsv
git -C /tmp/xxmesh-agent rev-parse HEAD
```

`--delete` 会把上游删掉的文件一起清掉，所以别手工在目录里加东西——要改就加
`patches/`。

## 首次构建验证

```sh
make package/zmeshd/compile V=s
make package/zmeshd-ir/compile V=s
make package/zmesh-ctl/compile V=s
make package/luci-app-zmesh/compile V=s
make package/zmesh-agent/compile V=s
```

镜像出来之后：

```sh
apk list | grep -E 'zmesh|zmeshd'
ls -l /usr/sbin/zmeshd /usr/lib/libzmeshd_ir.so /usr/libexec/zmesh/sync-local-wifi
```

三个二进制都应该在；`sync-local-wifi` 没有 `ucode` 时是哑的，`/etc/init.d/zmeshd start`
不会报错，只会没有本机射频同步——这是上面那条依赖坑的表现。
