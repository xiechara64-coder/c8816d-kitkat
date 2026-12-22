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

export LC_ALL=C
export TZ=UTC

# shellcheck disable=SC1091
source build/envsetup.sh

echo "== lunch cm_c8816d-userdebug =="
lunch cm_c8816d-userdebug

echo "== make -j4 systemimage =="
set -o pipefail
make -j4 systemimage 2>&1 | tee /src/build-system.log
RC=${PIPESTATUS[0]}
echo "build_rc=$RC"

echo "== artifacts =="
ls -lh out/target/product/c8816d/ 2>/dev/null | head -20 || true
exit $RC
