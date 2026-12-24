# Copyright (C) 2014 The CyanogenMod Project
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

# Inherit from those products. Most specific first.
$(call inherit-product, $(SRC_TARGET_DIR)/product/languages_full.mk)
# AOSP base-chain: full_base_telephony -> aosp_base -> full_base -> generic_no_telephony
# -> core -> core_base -> core_minimal -> base -> embedded.mk.
# CM-11 vendor/cm/config/common.mk does NOT inherit these. Without it
# PRODUCT_PACKAGES is missing embedded.mk's init.rc / init.environ.rc and the
# generated ramdisk.img is incomplete (observed: 16 entries, no init.rc).
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)

# The gps config appropriate for this device
$(call inherit-product, device/common/gps/gps_us_supl.mk)

LOCAL_PATH := device/huawei/c8816d

# The locale to use for the build (China Telecom device)
PRODUCT_LOCALES := zh_CN en_US

$(call inherit-product-if-exists, vendor/huawei/c8816d/c8816d-vendor.mk)

DEVICE_PACKAGE_OVERLAYS += $(LOCAL_PATH)/overlay

# ---- 以下属性与 C8816D 真机实测一致（见 upstream-reference/README.md）----
PRODUCT_PROPERTY_OVERRIDES += \
    ro.sf.lcd_density=240

# 双 SD 结构：/storage/sdcard0 = mmcblk0p25，/storage/sdcard1 = mmcblk1p1
# 上游 fstab.qcom 与本机实测一致，保留其语义
PRODUCT_PROPERTY_OVERRIDES += \
    ro.external.sd.path=/storage/sdcard1 \
    persist.sys.main_storage=internal_sd \
    ro.config.hw_sd_swith=true

# ---- Init scripts ----
#
# 说明：以下 init 文件取自 **C8816D 真机 boot.img 的 ramdisk**（非上游设备树）。
# 原因：真机的 init 链是 init.rc -> import /init.${ro.hardware}.rc（=init.qcom.rc）
#       -> import init.target.rc，而 CM 的 init.qcom.rc 不含 C8816D 的设备设置
#       （zram 192M、/firmware 挂载、/sdcard 符号链接、qcamerasvr/thermal-engine/
#        mpdecision/qseecomd 等服务），缺失会导致设备无法正常工作。
#
# 真机 init.rc 的 import 链（已从 boot.img ramdisk 核实）：
#     import /init.usb.rc
#     import /init.${ro.hardware}.rc     -> /init.qcom.rc
#     import /init.trace.rc
#     import /init.hw.debug.rc
# 故 init.usb.rc / init.trace.rc / init.hw.debug.rc 必须一并提供。
#
# init.target.rc 已被采纳并做 4 处改动（见文件内逐条标注）。
# init.qcom.spec.switch.rc 为真机 init.target.rc 所 import；
# 其内容为 CMCC 定制（carrier_switcher 已被上游注释）与废弃的 backup 服务，
# 全部为 disabled，保留仅为满足 import（本文件亦可安全删除）。
#
# ⚠️ 已知风险：真机 init.qcom.rc 是高通通用模板，其中引用了 39 个可执行文件，
#    有 11 个在设备上不存在（charger, rmt_storage, amploader, battery_monitor,
#    diag_mdlog, exe-ims-regmanagerprocessnative, hdmid, hvdcp, profiler_daemon,
#    sensors.qcom, ssr_diag）。init 对无法启动的服务仅记日志、不致命。
#    若首启出现服务相关报错，备选方案是改用 CM 自带的 init.qcom.rc
#    （路径：device/qcom/common/rootdir/etc/init.qcom.rc）并保留本目录的
#    init.target.rc —— 后者是本设备真正必需的。
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/ramdisk/fstab.qcom:root/fstab.qcom \
    $(LOCAL_PATH)/ramdisk/init.qcom.rc:root/init.qcom.rc \
    $(LOCAL_PATH)/ramdisk/init.target.rc:root/init.target.rc \
    $(LOCAL_PATH)/ramdisk/init.usb.rc:root/init.usb.rc \
    $(LOCAL_PATH)/ramdisk/init.trace.rc:root/init.trace.rc \
    $(LOCAL_PATH)/ramdisk/init.hw.debug.rc:root/init.hw.debug.rc \
    $(LOCAL_PATH)/ramdisk/init.qcom.spec.switch.rc:root/init.qcom.spec.switch.rc \
    $(LOCAL_PATH)/ramdisk/ueventd.qcom.rc:root/ueventd.qcom.rc

# ---- 传感器 / 触摸固件 ----
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/ramdisk/tp/1191601.img:system/etc/firmware/1191601.img

# ---- 媒体编解码配置 ----
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/media_codecs.xml:system/etc/media_codecs.xml \
    $(LOCAL_PATH)/configs/media_profiles.xml:system/etc/media_profiles.xml \
    $(LOCAL_PATH)/configs/egl.cfg:system/lib/egl/egl.cfg

# ---- Display HAL (hardware/qcom/display-caf-new, MDP_V3_0_4 / msm8610) ----
PRODUCT_PACKAGES += \
    gralloc.msm8610 \
    hwcomposer.msm8610 \
    copybit.msm8610 \
    memtrack.msm8610 \
    lights.msm8610 \
    libmemalloc \
    liboverlay \
    libqdutils \
    libqdMetaData \
    libqservice \
    libexternal \
    libvirtual

# ---- RIL：属性与真机逐项一致 ----
PRODUCT_PROPERTY_OVERRIDES += \
    rild.libpath=/vendor/lib/libril-qc-qmi-1.so \
    rild.libargs=-d /dev/smd0 \
    ril.subscription.types=NV,RUIM \
    ro.telephony.default_network=4 \
    telephony.lteOnCdmaDevice=0 \
    ro.cdma.home.operator.numeric=46003 \
    persist.radio.multisim.config=dsds \
    ro.config.dsds_mode=cdma_gsm \
    ro.use_data_netmgrd=true

# ---- 时间服务（vendor 树提供 TimeService.apk 与 libtime_genoff）----
PRODUCT_PROPERTY_OVERRIDES += \
    persist.timed.enable=true

$(call inherit-product, frameworks/native/build/phone-hdpi-512-dalvik-heap.mk)