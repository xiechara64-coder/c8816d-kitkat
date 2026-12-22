#!/system/bin/sh
# 建立权威 DTS↔board-id↔fac 映射（修正转义引号问题）
BASE=https://raw.githubusercontent.com/AnClark/android_kernel_huawei_c8816/master/arch/arm/boot/dts
OUT=/data/local/tmp/dts2
rm -rf $OUT
mkdir -p $OUT
cd $OUT

N=0
for f in \
  msm8610-v1-qrd-skuac msm8610-v2-qrd-skuac \
  huawei-mainboard-v1 huawei-mainboard-v2 \
  huawei-g620c-va-v1 huawei-g620c-va-v2 huawei-g620d-va-v2 \
  huawei-g6-c00-va-v1 huawei-g6-c00-va-v2 \
  huawei-g6-u00-va-v1 huawei-g6-u00-va-v2 \
  huawei-g6-u10-va-v2 huawei-g6-u34-va-v2 huawei-g6-u251-va-v2 \
  huawei-g630-u00-va-v2 huawei-g630-u10-va-v2 huawei-g630-u20-va-v2 \
  huawei-g630-u251-va-v2 huawei-g630-c10-va-v2 huawei-g630-c00-va-v2 \
  huawei-h870c-va-v2 huawei-h871g-va-v2 huawei-g615-u10-va-v2 \
  huawei-y330-c00-va-v2 huawei-y330-c20-va-v2 \
  huawei-y530-u00-va-v1 huawei-y530-u00-va-v2 \
  huawei-y530-u051-va-v1 huawei-y530-u051-va-v2
do
  N=$((N+1))
  # 重试一次以应对偶发超时
  curl -skL -m 120 -o "$f.dts" "$BASE/$f.dts" 2>/dev/null
  if [ ! -s "$f.dts" ]; then
    curl -skL -m 120 -o "$f.dts" "$BASE/$f.dts" 2>/dev/null
  fi
  sz=$(stat -c %s "$f.dts" 2>/dev/null)
  if [ -z "$sz" ]; then sz=0; fi
  echo "DL $N $f size=$sz"
done

echo "=== RESULT ==="
for f in "$OUT"/*.dts
do
  n=$(basename "$f" .dts)
  b=$(grep -h -E 'qcom,board-id' "$f" 2>/dev/null | head -1 | tr -s ' ' | tr -d '\r' | sed 's/.*<\(.*\)>.*/\1/')
  # DTS 中 include 的引号是转义的：/include/ \"xxx\"
  inc=$(grep -o 'include/ *\\\?"[^"\\]*huawei-fac[^"\\]*\\\?"' "$f" 2>/dev/null | head -1 | sed 's/.*"\([^"]*\)".*/\1/')
  p=""
  if [ -n "$inc" ]; then
    curl -skL -m 90 -o fac.tmp "$BASE/$inc" 2>/dev/null
    p=$(grep -h 'fac,product_name' fac.tmp 2>/dev/null | head -1 | tr -d '\r' | sed 's/.*"\(.*\)".*/\1/')
    s=$(grep -h 'fac,software_ver' fac.tmp 2>/dev/null | head -1 | tr -d '\r' | sed 's/.*"\(.*\)".*/\1/')
    p="$p / $s"
  fi
  echo "$n | board-id=$b | fac=$p"
done
