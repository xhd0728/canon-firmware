"""Translate the catalogue descriptions without changing stock IDs or looks."""

import argparse
import struct
from pathlib import Path


DESCRIPTIONS = {
    "cinestill400t": "自制电影风格，阴影偏冷",
    "portra160": "颗粒细腻，肤色自然",
    "portra800": "适合弱光人像，颗粒偏暖",
    "portra160nc": "色彩自然，对比柔和",
    "portra160vc": "色彩鲜活的人像卷",
    "portra400nc": "肤色中性，色彩克制",
    "portra400vc": "色彩更鲜明，肤色不变",
    "portra400uc": "色彩饱满，适合日常",
    "elite200": "明快的日常彩负",
    "elite400": "适合日常的高速彩负",
    "pro160c": "色彩清晰，偏冷净",
    "pro400h": "通透粉彩，第四色层",
    "pro800z": "柔和配色，适合夜间人像",
    "reala100": "色彩自然，颗粒细腻",
    "superia100": "干净的日光色彩",
    "superia200": "富士绿，适合日常",
    "superia800": "高速富士彩负，适合室内",
    "superia1600": "适合夜拍，颗粒明显",
    "xtra800": "高速通用卷，阴影偏冷",
    "vista200": "暖红色调，适合旅行",
    "ultra100": "高饱和、高对比的爱克发色彩",
    "redscale100": "反面曝光，呈橙红色",
    "velvia100": "色彩浓郁，比 50 更柔和",
    "provia100f": "中性反转片，色彩均衡",
    "provia400f": "高速反转片，色彩干净",
    "provia400x": "高速反转片，颗粒更细",
    "astia100f": "反转片，肤色柔和",
    "sensia100": "明快的日常反转片",
    "kodachrome25": "颗粒极细，红色深浓",
    "kodachrome64": "七十年代的杂志色彩",
    "kodachrome200": "高速柯达克罗姆，颗粒偏暖",
    "e100gx": "暖色、柔和的柯达反转片",
    "e100vs": "色彩浓郁的柯达反转片",
    "elitechrome200": "柯达日常反转片",
    "elitechrome400": "高速柯达反转片，颗粒较粗",
    "extracolor100": "高饱和的柯达反转片",
    "precisa100": "清冷锐利的爱克发反转片",
    "elite100xpro": "反转片负冲，强烈反差",
    "superia200xpro": "交叉冲洗，高光偏黄",
    "xproslide200": "交叉冲洗的蓝黄对比",
    "tmax100": "颗粒极细，影调平滑",
    "tmax400": "锐利的现代黑白",
    "tmax3200": "适合迫冲，夜间颗粒明显",
    "bw400cn": "染料成像黑白，颗粒均匀",
    "hie": "红外风格，树叶泛白",
    "delta100": "细腻锐利的现代黑白",
    "delta400": "中高速，颗粒均匀",
    "delta3200": "可迫冲，适合弱光",
    "fp4": "经典中速黑白",
    "panf50": "低速黑白，颗粒极细",
    "hps800": "经典高速伊尔福黑白",
    "xp2": "黑白负片，影调平滑",
    "acros100": "颗粒细腻，黑位深沉",
    "neopan1600": "高速高对比黑白",
    "apx25": "低速爱克发黑白，颗粒极细",
    "apx100": "经典爱克发黑白",
    "retro80s": "延伸红光响应，天空更暗",
    "retro100": "调子柔和的黑白",
    "ortho25": "正色黑白，红色变暗",
    "ir400": "红外风格，树叶明亮",
}

HEADER = struct.Struct("<4sBBHI")
DESC_START = 16 + 16 + 24 + 8
DESC_SIZE = 48


def localize_catalog(stock):
    magic, version, _, record_size, count = HEADER.unpack_from(stock)
    if magic != b"FOSM" or version != 1 or record_size < DESC_START + DESC_SIZE:
        raise ValueError("expected a stock FOSM v1 catalogue")
    if len(stock) != HEADER.size + record_size * count:
        raise ValueError("incorrect catalogue length")

    result = bytearray(stock)
    remaining = set(DESCRIPTIONS)
    for record in range(count):
        start = HEADER.size + record * record_size
        key = stock[start:start + 16].split(b"\0", 1)[0].decode("ascii")
        translation = DESCRIPTIONS[key].encode("utf-8")
        if len(translation) >= DESC_SIZE:
            raise ValueError(f"{key}: translation is too long")
        remaining.remove(key)
        desc = start + DESC_START
        result[desc:desc + DESC_SIZE] = translation.ljust(DESC_SIZE, b"\0")
    if remaining:
        raise ValueError(f"catalogue is missing {sorted(remaining)}")
    return bytes(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stock", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_bytes(localize_catalog(args.stock.read_bytes()))
