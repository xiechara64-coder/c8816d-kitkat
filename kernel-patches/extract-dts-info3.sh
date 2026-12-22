#!/system/bin/sh
# 最终版：先把 DTS 里的反斜杠去掉，再提取 include 与 fac 内容
BASE=https://raw.githubusercontent.com/AnClark/android_kernel_huawei_c8816/master/arch/arm/boot/dts
OUT=/data/local/tmp/dts2
cd $OUT || exit 1

echo "=== 抽样确认去反斜杠后的 include 行 ==="
tr -d '\\' < huawei-g620d-va-v2.dts | grep -n 'include' | head -8
echo "=== 抽样确认 fac 行格式（g620d）==="
curl -skL -m 90 -o f1 "$BASE/huawei-g620d-va/huawei-fac.dtsi"
grep -n 'fac,' f1 | head -4

echo ""
echo "=== RESULT ==="
for f in *.dts
do
  n=$(basename "$f" .dts)
  b=$(grep -h -E 'qcom,board-id' "$f" 2>/dev/null | head -1 | tr -s ' ' | tr -d '\r' | sed 's/.*<\(.*\)>.*/\1/')
  inc=$(tr -d '\\' < "$f" | grep -o 'include/ "[^"]*huawei-fac[^"]*"' | head -1 | sed 's/include\/ "//; s/"$//')
  p=""
  s=""
  if [ -n "$inc" ]; then
    curl -skL -m 90 -o fac.tmp "$BASE/$inc" 2>/dev/null
    p=$(grep -h 'fac,product_name' fac.tmp 2>/dev/null | head -1 | tr -d '\r' | sed 's/.*"\(.*\)".*/\1/')
    s=$(grep -h 'fac,software_ver' fac.tmp 2>/dev/null | head -1 | tr -d '\r' | sed 's/.*"\(.*\)".*/\1/')
  fi
  echo "$n|$b|$p|$s|$inc"
done
