# Copyright (C) 2014 The CyanogenMod Project
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# ============================================================================
#  C8816D 专有库清单（Android 4.4.4 / CM-11.0）
#
#  来源：Project-Satori/android_vendor_huawei_c8816（CM-11.0 专有库树）
#        — 该树的库与 C8816D 真机 4.3 现役库做过逐字节比对
#
#  本文件为【骨架】：只列出已在比对中确认的关键件（RIL 栈 + framework
#  + 图形/Audio/Camera 的代表性件）。完整清单请对照上游原始 blobs.mk，
#  再按本文件标注的版本归属决定每一项取 4.4 版还是沿用真机 4.3 版。
#
#  落位规则（依据真机实测 + 上游清单声明）：
#    4.4 树上标志为 proprietary/vendor/lib/...  ->  /system/vendor/lib/...
#    4.4 树上标志为 proprietary/lib/...         ->  /system/lib/...
#    4.4 树上标志为 proprietary/bin/...         ->  /system/bin/...
#    4.4 树上标志为 proprietary/framework/...   ->  /system/framework/...
#    （注意：真机上 /vendor 是 /system/vendor 的符号链接，非独立分区）
# ============================================================================

PRODUCT_COPY_FILES += \
    vendor/huawei/c8816d/proprietary/vendor/lib/libril-qc-qmi-1.so:system/vendor/lib/libril-qc-qmi-1.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libril-qcril-hook-oem.so:system/vendor/lib/libril-qcril-hook-oem.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libqmi.so:system/vendor/lib/libqmi.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libqmi_cci.so:system/vendor/lib/libqmi_cci.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libqmi_client_qmux.so:system/vendor/lib/libqmi_client_qmux.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libqmi_common_so.so:system/vendor/lib/libqmi_common_so.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libqmi_csi.so:system/vendor/lib/libqmi_csi.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libqmi_csvt_srvc.so:system/vendor/lib/libqmi_csvt_srvc.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libqmi_encdec.so:system/vendor/lib/libqmi_encdec.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libqmiservices.so:system/vendor/lib/libqmiservices.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libnetmgr.so:system/vendor/lib/libnetmgr.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libdsi_netctrl.so:system/vendor/lib/libdsi_netctrl.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libdsnetutils.so:system/vendor/lib/libdsnetutils.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libdsucsd.so:system/vendor/lib/libdsucsd.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libdsutils.so:system/vendor/lib/libdsutils.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libdiag.so:system/vendor/lib/libdiag.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libcneapiclient.so:system/vendor/lib/libcneapiclient.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libcneconn.so:system/vendor/lib/libcneconn.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libcneqmiutils.so:system/vendor/lib/libcneqmiutils.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libcneutils.so:system/vendor/lib/libcneutils.so

# ---- /system/lib（真机上 libqmi_nv_api.so 位于此处，非 vendor/lib）----
PRODUCT_COPY_FILES += \
    vendor/huawei/c8816d/proprietary/lib/libril.so:system/lib/libril.so \
    vendor/huawei/c8816d/proprietary/lib/librilutils.so:system/lib/librilutils.so \
    vendor/huawei/c8816d/proprietary/lib/libqmi_nv_api.so:system/lib/libqmi_nv_api.so \
    vendor/huawei/c8816d/proprietary/lib/libqmi_oem_api.so:system/lib/libqmi_oem_api.so

# ---- /system/bin ----
PRODUCT_COPY_FILES += \
    vendor/huawei/c8816d/proprietary/bin/netmgrd:system/bin/netmgrd \
    vendor/huawei/c8816d/proprietary/bin/qmuxd:system/bin/qmuxd \
    vendor/huawei/c8816d/proprietary/bin/qmiproxy:system/bin/qmiproxy

# ---- /system/framework（qcrilhook.jar 真机为空壳 313 B，必须用本树 46,222 B 版）----
PRODUCT_COPY_FILES += \
    vendor/huawei/c8816d/proprietary/framework/qcrilhook.jar:system/framework/qcrilhook.jar \
    vendor/huawei/c8816d/proprietary/framework/imslibrary.jar:system/framework/imslibrary.jar \
    vendor/huawei/c8816d/proprietary/framework/qcnvitems.jar:system/framework/qcnvitems.jar \
    vendor/huawei/c8816d/proprietary/framework/com.qualcomm.location.vzw_library.jar:system/framework/com.qualcomm.location.vzw_library.jar

# ---- /system/etc/permissions ----
PRODUCT_COPY_FILES += \
    vendor/huawei/c8816d/proprietary/etc/permissions/qcrilhook.xml:system/etc/permissions/qcrilhook.xml

# ---- 图形 / 多媒体（4.4 树提供；注意该树不含 gralloc/hwcomposer，需从 CAF 源码编译）----
PRODUCT_COPY_FILES += \
    vendor/huawei/c8816d/proprietary/vendor/lib/libgsl.so:system/vendor/lib/libgsl.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libC2D2.so:system/vendor/lib/libC2D2.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libOpenVG.so:system/vendor/lib/libOpenVG.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libOpenCL.so:system/vendor/lib/libOpenCL.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libQSEEComAPI.so:system/vendor/lib/libQSEEComAPI.so \
    vendor/huawei/c8816d/proprietary/vendor/lib/libdiag.so:system/vendor/lib/libdiag.so

# ---- App ----
PRODUCT_COPY_FILES += \
    vendor/huawei/c8816d/proprietary/app/TimeService.apk:system/app/TimeService.apk \
    vendor/huawei/c8816d/proprietary/app/com.qualcomm.location.apk:system/app/com.qualcomm.location.apk