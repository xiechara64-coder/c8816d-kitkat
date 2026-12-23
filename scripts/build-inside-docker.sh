#!/bin/bash
# 在 ubuntu:14.04 容器内执行（由 .github/workflows/build-system.yml 调用）
# 工作目录: /src   —— CM-11.0 源码树（已放好 device/vendor）
# 注意：不能开 `set -u`。CM-11.0 的 build/envsetup.sh 在 bash 4.3 里会引用
# 尚未赋值的数组 LUNCH_MENU_CHOICES[@]，开 nounset 会直接报 unbound variable。
set -o pipefail

echo "=============================================================="
echo " C8816D CM-11.0 (Android 4.4.4) system build"
echo " host: $(uname -a)"
echo " date: $(date -u)"
echo "=============================================================="

echo "== Toolchain =="
java -version 2>&1 || true
gcc --version | head -1
g++ --version | head -1
python --version 2>&1 || true
make --version | head -1
echo "JAVA_HOME=$JAVA_HOME"

cd /src

# CM-11.0 的 vendor/cm 里有个 get-prebuilts 步骤，用来下载 Term.apk（终端模拟器）。
# 它原来的地址 jackpal.github.com 已经不通；GitHub Pages 的 jackpal.github.io
# 仍然可用（实测 200，564,672 B，是真正的 APK）。这里替代它。
if [ ! -s vendor/cm/proprietary/Term.apk ]; then
  echo "== fetching Term.apk (vendor/cm get-prebuilts substitute) =="
  mkdir -p vendor/cm/proprietary
  curl -fsSL --retry 3 -o vendor/cm/proprietary/Term.apk \
    https://jackpal.github.io/Android-Terminal-Emulator/downloads/Term.apk
  unzip -o -q -d vendor/cm/proprietary vendor/cm/proprietary/Term.apk 'lib/*'
fi
ls -l vendor/cm/proprietary/Term.apk

export LC_ALL=C
export TZ=UTC

# shellcheck disable=SC1091
source build/envsetup.sh

echo "== lunch cm_c8816d-userdebug =="
lunch cm_c8816d-userdebug

# TARGET_PREBUILT_KERNEL 走的是 kernel.mk 的 deprecated prebuilt 分支，
# 不会生成 KERNEL_OBJ/usr。而 libminui 等模块的 Android.mk 把它列为
# LOCAL_ADDITIONAL_DEPENDENCIES 并把 usr/include 放进 include 路径。
# 先创建这个目录，满足 make 依赖；若后续编译发现确实缺内核头，再补 headers_install。
mkdir -p out/target/product/c8816d/obj/KERNEL_OBJ/usr/include

echo "== make -j4 systemimage =="
set -o pipefail
make -j4 systemimage 2>&1 | tee /src/build-system.log
RC=${PIPESTATUS[0]}

# 只 make systemimage 不会构建 rootdir 的默认模块 (init.rc / init.environ.rc /
# init.carrier.rc)，产出的 ramdisk.img 是不完整的（实测只有 16 个条目，没有 init.rc）。
# 追加 make bootimage 让 rootdir 模块被安装，得到完整 ramdisk.img 和标准 boot.img。
if [ $RC -eq 0 ]; then
  echo "== make -j4 bootimage =="
  make -j4 bootimage 2>&1 | tee -a /src/build-system.log
  RC=${PIPESTATUS[0]}
fi

echo "build_rc=$RC"

echo "== artifacts =="
ls -lh out/target/product/c8816d/ 2>/dev/null | head -30 || true
exit $RC
