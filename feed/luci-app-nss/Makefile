# SPDX-License-Identifier: GPL-2.0-only
#
# The NSS offload status page: Status -> NSS Offload renders 'nss-status -j'.
#
# Ported from Quens/IPQ50XX-OpenWrt-NSS (c3po-tag-8021q).  Two deliberate
# differences, both because this tree runs the older nss-dp data plane rather
# than the dwmac/dsa glue that repository uses:
#
#   * the state verdict no longer comes from the glue's fw_mask file (it does
#     not exist here, so it read as 0x0 and pinned the badge to "host stack"
#     even while the firmware was forwarding).  It is now "driver loaded +
#     N2H heartbeat advancing", which are both real signals on this board;
#   * the per-port and DSA tables are not rendered - nss-dp exposes no
#     firmware port map and the switch stays with qca-ssdk, not DSA.
#
# nss-status and functions.sh ship inside this package's root/ instead of
# depending on nss-tools-dwmac: that package carries nss-dwmac.init, nss-up and
# nss-wedge-watch, and those would fight this tree's own /etc/init.d/nss-offload
# over who loads and unloads the NSS modules.

include $(TOPDIR)/rules.mk

PKG_VERSION:=1.0
PKG_RELEASE:=1

LUCI_TITLE:=LuCI status page for NSS offloading
LUCI_DESCRIPTION:=Status -> NSS Offload: renders 'nss-status -j' (firmware \
 state, NSS core load, ECM acceleration counts, Wi-Fi offload counters and SQM \
 shaper health).
LUCI_DEPENDS:=@TARGET_qualcommax_ipq50xx +luci-base
LUCI_PKGARCH:=all

PKG_LICENSE:=GPL-2.0-only

include $(TOPDIR)/feeds/luci/luci.mk

# call BuildPackage - OpenWrt buildroot signature
