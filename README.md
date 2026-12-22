# c8816d-kitkat

Huawei C8816D (MSM8610, 电信 CDMA) 的 Android 4.4.4 / CyanogenMod 11.0 设备树与
GitHub Actions CI 仓库。

## 目录

- `device/huawei/c8816d/` —— CM-11.0 设备树（真实内核 `kernel` 与 `dt.img` 已放入）
- `vendor/huawei/c8816d/` —— 闭源库放置清单（**不含二进制 blob**）
- `kernel-patches/` —— 内核编译相关片段
- `tools/` —— QCDT dt.img 打包器、boot.img 组装器
- `docs/` —— 调研与构建记录
- `docker/Dockerfile` —— Ubuntu 14.04 + JDK 7 + GCC 4.8 + Python 2.7 构建环境
- `scripts/build-inside-docker.sh` —— 容器内构建脚本
- `.github/workflows/` —— GitHub Actions（手动 `workflow_dispatch` 触发）

## 现状（2026-12-22 更新）

- **内核**：本地编译产出 `zImage`（6,332,008 B）与 `dt.img`（149,504 B），
  已用 `fastboot boot` 在 C8816D 真机上验证可启动到 USB gadget 阶段。
- **system**：✅ **已成功构建** —— GitHub Actions run
  [51104688790](https://github.com/xiechara64-coder/c8816d-kitkat/actions/runs/51104688790) 成功。

```
ro.build.display.id=cm_c8816d-userdebug 4.4.4 KTU84Q 5a2b0cb44a test-keys
ro.build.version.release=4.4.4
ro.build.version.sdk=19
ro.build.fingerprint=Huawei/cm_c8816d/c8816d:4.4.4/KTU84Q/5a2b0cb44a:userdebug/test-keys
ro.cm.version=11-20261222-UNOFFICIAL-c8816d
```

产物（workflow artifact，保留 14 天）：

| 文件 | 大小 | SHA256 |
|---|---|---|
| `system.img`（Android sparse ext4，raw 1 GiB） | 165,968,092 B | `28485ad89f5e8a9a31d5e06ebba115b3987763084d0ce92878a0285e0bbcb0b5` |
| `ramdisk.img`（gzip） | 138,916 B | `24d4c162085a42953e5317ab1bfb2b485e196b230253120c3cf78399ca7557b8` |
| `system.raw.img`（simg2img 后，本地产物未上传） | 1,073,741,824 B | `9d4f2fcec6a9592a48175559965816109cf37b974ca12c8c5d7afa2dd4c5a8da` |

## CI 工作流

- `probe-runner.yml` —— 探测 runner：清理磁盘、测试 Docker (ubuntu:14.04)、
  安装 repo 并浅克隆 CM-11.0 源码、报告磁盘占用。**不编译。**
- `build-system.yml` —— 在 GitHub-hosted runner (4 vCPU / 16 GB RAM / ~121 GB free)
  上构建 CM-11.0 的 `system.img`。流程：清理磁盘 → 构建 Docker 镜像 →
  repo sync (shallow) → 放设备树 + 上游 vendor blob → Docker 内 `lunch` +
  `make -j4 systemimage` → 上传 artifact。

## 已知缺口 / 尚未验证

- 设备树补偿项：`TARGET_USES_QCOM_BSP := false`、移除缺失的 recovery init.rc/font、
  `TARGET_USERIMAGES_USE_EXT4 := true`、分区大小十进制（CM-11 `parse_num()` 只认十进制）等，
  均为 CI 实测得出（见 git log）。
- `vendor/huawei/c8816d/proprietary/` 由 workflow 从
  `Project-Satori/android_vendor_huawei_c8816`（C8816，G620C）临时拉取，不是 C8816D 专用；
  运行时兼容性需真机验证。
- **尚未真机验证**：新的 system.img 还没有用于启动测试；还需要组装带 CM-11.0 ramdisk 的
  boot.img（内核 zImage + 裁剪 dt.img）。
