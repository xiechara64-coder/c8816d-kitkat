LOCAL_PATH := $(call my-dir)

ifeq ($(TARGET_DEVICE),c8816d)
include $(call all-makefiles-under,$(LOCAL_PATH))
endif