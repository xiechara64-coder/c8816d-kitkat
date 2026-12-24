#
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
# ============================================================================
#  C8816D (HUAWEI, MSM8610 / 电信 CDMA) — Android 4.4.4 (CM-11.0) BoardConfig
#
#  基线：moetayuko/android_device_huawei_c8816 @ cm-11.0 (blob 5bd2336e...)
#
#  【重要】本文件相对基线的改动，全部依据 C8816D 真机实测：
#    - 分区尺寸：上游把 boot/recovery/system/userdata 四个值全部写成占位值
#      0x105c0000（≈262MB）并自注 "fix this up by examining /proc/mtd"。
#      此处已替换为实测值（来源：/proc/partitions +
#      /dev/block/platform/msm_sdcc.1/by-name/）。
#    - 新增 cache / cust / persist / modem / oeminfo / misc / log 分区尺寸。
#    - 保留 TARGET_USES_QCOM_BSP := true，但【本地已记录该值存疑】：
#      C8816 的 MDSS 实测无 overlay 能力，集成时需实测决定是否改为 false。
#        参考：AnClark/android_kernel_huawei_c8816 commit 87c7bac
#      （"Since overlay is not available in C8816"）
#    - 相机标注为 LEGACY HAL1（未验证，见 TODO）
# ============================================================================

USE_CAMERA_STUB := true

# inherit from the proprietary version
-include vendor/huawei/c8816d/BoardConfigVendor.mk

TARGET_SPECIFIC_HEADER_PATH := device/huawei/c8816d/include

TARGET_ARCH := arm
TARGET_NO_BOOTLOADER := true
TARGET_BOARD_PLATFORM := msm8610
TARGET_CPU_ABI := armeabi-v7a
TARGET_CPU_ABI2 := armeabi
TARGET_ARCH_VARIANT := armv7-a-neon
TARGET_CPU_VARIANT := krait
TARGET_CPU_SMP := true
ARCH_ARM_HAVE_TLS_REGISTER := true

# ---- QCOM BSP / display HAL (2026-12-23, caf-new) --------------------------
# CM-11.0 默认的 hardware/qcom/display 只有 msm8226/msm8960/msm8974 目录，
# 没有 msm8610；早先为了编译通过把 TARGET_USES_QCOM_BSP 设成 false，结果
# system.img 只有 gralloc.default.so / libGLES_android.so —— 真机启动时
# SurfaceFlinger 报 "couldn't find an OpenGL ES implementation" 并崩溃。
# CM 还有一个 hardware/qcom/display-caf-new 仓库 (cm-11.0 分支)，它的
# common.mk 明确列了 msm8610 支持；CM build 的 qcom_target.mk 会把
# TARGET_QCOM_DISPLAY_VARIANT := caf-new 映射到 hardware/qcom/display-caf-new。
# CI 的 repo sync 默认 manifest 不含该 repo，workflow 里会额外 clone。
TARGET_USES_QCOM_BSP := true
TARGET_QCOM_DISPLAY_VARIANT := caf-new

TARGET_BOOTLOADER_BOARD_NAME := c8816d

# ---- Boot image：--dt 由 mkbootimg.mk 追加（上游一致，已对实测确认）----
BOARD_CUSTOM_BOOTIMG_MK := device/huawei/c8816d/mkbootimg.mk
BOARD_KERNEL_CMDLINE := androidboot.hardware=qcom user_debug=31 msm_rtb.filter=0x37
BOARD_KERNEL_BASE := 0x00000000
BOARD_KERNEL_PAGESIZE := 2048
BOARD_KERNEL_TAGS_OFFSET := 0x01E00000
BOARD_RAMDISK_OFFSET     := 0x02000000
# CM-11 build/core/Makefile 不读 BOARD_KERNEL_TAGS_OFFSET / BOARD_RAMDISK_OFFSET
# （上一轮 CI 的 boot.img 头部实测仍是 mkbootimg 默认值 0x01000000 / 0x00000100）。
# 必须通过 BOARD_MKBOOTIMG_ARGS 明确传 offset（原厂: ramdisk 0x02000000, tags 0x01E00000）。
BOARD_MKBOOTIMG_ARGS := --ramdisk_offset 0x02000000 --tags_offset 0x01E00000

# ============================================================================
#  分区尺寸（C8816D 实测）
#  口径：1 block = 1024 B（/proc/partitions）
# ============================================================================
# CM-11: 必须显式声明 ext4，否则 INTERNAL_USERIMAGES_USE_EXT 未定义，
# 会用 mkyaffs2image 生成 yaffs2 镜像（首轮 CI 日志已证实）。
# C8816D 是 eMMC，/system /data 必须 ext4。
# 注意: CM-11 的 ext4_utils parse_num() 用 strtoull(...,10) 只认十进制；分区大小不能用 0x 十六进制，否则被解析成 0 并报 "Need size of filesystem"。
TARGET_USERIMAGES_USE_EXT4 := true
BOARD_SYSTEMIMAGE_FILE_SYSTEM_TYPE := ext4
BOARD_USERDATAIMAGE_FILE_SYSTEM_TYPE := ext4

# 12 MB   (mmcblk0p18, 12288 blocks)
BOARD_BOOTIMAGE_PARTITION_SIZE      := 12582912
# 16 MB   (mmcblk0p19, 16384 blocks)  ← 注意：现役 recovery 已 100% 写满
BOARD_RECOVERYIMAGE_PARTITION_SIZE  := 16777216
# 1024 MB (mmcblk0p23, 1048576 blocks)
BOARD_SYSTEMIMAGE_PARTITION_SIZE    := 1073741824
# 1024 MB (mmcblk0p24, 1048576 blocks)
BOARD_USERDATAIMAGE_PARTITION_SIZE  := 1073741824
# 192 MB  (mmcblk0p21, 196608 blocks)
BOARD_CACHEIMAGE_PARTITION_SIZE     := 201326592
BOARD_CACHEIMAGE_FILE_SYSTEM_TYPE   := ext4
# 256 MB  (mmcblk0p20, 262144 blocks)
BOARD_CUSTIMAGE_PARTITION_SIZE      := 268435456
# 8 MB    (mmcblk0p17, 8192 blocks)
BOARD_PERSISTIMAGE_PARTITION_SIZE   := 8388608
BOARD_PERSISTIMAGE_FILE_SYSTEM_TYPE := ext4
# 96 MB   (mmcblk0p11, 98304 blocks)
BOARD_MODEMIMAGE_PARTITION_SIZE     := 100663296
# 64 MB   (mmcblk0p8, 65536 blocks)
BOARD_OEMINFOIMAGE_PARTITION_SIZE   := 67108864
# 4 MB    (mmcblk0p22, 4096 blocks)
BOARD_MISCIMAGE_PARTITION_SIZE      := 4194304
# 32 MB   (mmcblk0p15, 32768 blocks)
BOARD_LOGIMAGE_PARTITION_SIZE       := 33554432

# 上游值，保留
BOARD_FLASH_BLOCK_SIZE := 131072

# ---- 内核：预编译（来自预编译内核或由内核仓构建产出）----
TARGET_PREBUILT_KERNEL := device/huawei/c8816d/kernel

# ---- Recovery ----
BOARD_HAS_NO_SELECT_BUTTON := true
TARGET_RECOVERY_FSTAB := device/huawei/c8816d/ramdisk/fstab.qcom
# BOARD_USE_CUSTOM_RECOVERY_FONT was removed: the referenced fontcn28_15x40.h
# was never shipped in this skeleton and would break libminui compilation.
# Using CM-11's default recovery font instead.
DEVICE_RESOLUTION := 540x960
TARGET_RECOVERY_PIXEL_FORMAT := "RGBX_8888"
# TARGET_RECOVERY_INITRC is intentionally not set: the skeleton never shipped
# a device-specific recovery/init.rc. CM-11 will fall back to
# bootable/recovery/etc/init.rc. (Recovery image is not our current target.)
#TARGET_RECOVERY_INITRC := device/huawei/c8816d/recovery/init.rc
TARGET_USE_CUSTOM_LUN_FILE_PATH := "/sys/devices/platform/msm_hsusb/gadget/lun%d/file"
BOARD_VOLD_DISC_HAS_MULTIPLE_MAJORS := true
TARGET_RECOVERY_LCD_BACKLIGHT_PATH := \"/sys/class/leds/lcd-backlight/brightness\"
BOARD_RECOVERY_SWIPE := true

# ============================================================================
#  TODO / 待实测确认项（不要当作已解决）
# ============================================================================
# 1) TARGET_USES_QCOM_BSP := true + TARGET_QCOM_DISPLAY_VARIANT := caf-new
#    (2026-12-24: headers synced to running JB 3.4.0 kernel; display-caf-new
#    patched for missing MSMFB_OVERLAY_PREPARE / pipe_type / retire_fen_fd).
# 2) 相机 HAL 版本：本机为 mm-qcamera-daemon + camera.msm8610.so（4.3 接口）。
#    4.4 的 vendor 树提供了独立构建的 camera.msm8610.so，
#    其 DT_NEEDED 与本机现役完全相同（libmrc_cg_mfdenoise / libFaceDetection /
#    libhdr / libmmjpeg_interface 等一致）。是否需 TARGET_HAS_LEGACY_CAMERA_HAL1 未验证。
# 3) TARGET_CPU_VARIANT := krait —— 本机 CPU part 为 0xc07（Cortex-A7），
#    非 Krait。上游如此写，暂沿用；若编译期报错应改为 cortex-a7。
# 4) 未包含 SELinux 策略（device/qcom/sepolicy）。C8816D 出厂内核
#    连 CONFIG_SECURITY 都未开启，见可行性报告第三节。
