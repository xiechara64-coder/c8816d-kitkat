# C8816D：用 GitHub Actions 替代本地 system 编译 —— 可行性评估

- 日期：2026-12-22
- 问题：本机只有 3.87 GB 内存，编 CM-11.0 system 预计 20–40 小时且风险高；
  能不能改用 GitHub Actions（云端 CI）来跑这个编译？

---

## 一、结论

**能，而且是这台机器最适合的解法。**

GitHub Actions 的 GitHub-hosted runner 提供 **4 vCPU / 16 GB RAM**（公开仓库标准款），
比本机的 3.87 GB 内存高 4 倍多，**直接解掉最硬的约束**。

不过有两处要解决：
1. **磁盘只有 14 GB SSD** —— 必须清理 runner 预装软件 + 裁掉不需要的 CM 项目
2. **构建环境是 2026 年的 Ubuntu 24.04** —— KitKat 需要 JDK 7 / GCC 4.8 / Python 2.7，
   要用 Docker 拉一个 `ubuntu:14.04` 容器来编

这两点都有成熟做法，只是要试几次。

---

## 二、实测/查证过的资料

### 2.1 GitHub 账号与权限（本机实测）

```
gh auth status
  ✓ Logged in to github.com account xiechara64-coder (keyring)
  Token scopes: 'gist', 'read:org', 'repo', 'workflow'

已有仓库（2 个，均与 C8816D 无关）
  xiechara64-coder/RootInstaller
  xiechara64-coder/android4.3-minicap-mirror
```

→ **有 `workflow` 权限，可以直接建仓库、推 workflow、触发运行。**

### 2.2 GitHub-hosted runner 规格（GitHub 官方文档）

| 仓库类型 | CPU | 内存 | SSD |
|---|---|---|---|
| **公开仓库（标准款）** | **4 vCPU** | **16 GB** | **14 GB** |
| 私有仓库（标准款） | 2 vCPU | 7 GB | 14 GB |

- 公开仓库的 standard runner **不计量分钟**；私有仓库 Free 计划每月 2000 分钟
- 单一 job 上限 **6 小时**
- 超过标准规格的 larger runner 要付费

→ **建议用公开仓库**（免费 + 4 核 16 GB）。
  设备树目前不含任何闭源二进制（`vendor/` 下只有 4 个 `.mk` 文件），
  公开没有合规问题。**不要把厂商闭源 blob 提交进公开仓库。**

### 2.3 CM-11.0 源码可达性（本机实测）

从 `CyanogenMod/android` 的 `cm-11.0` 分支取到 `default.xml`（52,530 B，474 个 project）：

| 仓库 | cm-11.0 分支 |
|---|---|
| CyanogenMod/android | ✅ 存在 |
| android_build | ✅ |
| android_frameworks_base | ✅ |
| android_bionic | ✅ |
| android_system_core | ✅ |
| android_external_skia | ✅ |

→ 源码仍在；GitHub Actions 在云端访问 github.com / googlesource 都不需要代理。

---

## 三、可行方案设计

### 3.1 仓库与触发

- 新建**公开仓库**（建议名：`C8816D-KitKat-CI` 或 `android_device_huawei_c8816d`）
- `.github/workflows/build-system.yml`：
  - `on: workflow_dispatch`（手动点按钮）
  - `runs-on: ubuntu-latest`
  - `timeout-minutes: 360`
- 内容：
  - `device/huawei/c8816d/`（已有设备树骨架）
  - `vendor/huawei/c8816d/`（已有 .mk）
  - `scripts/build-system.sh`
  - `.github/workflows/build-system.yml`

### 3.2 workflow 大致流程

1. **腾空间**：删 runner 预装的 .NET、Android SDK、GHC、Swift 等
   （社区常用 `jlumbroso/free-disk-space` 一类做法，可回收约 20–30 GB）
2. **装 repo**：`repo init -u https://github.com/CyanogenMod/android.git -b cm-11.0 --depth=1`
   加本地 manifest（指到 device/vendor 仓）
   `repo sync -c -j4 --no-tags --no-clone-bundle`
   → 可先用 `--depth=1`、裁掉 `notdefault` 与不需要的 project 控制体积
3. **构建环境**：在 `ubuntu:14.04` Docker 容器里编
   （JDK7 + GCC 4.8 + Python 2.7 这套 2014 年环境）
4. **编 system**：`lunch cm_c8816d-userdebug` → `mka systemimage`
   （不需要编 zip/recovery，产出 `out/target/product/c8816d/system.img`）
5. **上传产物**：`actions/upload-artifact` 上传 `system.img` 与编译日志

### 3.3 产物回本地后

- 用 `tools/build-bootimg.py` 把 **新 system 配套的 CM-11.0 ramdisk** + 我们的
  `ours-zImage` + `dt.img` 组成 boot.img
- `fastboot boot` 试启动（非破坏性，上次已验证过可行）
- 成功后再考虑 `fastboot flash system system.img`

---

## 四、风险与限制

| 项 | 说明 |
|---|---|
| **磁盘 14 GB** | 最大不确定项：需清理 + 裁剪；CM-11.0 源码 + 产物确实可能到 20–40 GB。可能要反复调 |
| **首次构建大概率不过** | 设备树骨架尚未真正编译过；缺 vendor blob、缺编译依赖都可能出问题，要迭代几轮 |
| **单次耗时** | 云端 4 核 16 GB 估计每轮 1.5–3 小时（本机 20–40 小时），仍在 6 小时上限内 |
| **vendor blobs 未落地** | `vendor/huawei/c8816d/proprietary/` 还是空的，需要从 QPT 备份或公开 vendor 仓补齐 |
| **每次都是全新 VM** | sync 每次都要重来（除非用 Actions cache，但 cache 也有 10 GB 限制）|
| **Actions 只能编** | 下载产物、合并 boot.img、`fastboot boot`、刷机仍在本机做 |
| **ToS** | 免费 public runner 应用于本仓库自身软件的 CI/CD；这就是我们的用途。不要拿它当通用云电脑 |

---

## 五、建议的下一步

1. 先建公开仓库 + 一个 **最小 workflow**（`workflow_dispatch`，只做
   "腾磁盘 → 拉 repo 工具 → 同步 manifest → 预计大小"，**不真正编译**）
   —— 验证 runner 上磁盘、网络、Docker 可用
2. 通过后再跑一次完整 `repo sync`（或只同步必需的部分），测实际占用
3. 然后才跑 `mka systemimage`

**先做小实验再谈完整编译。** 需要用户确认：是否接受建立**公开** GitHub 仓库。
