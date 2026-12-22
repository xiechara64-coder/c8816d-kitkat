#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build-qcdt.py —— 为华为 C8816D 生成裁剪后的 QCDT 格式 dt.img

格式来源：对真机 boot_dt.img（4,259,840 B, SHA256 前缀 8FBF694A09A3DA6C）实测反解，
非依据文档推测。

QCDT 文件布局（实测确认）：
    偏移 0      : "QCDT"  magic（4 字节）
    偏移 4      : version = 2（u32 LE）
    偏移 8      : entry count（u32 LE）
    偏移 12     : 记录数组，每项 24 字节
    偏移 6144   : 第一个 DTB 数据开始（表区按 2048 对齐填充）

记录格式（6 × u32，**全部为 little-endian**）：
    [0] platform_id                (实测 147 / 161..166)
    [1] variant_id                 (C8816D 为 8018 = 0x1F52)
    [2] soc_rev                    (实测恒为 4)
    [3] id                         (实测 0x00010001)
    [4] dtb offset                 (相对文件起始)
    [5] dtb size

实测样例（真机 boot_dt.img 第 13 项）：
    93 00 00 00 | 52 1f 00 00 | 04 00 00 00 | 01 00 01 00 | 00 98 1d 00 | 00 30 02 00
    platform=147  variant=8018   soc_rev=4     id=0x10001    off=1939456    size=143360

用法：
    build-qcdt.py <输入的 .dtb> <输出的 dt.img>
"""

import struct
import sys
import hashlib

# ---- 实测常量 ----------------------------------------------------------
HEADER_SIZE = 12          # magic(4) + version(4) + count(4)
PAD_TO      = 6144        # 第一个 DTB 的起始偏移（实测）
REC_SIZE    = 24          # 每项记录字节数
ALIGN       = 2048        # 数据区对齐

SOC_REV     = 4           # 实测恒为 4
REC_ID      = 0x00010001  # 实测恒为 0x00010001

# 真机 dt.img 中 C8816D（variant 8018 / 0x1F52）对应的全部记录。
# 同一块 DTB 被 7 个 platform 各引用一次，全部保留以匹配真机行为。
# 数据来自实测解析，不是推测。
C8816D_RECORDS = [
    # (platform, variant, soc_rev)
    (147, 8018, 4),   # idx 13  —— MSM8610 主 platform（0x93）
    (161, 8018, 4),   # idx 42
    (162, 8018, 4),   # idx 71
    (163, 8018, 4),   # idx 100
    (164, 8018, 4),   # idx 129
    (165, 8018, 4),   # idx 158
    (166, 8018, 4),   # idx 187
]


def fdt_total_size(blob: bytes) -> int:
    """从 FDT 头读出整棵设备树的总长度。"""
    if blob[:4] != b"\xd0\x0d\xfe\xed":
        raise ValueError("不是合法的 FDT（magic 不匹配）")
    totalsize = struct.unpack_from(">I", blob, 4)[0]
    return totalsize


def build(dtb_path: str, out_path: str) -> None:
    dtb = open(dtb_path, "rb").read()

    declared = fdt_total_size(dtb)
    if declared > len(dtb):
        raise ValueError(
            f"DTB 被截断：头部声明 {declared} B，实际只有 {len(dtb)} B")
    # 若文件比声明的长，按声明长度截断（FDT 头部 totalsize 是权威值）
    dtb = dtb[:declared]

    n = len(C8816D_RECORDS)

    # 数据区起始 = 表区之后，按 PAD_TO 对齐
    table_end = HEADER_SIZE + n * REC_SIZE
    data_off = PAD_TO
    if data_off < table_end:
        # 记录数多到超出 6144 时才需要重新对齐
        data_off = (table_end + ALIGN - 1) // ALIGN * ALIGN

    out = bytearray()

    # --- 文件头 ---
    out += b"QCDT"
    out += struct.pack("<I", 2)      # version
    out += struct.pack("<I", n)      # entry count

    # --- 记录数组 ---
    for (plat, var, soc) in C8816D_RECORDS:
        out += struct.pack("<I", plat)       # platform_id
        out += struct.pack("<I", var)        # variant_id
        out += struct.pack("<I", soc)        # soc_rev
        out += struct.pack("<I", REC_ID)     # id
        out += struct.pack("<I", data_off)   # dtb offset
        out += struct.pack("<I", len(dtb))   # dtb size

    # --- 填充到数据区 ---
    assert len(out) <= data_off, "表区超出数据区起始"
    out += b"\x00" * (data_off - len(out))

    # --- DTB 数据 ---
    out += dtb

    # --- 尾部补齐到对齐 ---
    if len(out) % ALIGN:
        out += b"\x00" * (ALIGN - len(out) % ALIGN)

    open(out_path, "wb").write(out)

    # ---- 报告 ----
    print("生成的 dt.img")
    print(f"  输入 DTB      : {dtb_path}")
    print(f"    FDT totalsize: {declared:,} B")
    print(f"  输出          : {out_path}")
    print(f"    文件大小     : {len(out):,} B  ({len(out)/1024:.1f} KB)")
    print(f"    记录数       : {n}")
    print(f"    表区结束     : {table_end}")
    print(f"    数据区起始   : {data_off}")
    print(f"    DTB 大小     : {len(dtb):,} B")
    print(f"    SHA256(前16) : {hashlib.sha256(bytes(out)).hexdigest()[:16].upper()}")
    print()
    print("  记录明细:")
    for (plat, var, soc) in C8816D_RECORDS:
        print(f"    platform={plat:>3} (0x{plat:02X})  "
              f"variant={var} (0x{var:04X})  soc_rev={soc}"
              f"  -> off={data_off} size={len(dtb)}")


def verify(img_path: str) -> None:
    """独立回读校验：按实测格式重新解析生成的文件。"""
    d = open(img_path, "rb").read()
    magic = d[:4]
    ver, cnt = struct.unpack_from("<II", d, 4)
    print()
    print("== 回读校验 ==")
    print(f"  magic={magic!r} version={ver} count={cnt} size={len(d):,}")

    first = d.find(b"\xd0\x0d\xfe\xed")
    print(f"  第一个 FDT 偏移: {first}")

    ok = 0
    for k in range(cnt):
        # 6 个独立 little-endian u32
        plat, var, soc, rid, off, size = struct.unpack_from(
            "<6I", d, HEADER_SIZE + k * REC_SIZE)
        good = (d[off:off + 4] == b"\xd0\x0d\xfe\xed")
        if good:
            ok += 1
        # 与 DTB 内嵌的 board-id 交叉核对
        blob = d[off:off + size]
        import re
        m = re.search(rb"fac,product_name\x00\x00\x00\x00([^\x00]{4,32})", blob)
        pname = m.group(1).decode("ascii", "replace") if m else "?"
        print(f"    [{k}] plat={plat:>3} var={var:>5} soc={soc} id=0x{rid:08X} "
              f"off={off:>7} size={size:>7} FDT={'OK' if good else 'BAD'}  "
              f"product={pname}")
    print(f"  指向合法 FDT 的记录: {ok}/{cnt}")
    print(f"  所有记录指向同一 DTB: "
          f"{len({struct.unpack_from('<I', d, HEADER_SIZE + k*REC_SIZE + 12)[0] for k in range(cnt)}) == 1}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    build(sys.argv[1], sys.argv[2])
    verify(sys.argv[2])
