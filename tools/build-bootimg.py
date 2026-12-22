#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build-bootimg.py —— 以真机 boot.img 为模板重组 boot.img

设计原则：**只替换 kernel 与 dt.img，其余字节原样保留。**
这样把首次试启动的变量降到最少，并原样保住华为私有的
"HUA WEI!" 签名/校验区（我们无法重新生成它）。

真机 boot.img 实测结构（ANDROID! v0，page_size=2048）：
    偏移 0         : "ANDROID!" magic
    偏移 8         : 10 × u32 头部字段
    偏移 64        : kernel cmdline 字符串区（到 576）
    偏移 576       : 20 字节高熵数据（华为私有，保留）
    偏移 608       : 5 × u32（实测全 0）
    页 0 结束      : 2048
    2048           : kernel 数据（按页对齐）
    ...            : ramdisk 数据
    ...            : dt.img 数据
    dt 之后        : "HUA WEI!" 私有签名区（保留）

用法：
    build-bootimg.py <模板boot.img> <新kernel> <新dt.img> <输出boot.img>
"""

import struct
import sys
import hashlib

PAGE_ALIGN_HINT = 2048


def pages(n: int, page: int) -> int:
    return (n + page - 1) // page


def main() -> None:
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(1)

    tmpl_path, kern_path, dt_path, out_path = sys.argv[1:5]

    tmpl = open(tmpl_path, "rb").read()
    kern = open(kern_path, "rb").read()
    dt = open(dt_path, "rb").read()

    if tmpl[:8] != b"ANDROID!":
        raise ValueError("模板不是合法的 Android boot.img（magic 不符）")

    (kernel_size, kernel_addr,
     ramdisk_size, ramdisk_addr,
     second_size, second_addr,
     tags_addr, page_size,
     dt_size, unused) = struct.unpack_from("<10I", tmpl, 8)

    print("模板 boot.img 头部:")
    print(f"  kernel  {kernel_size:>10,} B  addr=0x{kernel_addr:08X}")
    print(f"  ramdisk {ramdisk_size:>10,} B  addr=0x{ramdisk_addr:08X}")
    print(f"  second  {second_size:>10,} B  addr=0x{second_addr:08X}")
    print(f"  tags    {'':>10}    addr=0x{tags_addr:08X}")
    print(f"  page    {page_size:>10,}")
    print(f"  dt      {dt_size:>10,} B")
    print()

    # --- 模板中的各段区间 ---
    kd = page_size
    rd = kd + pages(kernel_size, page_size) * page_size
    sd = rd + pages(ramdisk_size, page_size) * page_size
    dd = sd + pages(second_size, page_size) * page_size
    after_dt = dd + pages(dt_size, page_size) * page_size

    tmpl_kern = tmpl[kd:kd + kernel_size]
    tmpl_ramdisk = tmpl[rd:rd + ramdisk_size]
    tmpl_dt = tmpl[dd:dd + dt_size]
    trailing = tmpl[after_dt:]

    print("模板分段:")
    print(f"  kernel  : {kd:>10,} .. {rd:>10,}   ({len(tmpl_kern):,} B)")
    print(f"  ramdisk : {rd:>10,} .. {sd:>10,}   ({len(tmpl_ramdisk):,} B)")
    print(f"  dt      : {dd:>10,} .. {after_dt:>10,}   ({len(tmpl_dt):,} B)")
    print(f"  私有尾部: {after_dt:>10,} .. {len(tmpl):>10,}   ({len(trailing):,} B)")
    print()

    # --- 新镜像大小校验 ---
    new_k = len(kern)
    new_d = len(dt)
    total = (page_size
             + pages(new_k, page_size) * page_size
             + pages(ramdisk_size, page_size) * page_size
             + pages(second_size, page_size) * page_size
             + pages(new_d, page_size) * page_size
             + len(trailing))

    print("新镜像组成:")
    print(f"  kernel  {new_k:>10,} B   (原 {kernel_size:,} B, 差 {new_k-kernel_size:+,})")
    print(f"  ramdisk {ramdisk_size:>10,} B   (原样保留)")
    print(f"  dt      {new_d:>10,} B   (原 {dt_size:,} B, 差 {new_d-dt_size:+,})")
    print(f"  私有尾部 {len(trailing):>9,} B   (原样保留)")
    print(f"  预计总大小 {total:>8,} B  ({total/1024/1024:.2f} MB)")
    if total > 0x00C00000:
        print("  [!] 超过 boot 分区大小 0x00C00000 (12,582,912 B)")
    else:
        print(f"  [ok] 未超过 boot 分区 0x00C00000 (12,582,912 B)，余量 {0x00C00000-total:,} B")
    print()

    # --- 组装 ---
    def pad(b: bytes) -> bytes:
        r = len(b) % page_size
        return b + (b"\x00" * (page_size - r) if r else b"")

    out = bytearray()
    out += tmpl[:page_size]                      # 原样保留第 0 页（含 cmdline 与私有数据）
    out += pad(kern)
    out += pad(tmpl_ramdisk)
    if second_size:
        out += pad(tmpl[sd:sd + second_size])
    out += pad(dt)
    out += trailing

    # --- 回填头部字段 ---
    struct.pack_into("<10I", out, 8,
                     new_k, kernel_addr,
                     ramdisk_size, ramdisk_addr,
                     second_size, second_addr,
                     tags_addr, page_size,
                     new_d, unused)

    open(out_path, "wb").write(out)

    # --- 报告 ---
    print("新头部字段:")
    (nk, ka, rs, ra, ss, sa, ta, ps, nd, un) = struct.unpack_from("<10I", out, 8)
    print(f"  kernel_size  = {nk:>10,}    kernel_addr  = 0x{ka:08X}")
    print(f"  ramdisk_size = {rs:>10,}    ramdisk_addr = 0x{ra:08X}")
    print(f"  second_size  = {ss:>10,}    second_addr  = 0x{sa:08X}")
    print(f"  tags_addr    = 0x{ta:08X}    page_size    = {ps:,}")
    print(f"  dt_size      = {nd:>10,}")
    print()
    print(f"输出: {out_path}")
    print(f"  大小    : {len(out):,} B  ({len(out)/1024/1024:.2f} MB)")
    print(f"  SHA256  : {hashlib.sha256(bytes(out)).hexdigest()}")
    print()
    print(f"  实际总大小与预计一致: {len(out) == total}")


if __name__ == "__main__":
    main()
