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

# This file is generated / adapted from the C8816 vendor tree:
#   Project-Satori/android_vendor_huawei_c8816  (CM-11.0 / Android 4.4.4)
#   upstream manifest sha256-ish ref: blobs.mk (57,808 B)
#
# 重要：本树的闭源库与 C8816D 真机 4.3 现役同名库做过逐字节比对，
# 详见仓库根目录 C8816D-4.4专有库比对报告.md。摘要：
#   - 9 项与真机字节完全相同（可直接沿用）
#   - 11 项同尺寸重编（4.4 重建）
#   - libril-qc-qmi-1.so 为独立 4.4 构建（4,080,856 B）
#   - libqmiservices.so 尺寸不同（71,828 B，4.4 版）
#   - qcrilhook.jar 真机仅 313 B（空壳），本树提供 46,222 B 真实实现

# Pick up overlay for features that depend on non-open-source files
DEVICE_PACKAGE_OVERLAYS += vendor/huawei/c8816d/overlay

$(call inherit-product, vendor/huawei/c8816d/c8816d-vendor-blobs.mk)

# Prebuilt APKs
PRODUCT_PACKAGES += \
    com.qualcomm.location \
    TimeService

# Prebuilt jars
PRODUCT_PACKAGES += \
    com.qualcomm.location.vzw_library \
    qcnvitems \
    imslibrary \
    qcrilhook

# Prebuilt vendor/libs needed for compilation
PRODUCT_PACKAGES += \
    libtime_genoff