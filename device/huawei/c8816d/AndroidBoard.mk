LOCAL_PATH := $(call my-dir)

include $(CLEAR_VARS)

# -----------------------------------------------------------------------
# 预编译内核：由内核仓构建产物提供
#   内核基线建议：AnClark/android_kernel_huawei_c8816 @ omni-8.1-twrp
#   （已含 mmap_rnd_bits + MDSS fb mmap 5 补丁 + DTS 裁剪 + ext4 security）
#   dt.img 必须一并产出（C8816 使用 QCDT，magic "QCDT"）
# -----------------------------------------------------------------------
LOCAL_MODULE := kernel
LOCAL_SRC_FILES := kernel
LOCAL_MODULE_CLASS := KERNEL
LOCAL_MODULE_PATH := $(PRODUCT_OUT)
include $(BUILD_PREBUILT)

# dt.img（QCDT）
include $(CLEAR_VARS)
LOCAL_MODULE := dt.img
LOCAL_SRC_FILES := dt.img
LOCAL_MODULE_CLASS := KERNEL
LOCAL_MODULE_PATH := $(PRODUCT_OUT)
include $(BUILD_PREBUILT)