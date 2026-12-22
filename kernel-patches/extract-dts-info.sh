#!/system/bin/sh
# 提取 29 个 DTS 的 board-id 与 fac,product_name（按内容建立 DTS↔DTB 映射）
BASE=https://raw.githubusercontent.com/AnClark/android_kernel_huawei_c8816/master/arch/arm/boot/dts
OUT=/data/local/tmp/dts
rm -rf $OUT
mkdir -p $OUT
cd $OUT

for f in \
  msm8610-v1-qrd-skuac \
  huawei-mainboard-v1 \
  huawei-g620c-va-v1 \
  huawei-y530-u00-va-v1 \
  huawei-y530-u051-va-v1 \
  huawei-g6-c00-va-v1 \
  huawei-g6-u00-va-v1 \
  msm8610-v2-qrd-skuac \
  huawei-mainboard-v2 \
  huawei-g620c-va-v2 \
  huawei-y530-u00-va-v2 \
  huawei-y530-u051-va-v2 \
  huawei-g6-c00-va-v2 \
  huawei-g6-u00-va-v2 \
  huawei-g620d-va-v2 \
  huawei-g6-u251-va-v2 \
  huawei-g6-u10-va-v2 \
  huawei-g6-u34-va-v2 \
  huawei-g630-u00-va-v2 \
  huawei-g630-u10-va-v2 \
  huawei-g630-u251-va-v2 \
  huawei-g630-c10-va-v2 \
  huawei-g630-c00-va-v2 \
  huawei-g630-u20-va-v2 \
  huawei-h870c-va-v2 \
  huawei-h871g-va-v2 \
  huawei-g615-u10-va-v2 \
  huawei-y330-c00-va-v2 \
  huawei-y330-c20-va-v2
do
  curl -skL -m 90 -o "$f.dts" "$BASE/$f.dts" 2>/dev/null
done

echo "downloaded=$(ls *.dts 2>/dev/null | wc -l)"
echo "---"

for f in "$OUT"/*.dts
do
  n=$(basename "$f" .dts)
  b=$(grep -h -E 'qcom,board-id' "$f" 2>/dev/null | head -1 | tr -s ' ' | tr -d '\r')
  inc=$(grep -o '/include/ "[^"]*huawei-fac[^"]*"' "$f" 2>/dev/null | head -1 | sed 's/.*"\(.*\)"/\1/')
  p=""
  if [ -n "$inc" ]; then
    curl -skL -m 60 -o fac.dtsi "$BASE/$inc" 2>/dev/null
    p=$(grep -h 'fac,product_name' fac.dtsi 2>/dev/null | head -1 | tr -d '\r' | sed 's/.*"\(.*\)".*/\1/')
  fi
  echo "$n | $b | $p"
done
