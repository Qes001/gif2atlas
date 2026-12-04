#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gif2atlas.py —— 把 GIF 烘成精灵表（Spritesheet），供 Koikatsu 的
AnimTexToon / AnimTexUnlit 着色器按时间翻帧。

为什么需要这一步：着色器不能解码 GIF，只能在「一张图里按格子取样」。
所以先把 N 帧排成网格 PNG，运行时零成本。

依赖：Pillow（pip install pillow）

用法：
    python gif2atlas.py dot.gif
    python gif2atlas.py dot.gif -c 8              # 指定 8 列
    python gif2atlas.py dot.gif -m 2048            # 超过 2048 宽就整体缩
    python gif2atlas.py dot.gif -o dot.atlas.png
    python gif2atlas.py dot.gif --dedupe           # 去掉重复帧（省空间）
    python gif2atlas.py dot.gif --skip 2           # 每隔 2 帧取 1 帧

网页版：https://qes001.github.io/gif2atlas/
仓库：  https://github.com/Qes001/gif2atlas
"""

import argparse
import math
import os
import sys

try:
    from PIL import Image, ImageSequence
except ImportError:
    sys.exit("需要 Pillow：pip install pillow")

# Windows 控制台默认 GBK，中文会乱码；能改就改成 UTF-8
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass


def load_frames(path, skip=0, dedupe=False):
    """返回 (frames[RGBA], 平均帧时长毫秒, (宽, 高))"""
    im = Image.open(path)
    if getattr(im, "n_frames", 1) <= 1 and im.format != "GIF":
        print(f"[警告] {os.path.basename(path)} 看起来不是 GIF，只取一帧", file=sys.stderr)

    frames = []
    durations = []
    size = im.size
    total = getattr(im, "n_frames", 1)

    for i, frame in enumerate(ImageSequence.Iterator(im)):
        if skip > 0 and i % (skip + 1) != 0:
            continue
        rgba = frame.convert("RGBA")
        if rgba.size != size:
            canvas = Image.new("RGBA", size, (0, 0, 0, 0))
            canvas.paste(rgba, (0, 0))
            rgba = canvas
        if dedupe and frames and list(rgba.getdata()) == list(frames[-1].getdata()):
            continue
        frames.append(rgba)
        durations.append(frame.info.get("duration", 0) or 0)

    if not frames:
        sys.exit("这个文件里没有可用帧")

    # 丢掉的帧不影响平均时长的估算：只用非 0 的时长
    valid = [d for d in durations if d > 0]
    avg_ms = sum(valid) / len(valid) if valid else 100.0
    print(f"[信息] {os.path.basename(path)}: {total} 帧，取用 {len(frames)} 帧，"
          f"单帧 {size[0]}x{size[1]}")
    return frames, avg_ms, size


def build_atlas(frames, size, columns=0, max_width=0):
    count = len(frames)
    fw, fh = size

    if columns <= 0:
        columns = int(math.ceil(math.sqrt(count)))
    columns = max(1, min(columns, count, 16))
    rows = int(math.ceil(count / columns))

    atlas = Image.new("RGBA", (fw * columns, fh * rows), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        x = (i % columns) * fw
        y = (i // columns) * fh
        atlas.paste(frame, (x, y))

    scaled = False
    if max_width > 0 and atlas.width > max_width:
        ratio = max_width / atlas.width
        new_size = (max_width, max(1, int(round(atlas.height * ratio))))
        atlas = atlas.resize(new_size, Image.LANCZOS)
        scaled = True

    return atlas, columns, rows, scaled


def main():
    ap = argparse.ArgumentParser(
        description="GIF -> 精灵表（AnimTex 着色器用）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="网页版：https://qes001.github.io/gif2atlas/",
    )
    ap.add_argument("input", help="输入 GIF")
    ap.add_argument("-c", "--columns", type=int, default=0, help="列数（0 = 自动按平方根）")
    ap.add_argument("-m", "--max-width", type=int, default=0, help="最大宽度，0 = 不缩放")
    ap.add_argument("-o", "--out", default="", help="输出 PNG（默认 <输入名>.atlas.png）")
    ap.add_argument("--dedupe", action="store_true", help="去掉与上一帧完全相同的帧")
    ap.add_argument("--skip", type=int, default=0, help="每隔 N 帧取 1 帧（降帧率）")
    args = ap.parse_args()

    if not os.path.isfile(args.input):
        sys.exit(f"找不到 {args.input}")

    out = args.out or (os.path.splitext(args.input)[0] + ".atlas.png")

    frames, avg_ms, size = load_frames(args.input, skip=args.skip, dedupe=args.dedupe)
    atlas, cols, rows, scaled = build_atlas(frames, size, args.columns, args.max_width)
    atlas.save(out, "PNG")

    fps = 1000.0 / avg_ms if avg_ms > 0 else 12.0
    fps = max(0.1, min(fps, 60.0))

    print()
    print(f"已生成: {out}  ({atlas.width}x{atlas.height})" + ("  [已缩放]" if scaled else ""))
    print()
    print("在材质里这样填：")
    print(f"    列数 Columns   = {cols}")
    print(f"    行数 Rows      = {rows}")
    print(f"    总帧数 Frames  = {len(frames)}")
    print(f"    播放速度 FPS   = {fps:.1f}")
    print()
    print("提示：材质里把 MainTex 的采样过滤设成 Point，否则帧边缘会渗色。")


if __name__ == "__main__":
    main()
