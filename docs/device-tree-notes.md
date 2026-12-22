# C8816D Android 4.4.4 (CM-11.0) 设备树骨架

> 本目录是**按 C8816D 真机实测数据修正过的** CM-11.0 设备树骨架。
> 基线：`moetayuko/android_device_huawei_c8816 @ cm-11.0`（原始文件存于 `upstream-reference/`）
> 所有修正项都标注了实测来源；**未经验证的假设均已标记为 TODO，未当作事实**。

---

## 1. 目录布局（对应 AOSP/CM 源码树）

```
cm11-c8816d/
├── device/huawei/c8816d/            -> 放入 <CM源码>/device/huawei/c8816d/
│   ├── Android.mk
│   ├── AndroidProducts.mk
│   ├── AndroidBoard.mk
│   ├── BoardConfig.mk               ★ 已用实测分区表修正
│   ├── BoardConfigVendor.mk
│   ├── cm.mk                        ★ PRODUCT_DEVICE := c8816d
│   ├── device_c8816d.mk
│   ├── mkbootimg.mk                 （与上游一致，带 --dt）
│   ├── system.prop                  ★ 与真机 getprop 逐项核对
│   ├── dt.img                       ← 占位，需内核构建产出
│   ├── kernel                       ← 占位，需内核构建产出
│   ├── include/linux/{ion.h,msm_ion.h,msm_mdp.h}   （上游原样，尺寸已核对）
│   ├── ramdisk/
│   │   ├── fstab.qcom               ★ 与本机挂载表一致
│   │   ├── init.target.rc
│   │   ├── init.qcom.*.sh  (9 个)   （上游原样，尺寸已核对）
│   │   ├── ueventd.qcom.rc          （上游原样）
│   │   └── tp/1191601.img           （触摸固件，上游原样）
│   └── recovery/
│       └── res/images/540x960/      ← 待放入 recovery 图标资源
├── vendor/huawei/c8816d/            -> 放入 <CM源码>/vendor/huawei/c8816d/
│   ├── Android.mk
│   ├── BoardConfigVendor.mk
│   ├── c8816d-vendor.mk
│   ├── c8816d-vendor-blobs.mk       ★ 4.4 RIL 栈落位清单
│   └── proprietary/                 ← 待放入闭源库（来源见下）
└── upstream-reference/              只读对照，不参与编译
```

---

## 2. 相对上游的改动清单（逐项有依据）

| # | 文件 | 改动 | 依据 |
|---|---|---|---|
| 1 | `BoardConfig.mk` | **四个分区尺寸全部替换**：上游把 boot/recovery/system/userdata 全写成占位值 `0x105c0000`（≈262 MB），且自注"需按真机修正" | 本机 `/proc/partitions` + `/dev/block/platform/msm_sdcc.1/by-name/` |
| 2 | `BoardConfig.mk` | **新增** cache/cust/persist/modem/oeminfo/misc/log 七个分区尺寸 | 同上 |
| 3 | `BoardConfig.mk` | `TARGET_BOOTLOADER_BOARD_NAME` 由 `c8816` → **`c8816d`** | 真机 `ro.product.device=hwC8816D` |
| 4 | `BoardConfig.mk` | 新增 TODO：`TARGET_USES_QCOM_BSP := true` **存疑**（该机 MDSS 无 overlay）；`TARGET_CPU_VARIANT := krait` **存疑**（真机为 Cortex-A7 `0xc07`） | AnClark commit `87c7bac`；本机 `/proc/cpuinfo` |
| 5 | `cm.mk` | `PRODUCT_DEVICE/NAME/MODEL` → `c8816d` / `cm_c8816d` / `HUAWEI C8816D` | 真机 `ro.product.model` |
| 6 | `device_c8816d.mk` | 新增：`ro.telephony.default_network=4`、`telephony.lteOnCdmaDevice=0`、`ro.cdma.home.operator.numeric=46003`、`persist.radio.multisim.config=dsds`、`ro.config.dsds_mode=cdma_gsm` | 真机 `getprop` |
| 7 | `fstab.qcom` | 保留上游挂载语义，**加注实测印证**（`msm_sdcc.1→sdcard0:25`、`msm_sdcc.2→sdcard1`） | 真机 `/proc/mounts`（`/dev/block/vold/179:25 -> /storage/sdcard0`） |
| 8 | `system.prop` | 基线取自上游（其 RIL/存储项与真机逐项吻合）；补注 `ro.telephony.default_network=4`、强制 fb 路径三项 | 真机 getprop；AnClark commit `87c7bac` |
| 9 | `vendor/.../c8816d-vendor-blobs.mk` | **新建**：按 4.4 树声明路径固化 RIL 栈落位 | `Project-Satori/android_vendor_huawei_c8816` 的 `blobs.mk` + 本次逐字节比对 |
| 10 | 全部 `init.qcom.*.sh` / `ueventd.qcom.rc` / `tp/1191601.img` / `include/linux/*.h` | 上游原样，**逐文件尺寸核对通过**（见 §5） | 上游 git tree 声明尺寸 |

---

## 3. 4.4 RIL 栈落位（本骨架最关键的部分）

依据 `C8816D-4.4专有库比对报告.md` 的实测结论，闭源库分三类处理：

### A. 用 4.4 版（**必须替换**）

| 文件 | 真机 4.3 | 4.4 版 | 落位 |
|---|---|---|---|
| `libril-qc-qmi-1.so` | 4,351,388 B | **4,080,856 B** | `/system/vendor/lib/` |
| `libqmiservices.so` | 75,924 B | **71,828 B** | `/system/vendor/lib/` |
| `qcrilhook.jar` | **313 B（空壳）** | **46,222 B** | `/system/framework/` |
| `imslibrary.jar` | 313 B | 4,257 B | `/system/framework/` |
| `camera.msm8610.so` | 386,588 B | 378,396 B | `/system/lib/hw/` |

### B. 同尺寸重编（用 4.4 版，接口一致）

`libdiag.so`、`libdsi_netctrl.so`、`libqmi.so`、`libnetmgr.so`、`libqmi_client_qmux.so`、`libqmi_common_so.so`、`libcneconn.so`、`libcneapiclient.so`、`libcneutils.so`、`libdsucsd.so`、`libqmi_csvt_srvc.so`
→ 全部落 `/system/vendor/lib/`

### C. 与真机字节完全相同（**可沿用真机现役文件**）

`libril.so`(39,496)、`librilutils.so`(5,128)、`libril-qcril-hook-oem.so`(5,076)、`libdsutils.so`(33,956)、`libdsnetutils.so`(21,616)、`libqmi_csi.so`(17,600)、`libcneqmiutils.so`(5,220)、`libqmi_encdec.so`(13,268)、`libqmi_nv_api.so`(5,176)

### 落位规则（易踩坑）

真机上 **`/vendor` 是 `/system/vendor` 的符号链接，不是独立分区**（实测）。
且 `libqmi_nv_api.so` 真机实际位于 **`/system/lib/`**（不是 `vendor/lib`）——4.4 树的清单也如此声明。

### 图形 HAL 的重要提示

4.4 专有库树里**不含** `gralloc.msm8610.so` / `hwcomposer.msm8610.so` / `copybit.msm8610.so`（清单里唯一的图形件是 `libgsl.so`）。
→ 说明 CM-11 路径下这三个 **从 CAF 源码编译**。真机现役的这三个文件经查是 CAF 产物（依赖列表标准），与此判断一致。

---

## 4. 构建前必须补齐的缺口（**未完成项，不要当成已就绪**）

> 更新：**本轮完成 D 项后，ramdisk 侧缺口已全部补齐**（第 5、9 项）。
> 剩余缺口分两类：**需编译环境**（第 1、6、10 项）与**需取二进制**（第 2、3 项）。

| # | 缺口 | 状态 | 说明 |
|---|---|---|---|
| 1 | `kernel` + `dt.img` | ❌ 待构建 | 需从内核仓构建。**建议基线**：`AnClark/android_kernel_huawei_c8816`。当前为占位文本。<br>**⚠️ DTS 裁剪务必用 C8816D 自己的清单**：C8816D 的 DTB 已确证为 `huawei-g620d-va-v2.dtb`（board-id 8018，唯一带 `fac,product_name="HUAWEI C8816D"`）。<br>不能照抄 `omni-8.1-twrp` 分支——那份**注释掉了 g620d-va-v2**。可用裁剪片段：`kernel-patches/Makefile.boot.msm8610-c8816d-trimmed.fragment`（保留 1 个 → dt.img 约 **149,504 B**，省 96.5%）。详见 [DTS 裁剪方案](../C8816D-DTS裁剪方案.md) |
| 2 | `proprietary/` 实体库 | ❌ 待拉取 | 本骨架只写了清单，未放二进制。需从 `Project-Satori/android_vendor_huawei_c8816` 拉取（约 43 MB，含 RIL/图形/音频/摄像头） |
| 3 | `recovery/res/images/540x960/` | ❌ 待取 | recovery 图标资源（上游有 15 个 png）。**`fastboot boot` 试启动不需要它，可后置** |
| 4 | `overlay/` | ⚪ 可选 | 产品覆盖层（`device_c8816d.mk` 已引用）。缺失通常不阻塞构建 |
| 5 | ~~`configs/media_codecs.xml`、`media_profiles.xml`~~ | ✅ **已完成** | 已从真机 `/system/etc/` 取回（7,716 / 13,806 B），放入 `configs/` |
| 6 | 内核配置与补丁 | ❌ 待应用 | 见 `C8816D-内核补丁与配置清单.md`。要点：需开 `CONFIG_SECURITY`、`CONFIG_SECURITY_SELINUX`、`CONFIG_EXT4_FS_SECURITY`，并 cherry-pick `87c7bac`（MDSS fb mmap）与 `e499b75`（mmap_rnd_bits）。现成片段：`device/huawei/c8816d/kernel-config-4.4.fragment`。<br>**注意**：`CONFIG_ANDROID_BINDER_IPC_32BIT` **不适用**于本机（32 位内核 + 32 位 userspace） |
| 7 | `TARGET_USES_QCOM_BSP` 取值 | 🔶 待实测 | 该机 MDSS 无 overlay，很可能需要 `false`。当前写 `true` 并标注存疑 |
| 8 | SELinux 策略 | ❌ 待处理 | 本骨架未含 `device/qcom/sepolicy`。真机内核连 LSM 框架都未编译 |
| 9 | ~~`ramdisk/init.qcom.rc` 的最终版~~ | ✅ **已完成** | 已采纳真机版并补齐全部 ramdisk init 文件，见 §4.1 |
| 10 | **构建环境** | ❌ **当前最大阻塞项** | 本机**无 C 编译器、无 make、无 perl、无交叉编译器**。详见 §4.2 |

### 4.1 ramdisk 侧已补齐（本轮完成，含一处关键修正）

**⚠️ 修正**：本 README 早先把 `ramdisk/init.target.rc` 当作"骨架"自造了一份（931 B）。**那是错的** ——
真机 `init.target.rc`（5,375 B）定义了 C8816D 赖以工作的关键内容，自造版会把这些**全部丢失**。现已改为采纳真机版（9,057 B，含注释）。

真机 `init.rc` 的 import 链（从 boot.img ramdisk 核实）：

```
import /init.usb.rc
import /init.${ro.hardware}.rc     -> /init.qcom.rc  ->  import init.target.rc
import /init.trace.rc                                       ->  import init.qcom.spec.switch.rc
import /init.hw.debug.rc
```

因此下列文件**全部取自真机 boot.img ramdisk**，现已就位于 `ramdisk/`：

| 文件 | 大小 | 来源 | 处理 |
|---|---|---|---|
| `init.qcom.rc` | 22,892 B | 真机原样 | 直接采用（风险见 §4.1.1） |
| `init.target.rc` | 9,057 B | 真机 + **4 处改动** | 逐条标注，见文件内注释 |
| `init.usb.rc` | 18,517 B | 真机原样 | 真机 init.rc 直接 import |
| `init.qcom.spec.switch.rc` | 2,252 B | 真机原样 | 被 init.target.rc import；内容为 CMCC 定制与废弃服务，全 disabled |
| `init.trace.rc` / `init.hw.debug.rc` | 1,795 / 1,913 B | 真机原样 | 真机 init.rc 直接 import |
| `fstab.qcom` | 6,320 B | **合并版** | 真机选项 + CM 必需的 /boot /recovery /misc + SD 卡 voldmanaged |
| `ueventd.qcom.rc` | 8,507 B | 上游 CM | 尺寸已核对 |
| `init.qcom.*.sh`（9 个） | — | 上游 CM | 逐个核对尺寸一致 |

**为什么必须用真机 `init.target.rc`** —— 它含这些 CM 不知道的设备设置：

```
mount vfat .../modem /firmware ro ...   # modem 固件分区（设备实测 96 MB：adsp/modem/wcnss/mba）
write /sys/block/zram0/disksize 192M    # 设备实测 zram0 196,608 KB、swap 在用
symlink /storage/sdcard0 /sdcard        # 双 SD 结构的挂载点
service qcamerasvr /system/bin/mm-qcamera-daemon    # 摄像头（驱动 ov8850）
service thermal-engine / mpdecision / qseecomd / time_daemon / adsprpcd / wcnss-service
```

上述 7 个服务的可执行文件**已逐个核实存在于设备 `/system/bin`**。

**`init.target.rc` 相对真机的 4 处改动**（均有实测依据）：

| # | 改动 | 依据 |
|---|---|---|
| 1 | `import init.qcom.spec.switch.rc` | 内容为 CMCC 定制（carrier_switcher 已被上游注释）+ 废弃 backup 服务；为满足 import 仍提供该文件 |
| 2 | 删除 `on fs` 的 `mount_all fstab.qcom` | CM 的 init.rc 会自行 mount_all，重复挂载冲突 |
| 3 | 删除 `start test_diag` | 设备实测 `/system/bin/test_diag` **不存在** |
| 4 | 删除 `insmod /system/lib/modules/adsprpc.ko` | 设备实测该 `.ko` **不存在**（内核 `CONFIG_MSM_ADSPRPC=y` 内建） |

### 4.1.1 ⚠️ 已知风险：真机 `init.qcom.rc` 是高通通用模板

该文件引用 39 个可执行文件，其中 **11 个在设备上不存在**：

```
charger, rmt_storage, amploader, battery_monitor, diag_mdlog,
exe-ims-regmanagerprocessnative, hdmid, hvdcp, profiler_daemon,
sensors.qcom, ssr_diag
```

佐证：设备 106 个 `.ko` 中**只加载了 `wlan` 一个**；`qce.ko`、`adsprpc.ko` 均不存在。
init 对无法启动的服务**仅记日志、不致命**，故仍采用真机版（保真优先）。

**若首启出现大量服务报错**，备选：改用 CM 自带的 `init.qcom.rc`
（`device/qcom/common/rootdir/etc/init.qcom.rc`），**但保留本目录的 `init.target.rc`**（后者才是本设备真正必需的）。

### 4.1.2 `fstab.qcom` 合并结果

| 分区 / 项 | 本设备树取值 | 来源 |
|---|---|---|
| `/system` | `ro,noload,barrier=1` | 真机 |
| `/cache` | `nosuid,nodev,barrier=1` + `wait,check,continue` | 真机 |
| `/data` | `nosuid,nodev,barrier=1,noauto_da_alloc` + `wait,check,encryptable=footer,continue` | 真机（见下方待确认） |
| `/persist` | 有 | 真机 |
| `/log` | 有 | 真机 |
| `/boot` `/recovery` `/misc` | emmc | 上游 CM（recovery 备份需要） |
| SD 卡 | `voldmanaged=sdcard0:25` / `sdcard1:auto` | 上游 CM |

**待确认**：`/data` 的 `encryptable=footer` 是华为加密格式。保留是因为该分区可能已被加密；
若首启报加密相关错误，改用上游写法 `...,data=ordered,noauto_da_alloc  wait,check,length=-16384`。
**未在 CM-11 上实测过。**

### 4.2 已查证并**排除**的疑似缺口

| 疑似缺口 | 查证结果 |
|---|---|
| `qcom_diag` 组未定义 | **非缺口**。真机 `/system/etc/passwd` 与 `/system/etc/group` 均**不存在**——两者由 Android 构建系统从 `system/core/include/private/android_filesystem_config.h` 生成（bionic/libcutils 侧），CM-11.0 已含 qualcomm 组定义。上游 `ueventd.qcom.rc` 也引用了 `qcom_diag`，BSP 默认提供 |

---

## 5. 一致性核对结果（已通过）

从上游取回的文件，**逐文件与上游 git tree 声明的字节数精确比对**：

| 文件 | 上游声明 | 本地实际 | 结果 |
|---|---|---|---|
| `init.qcom.class_core.sh` | 7439 | 7439 | ✅ |
| `init.qcom.class_main.sh` | 2530 | 2530 | ✅ |
| `init.qcom.early_boot.sh` | 6448 | 6448 | ✅ |
| `init.qcom.factory.sh` | 12131 | 12131 | ✅ |
| `init.qcom.ril.sh` | 3237 | 3237 | ✅ |
| `init.qcom.sh` | 7358 | 7358 | ✅ |
| `init.qcom.ssr.sh` | 4561 | 4561 | ✅ |
| `init.qcom.syspart_fixup.sh` | 3072 | 3072 | ✅ |
| `init.qcom.usb.sh` | 8331 | 8331 | ✅ |
| `ueventd.qcom.rc` | 8507 | 8507 | ✅ |
| `include/linux/ion.h` | 13863 | 13863 | ✅ |
| `include/linux/msm_ion.h` | 14641 | 14641 | ✅ |
| `include/linux/msm_mdp.h` | 22871 | 22871 | ✅ |
| `ramdisk/tp/1191601.img` | 47360 | 47360 | ✅ |
| `fstab.qcom` | 2902 | **3137** | ⚠️ 预期差异：本地增加了实测注释 |

**13/13 个原样文件尺寸精确吻合**，说明取回内容未失真。

---

## 6. 与真机实测的交叉印证（为什么这个基线值得用）

上游 `system.prop` 中的关键项与 C8816D 真机 `getprop` **逐项吻合**：

| 属性 | 上游 | 真机 |
|---|---|---|
| `rild.libpath` | `/vendor/lib/libril-qc-qmi-1.so` | 同 |
| `rild.libargs` | `-d /dev/smd0` | 同 |
| `ril.subscription.types` | `NV,RUIM` | 同 |
| `telephony.lteOnCdmaDevice` | `0` | 同 |
| `ro.use_data_netmgrd` | `true` | 同 |
| `ro.external.sd.path` | `/storage/sdcard1` | 同 |
| `persist.fuse_sdcard` | `false` | 同 |
| `persist.sys.main_storage` | `internal_sd` | 同 |

且设备树的分辨率 `540x960`、`BOARD_KERNEL_CMDLINE`、`PAGESIZE`、`TAGS_OFFSET`、`RAMDISK_OFFSET` 均与真机 boot.img 头部**逐字一致**。

→ 结论：上游设备树正是**为 MSM8610 电信机型**编写的，C8816D 与 C8816 的平台差异主要在分区尺寸与产品标识。

---

## 7. 建议的构建顺序

1. **先解内核**：克隆 `AnClark/android_kernel_huawei_c8816`，切 `omni-8.1-twrp`，按可行性报告第三节补齐配置，构建出 `kernel` + `dt.img`
2. **拉全 blobs**：从 `Project-Satori/android_vendor_huawei_c8816` 取全部 `proprietary/`，按 §3 的三类规则落位
3. **补 §4 的缺口**（recovery 资源、media 配置、overlay）
4. 建立 CM-11.0 源码树，把本目录放入对应位置，`source build/envsetup.sh && brunch cm_c8816d`
5. **先只验证 boot**：产出 `boot.img` 后用 `fastboot boot` 试启动（不改分区），确认能到 BootAnimation
6. 通过后再考虑 recovery 与 system 刷写

---

## 8. 产物校验（本骨架）

```
生成时间：本次会话
基线：moetayuko/android_device_huawei_c8816 @ cm-11.0
真机实测基准：HUAWEI C8816D / C8816DV100R001C92B196 / 3.4.0+
```
