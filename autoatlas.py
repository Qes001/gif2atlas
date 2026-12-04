#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
autoatlas.py —— gif2atlas 的「双击即用」入口（打包成 exe 用）

行为：
    * 不带参数双击：扫描 exe 所在目录的所有 *.gif，逐个转成同名 .atlas.png
    * 把 gif 拖到 exe 上：只转拖进来的那些
    * 转换结果和该填的参数直接打印在窗口里，结束时等你按回车再关

打包：
    powershell -ExecutionPolicy Bypass -File .\build-exe.ps1
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gif2atlas  # noqa: E402

# 最大宽度：0 = 不缩放。想限制图集尺寸就改这里（例如 2048）
MAX_WIDTH = 0

BANNER = "GIF → 精灵表（AnimTex）"


def app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def find_gifs(folder):
    result = []
    for name in sorted(os.listdir(folder)):
        if name.lower().endswith(".gif"):
            full = os.path.join(folder, name)
            if os.path.isfile(full):
                result.append(full)
    return result


def convert_one(path):
    out = os.path.splitext(path)[0] + ".atlas.png"
    frames, avg_ms, size = gif2atlas.load_frames(path)
    atlas, cols, rows, scaled = gif2atlas.build_atlas(frames, size, 0, MAX_WIDTH)
    atlas.save(out, "PNG")

    fps = (1000.0 / avg_ms) if avg_ms > 0 else 12.0
    fps = max(0.1, min(fps, 60.0))

    print("  输出     : %s (%dx%d)%s" % (out, atlas.width, atlas.height,
                                        "  [已缩放]" if scaled else ""))
    print("  材质填值 : Columns=%d  Rows=%d  Frames=%d  FPS=%.1f"
          % (cols, rows, len(frames), fps))
    return cols, rows, len(frames), fps


def main():
    print("=" * 62)
    print(" " + BANNER)
    print("=" * 62)

    args = [a for a in sys.argv[1:] if a.lower().endswith(".gif") and os.path.isfile(a)]

    # 双击运行时 stdin 是控制台（窗口会在结束时关掉，所以要停一下）；
    # 被脚本/管道调用时 stdin 不是终端，就别卡住
    interactive = sys.stdin is not None and sys.stdin.isatty()

    if args:
        targets = args
        print("拖入 %d 个文件" % len(targets))
    else:
        folder = app_dir()
        targets = find_gifs(folder)
        print("扫描目录: %s" % folder)
        if not targets:
            print()
            print("这个目录里没有 .gif 文件。")
            print("把 GIF 放到 exe 旁边再双击，或者直接把 GIF 拖到 exe 上。")
            if interactive:
                input("\n按回车退出…")
            return 1
        print("找到 %d 个 GIF" % len(targets))

    ok, fail = 0, 0
    for i, path in enumerate(targets, 1):
        print()
        print("[%d/%d] %s" % (i, len(targets), os.path.basename(path)))
        try:
            convert_one(path)
            ok += 1
        except Exception as e:  # 单个文件出错不影响其余的
            print("  失败: %s" % e)
            fail += 1

    print()
    print("-" * 62)
    print("完成：成功 %d 个，失败 %d 个" % (ok, fail))
    print("材质里把 MainTex 采样过滤设成 Point，否则帧边缘会渗色。")
    print("网页版: https://qes001.github.io/gif2atlas/")

    if interactive:
        input("\n按回车退出…")
    return 0 if fail == 0 else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
