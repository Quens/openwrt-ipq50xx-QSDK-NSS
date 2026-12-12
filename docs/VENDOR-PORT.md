# 从 openwrt-nss-edma 高还原移植 NSS mesh（verify/mesh-vendor-port）

对照对象：`kuncy7/openwrt-nss-edma`，分支 `c3po-tag-8021q`。
基线：本仓库 `main` = `3d5e554`（**没有任何 mesh 补丁，CI 里也没有 mesh 断言**）。

## 一、为什么重来，而不是继续叠补丁

`mesh` 分支有 36 个 mesh 提交、32 个 `ath11k/999*` 补丁、CI 里 276 处 `999` 断言。
那套树的 `nss.c` 是 5248 行，vendor 0002 的最终 `nss.c` 约 3900 行 —— 我们比 vendor
**多出 1300 行诊断与自创分支**，而关键闭环反而没了：

| 现象 | 上次的处理 | vendor 0002 的答案 |
| --- | --- | --- |
| 固件路径表恒空 | 开异常（9997/9998）、手工种 mpp（9996）、镜像表（999F/405） | `MPATH_NOT_FOUND_EXC` 帧经 `dev_queue_xmit()` 回 mesh 口 → PREQ → ADD |
| 异常帧不进来 | 改送桥（999E）、删 999D | 先 `dma_unmap_single()` 再读 `pkt_type`，link vdev 用专属回调 |
| 帧头地址不对 | `999I` 在驱动里做 802.11→802.3 转换 | link vdev 设成 native wifi，固件自己读 802.11 头 |
| 看不到表 | 加 module param 触发 dump | dump 应答不查 response，且按 `cm->len` 夹 `num_entries` |

`999D` 曾经就是 vendor 的闭环，被 `cb517f0` 依据一次实测（异常帧没上送）删掉了 ——
而那次实测失败的原因是**前置条件没接上**（native wifi、metadata unmap、专属回调），
不是闭环本身错。于是形成"补一个诊断 → 测一次 → 再补一个"的循环。

**这次的做法：从干净基线出发，一次把 vendor 0002 的整个收发架构接对，不叠诊断层。**

## 二、vendor 的架构（0002 原文 + 源码）

0002 的 Subject 是纲领：

> - Tx/Rx data path on mesh link vap uses **native wifi format**
> - Mesh obj vap handles packets in **ether format**. No Tx on Mesh obj vap is expected
>   as packets transmitted in slow path is supposed to be encapsulated in 802.11 format.

四种回调、两套元数据、一条生产发送路径：

| 回调（vendor 0002） | 元数据 | 动作 |
| --- | --- | --- |
| `ath11k_nss_mesh_obj_vdev_data_receive` | `nss_wifi_mesh_per_packet_metadata`（PRE_HEADER_80211） | `ath11k_nss_deliver_rx(vif, skb, true, 0, napi)` → 桥 |
| `ath11k_nss_mesh_obj_ext_data_callback` | **`nss_wifi_mesh_encap_ext_pkt_metadata`**（`head + 4`） | `MPATH_NOT_FOUND_EXC` → `eth_type_trans()` + `dev_queue_xmit()`；其余丢弃 |
| `ath11k_nss_mesh_link_vdev_data_receive` | 无 | `/* data callback for mesh link vap is not expected */` 全丢 |
| `ath11k_nss_mesh_link_vdev_special_data_receive` | `nss_wifi_vdev_per_packet_metadata` | **`dma_unmap_single(ab->dev, virt_to_phys(skb->head), metadata_len, DMA_FROM_DEVICE)`** 后读 `pkt_type`；14/16 → 填 rxcb → `ath11k_dp_rx_from_nss()`；15/2 丢弃 |

0002 补丁说明里专门记了那行 unmap 的理由：*"nss-drv unmaps only the payload, so
pkt_type was read from stale cache lines"*。少这一行，异常帧的分类就是随机的。

初始化顺序（`ath11k_nss_vdev_alloc` 的 MESH_POINT 分支）：

1. `ath11k_nss_mesh_vdev_alloc()` —— 分配 `NSS_DYNAMIC_INTERFACE_TYPE_VAP` 作 link vdev
2. `ath11k_nss_vdev_alloc()` / `ath11k_nss_vdev_configure()` —— 配置 link vdev（含 native wifi）
3. `nss_register_wifi_vdev_if()` —— **专属回调 + `(struct net_device *)netdev->ieee80211_ptr`**
4. `ath11k_nss_mesh_alloc_register()` —— config msg（ttl / `mpath_refresh_time=1000` /
   `mpp_mode=INDEPENDENT_NSS` / `block_mesh_forwarding=0` / `local_mac_addr`）+
   `nss_wifi_meshmgr_if_create_sync()` 建 encap/decap 两节点和三个回调
5. `ath11k_nss_mesh_obj_assoc_link_vap()` —— `nss_wifi_meshmgr_assoc_link_vap_sync()`
6. `NSS_WIFI_VDEV_CFG_MCBC_EXC_TO_HOST_CMD = 1`
7. `timer_setup(mpp_expiry_timer)` + 2 s 首跑、之后 60 s

能力协商在 SoC 初始化时发 `NSS_WIFILI_SEND_MESH_CAPABILITY_INFO`，`response != EMSG`
即 `mesh_nss_offload_enabled`。vdev up/down 调 `nss_wifi_meshmgr_if_up/down()`。
发送侧：除 AP_VLAN 外**全部** `nss_wifi_vdev_tx_buf()`；`nss_wifi_meshmgr_tx_buf()`
只在 `ab->nss.debug_mode` 下用。

**学习闭环**（这次最关键的因果链，也解释了 `999-992` 里"固件表空了要重建"的说法）：

```
固件查不到路径 → MPATH_NOT_FOUND_EXC 上送 mesh obj ext 回调
  → eth_type_trans + dev_queue_xmit 回 mesh netdev
  → mac80211 ieee80211_xmit() → mesh_nexthop_resolve() → PREQ
  → HWMP 学到路径 → 0001/401 的 config_mesh_offload_path(ADD)
  → nss_wifi_meshmgr_mesh_path_add_sync() → 固件表有条目了
```

## 三、本分支的补丁集（13 个 ath11k + 4 个 subsys，其中 mesh 只有 6 个）

| 补丁 | 对应 vendor | 内容 |
| --- | --- | --- |
| `subsys/401` | `nss/mesh/0001` + `0001a` + `0003` | offload 钩子、change_notify、proxy exp update、fast-xmit RCU |
| `subsys/402` | `nss-extra/mesh/999-992`、`nss-extra/subsys/999-931` | 重启时 flush 主机路径表 |
| `subsys/403` / `404` | `0001` | mesh 默认值、resync |
| `ath11k/998` | `0002` 主体骨架 | 7 类事件（9991/999Q 再补 `PATH_TABLE_DUMP` → 8）+ 6 类反向下发 + `if_create_sync` + `assoc_link_vap_sync` + `if_up/down` + config msg |
| `ath11k/999` | `0002` 的 vdev 配置 | `vap_ext_mode = WIFI_VDEV_EXT_MODE_MESH_LINK`、opmode |
| `ath11k/9991` | `0002` 的 dump 请求 | 接口起来后请求一次路径表 |
| **`ath11k/999P`** | `199-003` / `0002` 的 `dp_rx.c` | `ath11k_dp_rx_from_nss()`：异常帧回 mac80211 的入口 |
| **`ath11k/999Q`** | `0002` 的四类回调 + native wifi + TX + dump 应答 | 一次性接对的收发架构，见下 |

`999Q` 具体做九件事：native wifi 常量（encap/decap = 1）；rxstats 三个可观测字段；
mesh obj ext 回调按 `nss_wifi_mesh_encap_ext_pkt_metadata` 处理 `MPATH_NOT_FOUND_EXC` 并
`dev_queue_xmit()`；link vdev 专属 data/ext 回调（含 `dma_unmap_single`、14/16 →
`ath11k_dp_rx_from_nss`）；注册时传 `ieee80211_ptr` + 专属回调；vdev 配置按 mesh 选
native wifi；TX 生产路径去掉 meshmgr 分支；dump 应答不查 response；`num_entries`
按 `cm->len` 夹。

## 四、明确不做的事（上次的自创机制，vendor 都没有）

`nss_mesh_exc_mask` 自动下发异常（9997）、`nss_mesh_exc_dest`（9998）、
`nss_mesh_tx_mode`（9993）、`9992` 注入 mac80211、`999E` 组播改送桥、
`999F`/`405` 路径表镜像、`999I` 驱动内 802.11→802.3 转换、`999K` 退役主机表、
`999G`/`999H`/`999N` 全套 debugfs 与 trace、`999A` 的 mpp 手工播种。

vendor 的异常只在 debugfs 手工开，运行路径里默认全关；表由固件学、事件上报、
60 s 老化维持。把这些拿掉不是省略，而是**回到 vendor 的因果链**。

## 五、保留的偏差（有意的，且要写明）

1. **NSS 接口层仍是本仓库的 `991`**（`nss_wifili_probe.ko` bring-up 序列的转写），
   不是 vendor 的 `199-002`（89 KB，QCA 原版 driver interface）。两者的 `nss.c`
   不同源：vendor 有 `ath11k_dp_tx_get_encap_type()` / `ath11k_nss_tx_encap_nwifi()`，
   991 没有 ⇒ 由 `999R`（mesh 不做 802.11→802.3 转换）+ `999S`（等价搬来
   `ath11k_nss_tx_encap_nwifi()`）补上；`ath11k_dp_tx_get_encap_type()` 本身仍不搬，
   用 vif type 判定代替。但 991 的 WIFILI ring 交接、AP/STA offload 已经实测可用，替换它要连带
   重做整个 NSS 栈（vendor `nss/ath11k/` 有 75 个补丁），风险远大于收益。
2. **`CPTCFG_ATH11K_NSS_MESH_SUPPORT` 编译开关**没有搬，本分支始终编入 mesh offload；
   vendor 的 `debug_mode` 对照路径也不做。
3. **`debug_nss.c` 整套 debugfs**没搬（925 行），观测靠 `nss_rxstats` 的
   `meshext/meshup/meshlost` 与 `nss_stats wifi_mesh`。
4. **60 s `mpp_expiry_timer` 老化 + `PROXY_PATH_TABLE_DUMP` 事件**这一轮没搬：
   两者是一对（timer 发 proxy dump，dump 回来刷新主机 mpp 过期时间），解决的是
   10 分钟后主机 mpp 单方面过期，不影响首轮几分钟内的实机判据；若数据面通了再一起补。
5. `wifili_event_receive()` 的 `EMSG` 告警、`0001` 的 `mpp_mode` 旋钮未搬。

## 六、实机验收判据

刷两台 `h3c,magic-rc3000-v2`（先 `.2` 再 `.1`，`.1` 用 `setsid` 分离，约 130 s 回来），
`.1` 断 `eth1` 后：

| 判据 | vendor 路径应有的结果 |
| --- | --- |
| `.1` → `.2` ping | 从"全丢"变 10/10；`-s 1400` 20/20 |
| 固件路径表 | `nss_stats wifi_mesh` 的 `mp_not_found` 停涨、`add_success` 增长；`path table` 有对端条目 |
| `nss_rxstats` | `meshup`（link ext → mac80211）随广播/ARP 增长，`meshlost` 保持 0 |
| `iw dev phy0-mesh0 mpath dump` | mac80211 学到 `ACTIVE` 路径（由 PREQ/PREP 触发，不是手工种） |
| 桥告警 | 不再出现 `own address as source address` |
| 反向 | `.1` `InEchoReps` 增长 |

纯主机基线（`mask=2`）已实测 10/10、1400 B 20/20、1472 B 5/5，所以射频、plink、
桥、wpad 全部排除；任何失败都只可能在这套卸载实现里。

## 第一次构建：停在断言步骤，与代码无关

`48925908540`（`9034373`）在 step 10 `Verify the vendor mesh port` 就失败，工具链
都还没解包。两条断言写得不对：

| 断言 | 实际命中 / 未命中的原因 |
| --- | --- |
| `grep -q '^+.*nss_wifi_meshmgr_tx_buf'` 判"还在用管理器发送" | 命中了 999Q **新增注释里**解释为什么删掉该分支的那句，不是调用点 |
| `grep -qF 'cm->len < sizeof(*dump)'` | 代码写的是 `mmsg->cm.len`，`cm` 是消息结构成员（`.`），不是指针（`->`） |

修法（`dfbd4c0`）：负向断言要求 `+` 后面跟标识符（`^\+[[:space:]]*[a-zA-Z_]`，`+ * ...`
的注释不匹配），正向断言改为要求补丁里存在**删掉** `mesh_status =
nss_wifi_meshmgr_tx_buf()` 的 `-` 行，边界断言改成 `cm.len`。

**教训**：整套断言现在可以在本地整体回放再推：

```
sed -n '<step-start>,<step-end>p' .github/workflows/build.yml \
  | sed 's/^          //; s#^P=\$GITHUB_WORKSPACE/pzl8-nss#P='"$PWD"'#' > /tmp/assert_local.sh
bash -e /tmp/assert_local.sh    # 期望 "  ok   the mesh port follows vendor 0002"
```

`48926850305`（`dfbd4c0`）已 dispatch。构建前另做了一轮静态核对：
`nss_api_if.h` 会 include `nss_wifi_mesh.h`，所以 999Q 用的
`nss_wifi_mesh_encap_ext_pkt_metadata` / `NSS_WIFI_MESH_ENCAP_METADATA_OFFSET_TYPE` /
`NSS_WIFI_MESH_ENCAP_EXT_DATA_PKT_TYPE_MPATH_NOT_FOUND_EXC` 和 `nss_wifi_vdev.h` 里那组
`NSS_WIFI_VDEV_MESH_EXT_DATA_PKT_TYPE_*` 都可达；`wdev_to_ieee80211_vif`、
`ath11k_vif_to_arvif`、`ath11k_nss_ab_of_netdev` 在此前成功编译过的树里已用过。

## 编译前逐项复核（等待 `48926850305` 期间）

| vendor 0002 | 我们的树 | 结论 |
| --- | --- | --- |
| `nss_register_wifi_vdev_if(..., link_vdev_data_receive, link_vdev_special_data_receive, ..., (struct net_device *)netdev->ieee80211_ptr, 0)` | 999Q 的 `ath11k_nss_mesh_link_vdev_data_cb/_ext_cb` + `ieee80211_ptr` | 一致 |
| `vdev_cfg->vap_ext_mode = WIFI_VDEV_EXT_MODE_MESH_LINK`，`mesh_mode_en` 保持 0 | 991 基座 `vdev_configure()` 同样只设 `vap_ext_mode` | 一致 |
| `ath11k_nss_vdev_set_cmd(..., MCBC_EXC_TO_HOST, 1)` 在 `assoc_link_vap` 之后 | 991 在 `vdev_create()` 对所有 vdev 设 1 | 值一致，时序略早，可接受 |
| `mesh_up`: `if_create_sync` → `assoc_link_vap` → `if_up` → MCBC_EXC | 998 `mesh_up()` 同序，末尾 `ieee80211_mesh_path_offld_resync()` 等价 999-992 | 一致 |
| config msg: ttl 32 / refresh 1000 ms / `MPP_LEARNING_MODE_INDEPENDENT_NSS` / `block_mesh_forwarding=0` / 五个 config_flags | 998 逐字段相同 | 一致 |
| 生产 TX `nss_wifi_vdev_tx_buf()`，`meshmgr_tx_buf` 只在 `debug_mode` | 999Q 删除 manager 分支 | 一致 |
| `nss_wifi_meshmgr_if_create_sync(netdev, cfg, data_cb, ext_data_cb, event_cb)` | 998 传的就是 999Q 改的 `ath11k_nss_mesh_ext_data_cb`；clients 把回调注册在 `WIFI_MESH_INNER`/`OUTER` | `MPATH_NOT_FOUND_EXC` 落点正确 |

**一处文档性瑕疵（不影响功能，故不再触发新构建）**：999Q 的 TX hunk 上方残留一段来自
`999-ath11k-nss-mesh-wire-up.patch` 的旧注释，还在论证"unicast 应走 manager"。代码与
vendor 0002 一致；**以代码和本节表格为准，不要读那段旧注释**。

刷机前置条件已确认：两台 `/etc/modules.d/34-ath11k-nss` 已恢复 `nss_offload_mask=3
nss_refill_hold=3 frame_mode=2`，当前运行时仍是 `mask=2`（保证刷机前可通信），
`sysupgrade` 保留配置重启后自然进入 offload 状态。

## 致命冲突核验：发送侧 802.11→802.3 转换 vs. native-wifi vdev（`999R`）

### 结论：核心判断成立，而且它足以单独解释"帧出网卡、对端零接收"

逐条核验：

| 论断 | 核验 |
| --- | --- |
| `991` 在 `ath11k_dp_tx()` 传 `!!(skb_cb->flags & ATH11K_SKB_HW_80211_ENCAP)` 作 `eth_encap` | ✅ `991` 的 `dp_tx.c` hunk，逐字一致 |
| `ath11k_nss_dp_tx()` 在 `!eth_encap` 时调 `ath11k_nss_80211_to_8023()` 造 802.3 帧 | ✅ 成立（**文件是 `nss_export.c`，不是 `nss.c`**；`991` 新建它，`999` 给它加 mesh 分支） |
| mesh vif 不带 `IEEE80211_TX_CTL_HW_80211_ENCAP` / `OFFLOAD_ENCAP_ENABLED` ⇒ `eth_encap=false` ⇒ 转换必然执行 | ✅ 补丁集里没有任何一处设置该标志；`999` 的实测注释（`fc=0x4288`、Mesh Control、`addr3/addr4`）证明 mesh 帧到这里时确实是 802.11 格式 |
| `999Q` 把 vdev 设 native wifi（type 1），却收到 802.3 帧 ⇒ 固件按 802.11 解析 | ✅ `ATH11K_NSS_MESH_ENCAP_TYPE/DECAP_TYPE = 1`（vendor `ATH11K_HW_TXRX_NATIVE_WIFI`），而送过去的是 14 字节以太头 |
| vendor 不转换：`ath11k_nss_tx()` 读 `ath11k_dp_tx_get_encap_type()`，mesh 得 NWIFI，与 `arvif->nss.encap` 一致，直接进固件 | ✅ 大方向成立（`199-003` 把该函数导出为非 static，`199-002` 基座的 `ath11k_nss_tx()` 里 mismatch 才 `goto drop`）；细节见下 |

### 三处需要修正的细节

1. **`ieee80211_get_DA/SA` 丢掉 addr3/addr4 是 `991` 原版的行为，`999` 已经修过。** 当前分支
   `ath11k_nss_80211_to_8023(skb, mesh)` 的 mesh 分支按 AE 取 `eaddr1/eaddr2`、`addr3/eaddr1`、
   `addr3/addr4` 或 `addr1/addr2`，并把 `meshlen`（6/12/18）一起 `skb_pull`。所以不是取址 bug，
   **是转换本身不该对 mesh 帧发生**——转换的输出（以太头）与 native-wifi vdev 不相容。
2. **vendor 也不是严格"原样"进固件。** `199-002` 基座的 `ath11k_nss_tx()` 对非 ETHERNET、
   非 RAW 的 `encap_type` 会调 `ath11k_nss_tx_encap_nwifi(skb)`：QoS data 帧去掉 2 字节
   QoS ctl 并清 `IEEE80211_STYPE_QOS_DATA`。**2026-12-12 刷机前复核推翻了"生产路径是
   `goto send`"的推测**：`ath11k_dp_tx_get_encap_type()`（Linux 主线 `dp_tx.c`）在
   `ATH11K_FLAG_RAW_MODE` 未置、且 `IEEE80211_TX_CTL_HW_80211_ENCAP` 缺失时**必返回
   `HAL_TCL_ENCAP_TYPE_NATIVE_WIFI`**，mesh vif 正是这种帧；`goto send` 只对
   ETHERNET 生效，与 `frame_mode` 无关。所以 vendor 在生产路径上确实去 QoS ctl。
   ⇒ 补 `999S`，见下。
3. **`ath11k_nss_is_mesh()` 在这里不可用**：它是 `nss.c` 的 `static` 函数，而
   `ath11k_nss_dp_tx()` 在 `nss_export.c`（两个编译单元），直接调用会编译失败。
   `999` 的 mesh 分支在同一文件里用 `arvif->vif->type == NL80211_IFTYPE_MESH_POINT`，
   `999R` 沿用这个判断。

### 落地：`999R`

`if (!eth_encap)` → `if (!eth_encap && !mesh)`，`mesh` 由 vif type 得出。转换保留给
它原本服务的对象：encap offload 打开时 mac80211 仍以 802.11 数据帧送来的控制端口帧（EAPOL）。
其余 vendor 对齐（四类回调、native wifi 命令、`dev_queue_xmit` 闭环、生产 TX）不变。

验证：14 个补丁按 `LC_ALL=C ls` 顺序重放后 `nss.c` 与修改前字节一致；`999R` 能应用到
按 `991`→`996`→`997`→`999` 重建的 `nss_export.c`，结果与手工编辑树字节一致；
CI 断言（含"不得调用 `ath11k_nss_is_mesh`"）本地整体回放通过。

### 补齐 native-wifi 的最后一步：`999S`

`999R` 只让帧保持 802.11，但 `991` 的 `nss_export.c` 从来没有 `199-002` 的
`ath11k_nss_tx_encap_nwifi()`（它是按"进来的帧已是 802.3"写的）。于是 mesh 帧会带着
mac80211 的 QoS ctl 交给一个 NSS 自己插 QoS ctl 的 vdev，Mesh Control 头整体错 2 字节，
与旧分支上"路径表里出现 `08:00:45:xx` 之类垃圾"是同一类偏移错误。

`999S` 把 vendor 的 helper **逐字搬过来**，并只在 `mesh`（vif type 判定，同 999R）时，
在 `ath11k_nss_tx()` 之前调用：

```c
if (mesh)
        ath11k_nss_tx_encap_nwifi(skb);
```

Ethernet vdev 路径一字未动。验证：15 个补丁按 `LC_ALL=C ls` 顺序重放 `nss.c` 字节一致；
`999S` 应用到按 `991`→`996`→`997`→`999`→`999R` 重建的 `nss_export.c` 通过，
`@@` 头经 `/tmp/recount.py` 从体反算校验，CI 断言本地回放通过。

### 构建处置

`48926850305`（`dfbd4c0`，无 999R）当时已在 Build 阶段，固件必然带这个冲突 ⇒ 已 cancel。
`48930162442`（`6f66234`，有 999R 无 999S）dispatch 后 2 分钟内查证了上面的
`ath11k_dp_tx_get_encap_type()` 语义，判断这一版仍会带错 2 字节的帧 ⇒ 在编译刚起步时
cancel，避免浪费一次刷机。**新构建见本文件末尾的"当前验收构建"**（含 999S）。
后台流水线指向它，完成后自动取 rc3000v2 镜像、刷 `.2` → `.1`、跑验收测量。

### 当前验收构建

`48930948080`（`0ec8fa6`，含 999S），2026-12-12 12:28 CST dispatch，
head 与 `verify/mesh-vendor-port` 一致。

## 四项剩余差异的逐条核验（12:36，构建 `48930948080` 已过断言步骤）

### 2. meshmgr handle 创建时机 —— 成立，但本分支首轮验收不受影响
- vendor `0002`：`ath11k_nss_vdev_create()` 的 `MESH_POINT` 分支依次
  `ath11k_nss_mesh_alloc_register()`（config msg + `nss_wifi_meshmgr_if_create_sync()`）、
  `ath11k_nss_vdev_configure()`、`ath11k_nss_mesh_obj_assoc_link_vap()`、
  MCBC 例外、debugfs、mpp timer（2 s 首跑）；`ath11k_nss_vdev_up()` 里只有
  `nss_wifi_meshmgr_if_up()`，`vdev_down()` 只有 `if_down()`，handle 直到
  `ath11k_nss_vdev_destroy()`（remove_interface）才析构。
- 本分支：`991` 的 `mac.c` 在 `enable_beacon` 成功末尾、`ath11k_mac_update_vdev_chan()`
  的信道切换后调 `ath11k_nss_vdev_up()`；`9991/998` 的 `ath11k_nss_mesh_up()`
  一次做 create + assoc + if_up + `ieee80211_mesh_path_offld_resync()` + dump，
  `ath11k_nss_mesh_down()` 则 `if_down()` 后**连 handle 一起 destroy**（`998` 为规避
  netdev 引用计数卡死而有意如此）。
- ⇒ **handle 生存期：vendor = add_interface→remove_interface；本分支 =
  beacon 起→beacon 停，每次 down/up 都重建固件表**。正常启动（vdev_up 早于
  beacon→plink→HWMP）确实不出错；`wifi reload`/hw-restart 才错开：402 flush 主机表、
  rebuild 时 404/9991 的 resync 补推，但补推发生在 `mesh_up()` 末尾，空窗期靠
  `MPATH_NOT_FOUND_EXC → PREQ → ADD` 闭环自愈。`999M`/404 那套"ADD 发给不存在的表"
  的判断根子就在这条时序没有对齐，不是单纯缺一个 resync。
- 信道切换是个例外：991 只调 `vdev_up()` 不调 `vdev_down()`，`mesh_up()` 的
  `if (arvif->nss.mesh_up) return;` 让它成为 no-op ⇒ 不会重建 handle。
  此轮先不动架构（首轮判据是冷启动后的 ping），若数据面通了再单独对齐生存期。

### 3. mesh obj data cb 的 `metadata_type` 判别 —— 成立，但当前是死分支
vendor `ath11k_nss_mesh_obj_vdev_data_receive()` 在
`arvif->nss.metadata_type == NSS_WIFI_MESH_PRE_HEADER_80211` 时读
`skb->data - sizeof(nss_wifi_mesh_per_packet_metadata)` 并**一律丢包**；否则
`ath11k_nss_deliver_rx(..., true, 0, napi)`。本分支
`ath11k_nss_mesh_data_cb()` 无判别，直接 `ath11k_nss_rx_deliver()`。
`998` 的 `ath11k_nss_mesh_mpath_add()` 把 `msg->metadata_type` 设成
`NSS_WIFI_MESH_PRE_HEADER_NONE`，config msg 不带 `...METADATA_ENABLE_VALID`，
且我们的 `struct arvif_nss` **根本没有 `metadata_type` 字段**、也没有 vendor 那个
`debugfs metadata_type` 写入口 ⇒ 没有任何路径能把固件切到 802.11 preheader，
补上也只会走 `else`。结论：校验确实缺，但风险等级"低"的判断正确。

### 4. 9 类事件 / 60 s 老化 —— 数字要修正为 8 vs 9
- vendor `ath11k_nss_mesh_event_cb`：9 个 case（含 `PATH_TABLE_DUMP`、
  `PROXY_PATH_TABLE_DUMP`）。本分支 `998` 7 个，**`9991`/`999Q` 又补了
  `PATH_TABLE_DUMP`** ⇒ 现在是 8，只缺 `PROXY_PATH_TABLE_DUMP`。
- 缺的这个 case 与 `mpp_expiry_timer`（`ATH11K_MPP_EXPIRY_TIMER_INTERVAL_MS
  = 60 * MSEC_PER_SEC`，2 s 首跑）是一对：timer 发
  `nss_wifi_meshmgr_dump_mesh_proxy_path()`，dump 回来后对
  `time_diff <= 60 s` 的条目调 `mesh_nss_offld_proxy_path_exp_update()` 刷新主机 mpp
  过期时间。只影响 10 分钟量级的代理表老化，**不参与首轮单播数据面**。
- 文档 §5.4 只声明了 60 s timer 未搬，**没有**单独声明
  `PROXY_PATH_TABLE_DUMP` 未搬；§三表格里的"7 类事件"也应更新为"7 + 1"。
  这两处文字待补，代码有意留到数据面通后再加。

### 5. 991 换掉 199-002/199-003 —— 前提成立，缺口已由 999R + 999S 补上
`991` 的补丁集里确实既无 `ath11k_dp_tx_get_encap_type()` 也无
`ath11k_nss_tx_encap_nwifi()`，只有 `nss_export.c` 里单向的
`ath11k_nss_80211_to_8023()`（为 AP + `frame_mode=2` 的控制端口帧写）。
`999R` 给 mesh 加了"不转换"这一支，`999S` 逐字搬来 native-wifi 的
QoS ctl 剥离 ⇒ 这条上游原因在当前构建里已闭环；`docs` §5.1 的"我们没有
ath11k_nss_tx_encap_nwifi()"一句已过时，需要改成"以 999S 等价补上"。

## 构建 `48930948080` 失败根因与修复（13:26–13:31）

**症状**：step 14 Build 在 05:26Z（12:26 CST，约 57 分钟）失败：
```
.../ath11k/nss.c:34:10: fatal error: nss_wifi_meshmgr.h: No such file or directory
   34 | #include <nss_wifi_meshmgr.h>
make[1]: *** [package/Makefile:188: package/kernel/mac80211/compile] Error 1
```
前置的 vendor-port 断言（step 10）与包检查（11）都成功了 —— 断言只查 999P/Q/R/S 的**源码内容**，
没有查 998 的**构建前提**，所以放过了一个从干净基线切分支就带进来的缺口。

**根因**：`998` 的 `nss.c` 包含 `<nss_wifi_meshmgr.h>`，这个头属于 `qca-nss-clients`，不在
`qca-nss-drv` 的 exports 里。分支从 main `3d5e554`（干净基线）切出时，`0001` 的
`NSS_CFLAGS` 只剩 `-I.../qca-nss-drv`；而 mesh 分支的 `3e8e1fe` 早已把它扩成两行、
给 `KernelPackage/ath11k` 加了 `+kmod-qca-nss-drv-wifi-meshmgr`（保证 InstallDev 先跑），
并在 config seed 里选了该模块。vendor-port 重建时这些**构建/包层改动没有一起带来**。
同一批漏掉的还有 `1c1cf47` 的 wpad-mesh 换包：没有它，即使编译过了，运行时也没有
`CONFIG_MESH` 的 wpad，802.11s 起不来。

**修复**（都用 mesh 分支已验证过的原样改动，不新发明机制）：
- `openwrt/0001-cmcc-pz-l8-nss.patch`：`NSS_CFLAGS` 加 `qca-nss-clients` staging 目录、
  `ath11k` 依赖加 `+kmod-qca-nss-drv-wifi-meshmgr` 的同名模块、`cmcc_pz-l8` 的
  `DEVICE_PACKAGES` 换成 `-wpad-basic-mbedtls wpad-mesh-mbedtls`；改后与 mesh 分支
  的 0001 **逐字节一致**（hunk 计数同步改为 18/8）。
- `openwrt/0002-h3c-magic-nss.patch`：四个 H3C profile 同样换 wpad，与 mesh 分支一致。
- `config/cmcc_pz-l8.config`、`config/h3c_magic.config`：各补
  `NSS_DRV_WIFI_MESH_ENABLE`、`kmod-qca-nss-drv-wifi-meshmgr`、`MAC80211_MESH` 三行，
  与 mesh 分支一致。
- `scripts/setup.sh`：seed 校验补前两个符号，与 mesh 分支一致。
- CI：vendor-port 步骤新增 NSS_CFLAGS / meshmgr 依赖断言（就是这次缺失的两条）；
  包检查步骤新增三个 `=y` 符号、`wpad-mesh-mbedtls=m`、五个 profile 的 wpad 换包检查；
  多 profile pass 里删除显式的 `wpad-mesh-mbedtls=y`，让它按 MODULE_DEFAULT 重算成 `=m`。
  以后这类"干净基线漏带构建前提"会在 2 分钟内被挡住，而不是一小时后才暴露。

**本地复核**：YAML 可解析；`assert_local.sh` 全部通过；15 个 ath11k 补丁重放后
`nss.c` 与上一轮字节一致；`999S` 在重建的 `nss_export.c` 上仍可干净应用。

## 构建 `48936613602` 失败根因与修复（14:28–14:32）

**症状**：step 14 Build 在 06:27Z（14:27 CST，约 56 分钟）失败，前置断言仍全绿：
```
ath11k/nss.c:2715:21: error: 'struct ath11k_nss_soc' has no member named 'mesh_nss_offload_enabled'
ath11k/nss.c:2793:21: error: 'struct ath11k_nss_soc' has no member named 'mesh_nss_offload_enabled'
make[1]: *** [package/Makefile:188: package/kernel/mac80211/compile] Error 1
```

**根因**：与上一轮同类 —— 干净基线切分支时只重建了驱动补丁，没带来 mesh 分支 `991`
已经加过的驱动内前提。mesh 分支的 `991` 在 `struct ath11k_nss_soc` 里定义了
`mesh_nss_offload_enabled`，在 `ath11k_nss_event_cb()` 里接收
`NSS_WIFILI_SEND_MESH_CAPABILITY_INFO` 回复、在 setup 里调
`ath11k_nss_query_mesh_capability()`，并把 RX 的 `ieee80211_data_to_8023_exthdr()`
iftype 按 ToDS/FromDS 分开。vendor-port 的 `991` 没有这些：`998` 三处直接读这个成员，
编译必然失败；即使只补一个空成员，flag 永远为 false，`SUPPORTS_MESH_NSS_OFFLOAD`
也不会置位。

**修复**：`991` 用 mesh 分支版本逐字节替换（六处 mesh 前提一次带回）；CI vendor-port
步骤新增四条断言（成员定义、query helper、回复记录、setup 调用），本地回放也已同步。
复核：补丁全集重放成功，回放树里 flag 的定义/赋值/三处引用齐全；`999S` 仍可在
`991→996→997→999→999R` 重建的 `nss_export.c` 上干净应用；YAML 可解析；
对 998/999* 引用的 43 个 `ath11k_nss_*` 符号做静态核对，除 `999S` 自己新增的
helper 外全部有定义。

## 首次“刷机验收”无效：镜像选错 + sysupgrade 未重启（15:31–15:45）

构建 `48941940462` 本身 **completed success**（step 1–28 全绿），但第一次自动流水线报出的
验收数据**全部来自旧固件**，不能作为结论：

- `/tmp/fetch_fw.sh` 传入的正则 `rc3000.*sysupgrade` 同时命中 v1-HW-B、v2-HW-A、v3-HW-C
  三个镜像，`/tmp/zremote.py` 逐个写同一个 `$IMG`，最后留下的是 **rc3000v3-HW-C**。
- `flashj.sh` 只等"5 秒内设备能 ping 通"就算刷机成功；实际两台 `/tmp/su.log` 都是
  `Device h3c,magic-rc3000-v2 not supported by this image / Image check failed`。
  设备 `uptime` 刷前刷后都约 4:40，**根本没重启**，运行时 `nss_offload_mask=2` 也是刷机前
  手工设的旧值（新镜像 `/etc/modules.d/34-ath11k-nss` 里是 mask=3）。
- 验收脚本查的是 `phy0-mesh0`，而本板 mesh 实际在 **5 GHz 的 `phy1-mesh0`**（两台都是），
  所以 `iw mpath dump` 报 `No such device`；10 ping 0/10 也不能归咎于新固件。

**已修流水线**（只改 `/tmp` 脚本，不涉及固件源码）：
- 镜像正则改 `rc3000v2-HW-A.*sysupgrade`，只下载硬件匹配的 v2 镜像。
- `flashj.sh` 刷前记录 `/proc/uptime`，刷后检查 `/tmp/su.log` 的失败字样，并**必须等到
  uptime 归零且 board_name 为 `h3c,magic-rc3000-v2`** 才判成功，否则报错退出。
- 验收脚本全部改用 `phy1-mesh0`（含 debugfs 路径 `phy1/netdev:phy1-mesh0/nss_mesh`），
  并在测量前等 plink `ESTAB`；这样重启后 mask=3 的卸载数据路径才是真实验收对象。

修正后流水线已重跑（同一 run 的成功构建，不需要重新编译）。
