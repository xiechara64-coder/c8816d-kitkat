# c8816d-kitkat

Huawei C8816D (MSM8610, 电信 CDMA) 的 Android 4.4.4 / CyanogenMod 11.0 设备树与
GitHub Actions CI 实验仓。

## 目录

- `device/huawei/c8816d/` —— CM-11.0 设备树（真实内核 `kernel` 与 `dt.img` 已放入）
- `vendor/huawei/c8816d/` —— 闭源库放置清单（**不含二进制 blob**）
- `kernel-patches/` —— 内核编译相关片段
- `tools/` —— QCDT dt.img 打包器、boot.img 组装器
- `docs/` —— 调研与构建记录
- `.github/workflows/` —— GitHub Actions（手动 `workflow_dispatch` 触发）

## 现状

- 内核：已由本地编译产出 `zImage`（6,332,008 B）与 `dt.img`（149,504 B），
  并已用 `fastboot boot` 在 C8816D 真机上验证可启动到 USB gadget 阶段。
- system：尚未构建。计划通过 GitHub Actions 云端 runner (4 vCPU / 16 GB RAM) 编译 CM-11.0。

## CI 工作流

- `probe-runner.yml` —— 探测 runner：清理磁盘、测试 Docker (ubuntu:14.04)、
  安装 repo 并浅克隆 CM-11.0 源码、报告磁盘占用。**不编译。**

## 缺件（见 docs/device-tree-notes.md §4）

- `vendor/huawei/c8816d/proprietary/` —— 闭源库需要另外获取（不入公开仓）
- 首次构建预计需多轮修正设备树
