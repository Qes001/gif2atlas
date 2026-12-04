# GIF → 精灵表（Spritesheet）

给 Koikatsu `AnimTexToon` / `AnimTexUnlit` 着色器准备帧图的小工具。
着色器不能解码 GIF，只能在「一张网格图里按格取样」，所以 GIF 要先烘成精灵表。

三种用法，结果完全一样，随便挑：

| 版本 | 入口 | 说明 |
|---|---|---|
| 网页版 | <https://qes001.github.io/gif2atlas/> | 拖进去就出图，**文件不上传**，零安装；能直接把 GIF 贴到 UV 图上并给出 Tiling / Offset |
| EXE 版 | 双击 `gif2atlas.exe` | 自动转换 exe 所在目录的所有 GIF，无需装 Python |
| Python 版 | `python gif2atlas.py dot.gif` | 批量/脚本化用，需要 Pillow |

## EXE 版

把 `gif2atlas.exe` 放进一个文件夹，**GIF 也放进去，双击 exe** 即可：

```
D:\贴图\
├─ gif2atlas.exe
├─ 抖动.gif
└─ 流动.gif
```

双击后生成 `抖动.atlas.png`、`流动.atlas.png`，窗口中直接打印该填的参数：

```
[1/2] 抖动.gif
[信息] 抖动.gif: 6 帧，取用 6 帧，单帧 24x24
  输出     : D:\贴图\抖动.atlas.png (72x48)
  材质填值 : Columns=3  Rows=2  Frames=6  FPS=12.5
```

也可以把 GIF **直接拖到 exe 图标上**，只转拖进来的那些。

窗口会在结束时停住等回车，方便看参数（被脚本调用时不会卡住）。

自己打包：`powershell -ExecutionPolicy Bypass -File tools\build-exe.ps1`

## 网页版

整页就是 **UV 合成**：

- **拖拽识别**：把文件直接拖进页面就行 —— `.gif` 当动画，PNG / JPG / WEBP 当 UV 底图；一次拖两个（GIF + 底图）也能自动各归各位
- 也可以点选，或 `Ctrl+V` 粘贴
- 浏览器原生 `ImageDecoder`（WebCodecs）解码，读每帧时长 → 自动算建议 FPS
- 自动排版（≈√n 列），也可手动指定列数
- 直接给出要填进材质的 `列数 / 行数 / 总帧数 / FPS`，可一键复制
- 导出干净合成图（透明通道保留）

**限制**：只有 Chromium 系支持 `ImageDecoder` —— **Edge / Chrome 94+**。Firefox 会给出明确提示。

本地打开直接双击 `index.html`，不需要服务器。

## UV 合成

把精灵表贴到 UV 图（或任意底图）的指定位置，导出一张合成图，再用材质的 **Tiling / Offset** 把着色器的采样范围框到那块区域。
地址 <https://qes001.github.io/gif2atlas/>。

1. **UV 贴图**：选一张底图（游戏里导出的 UV 布局、衣服原贴图都行）。不选也可以，画布默认 1024×1024，宽高可改。
2. **GIF**：解码后排成精灵表，自动居中放到画布上。
3. **摆位置**：拖动画布里的图移动，拖右下角蓝色方块缩放；也可以直接填 `X / Y / 宽 / 高`（都是整张图片的值，单位是画布像素）。勾了「锁定宽高比」后缩放不变形，按住 `Shift` 临时反过来。
   快捷按钮：**回到居中**、**铺满画布**（按比例缩到画布内）、**原始尺寸**（1:1，居中）、**画布 = 图集**（画布改成图集大小，导出即为纯精灵表）。
4. **下载 PNG**：导出的是干净合成图（没有棋盘格、网格线、边框、手柄），底图按原样不透明。只想要纯精灵表就点「画布 = 图集尺寸」，画布和区域都会变成图集大小，导出结果就是图集本身。
5. **填材质**：页面下方给出 `Tiling / Offset`，填到 `MainTex` 的贴图缩放/偏移上。

为什么要 Tiling / Offset：合成图比精灵表大，着色器默认按 `0–1` 采样整张图，会把 UV 图的其他部分也切进帧里；把采样范围框到 GIF 区域后，帧格才对得上。
如果 ME 里没法改贴图的缩放/偏移，就别用合成图，直接把纯精灵表贴上去（此时 `Tiling = 1,1`、`Offset = 0,0`）。

## Python 版

```bash
pip install pillow

python gif2atlas.py dot.gif                 # 自动列数
python gif2atlas.py dot.gif -c 8            # 指定 8 列
python gif2atlas.py dot.gif -m 2048         # 超过 2048 宽整体缩小
python gif2atlas.py dot.gif -o out.png      # 指定输出
python gif2atlas.py dot.gif --dedupe        # 去掉与上一帧相同的帧
python gif2atlas.py dot.gif --skip 2        # 每隔 2 帧取 1 帧（降帧率）
```

会打印：

```
已生成: dot.atlas.png  (72x48)

在材质里这样填：
    列数 Columns   = 3
    行数 Rows      = 2
    总帧数 Frames  = 6
    播放速度 FPS   = 12.5
```

## 帧的排列顺序

**左上角开始，先向右，再换行**：

```
+----+----+----+
| 0  | 1  | 2  |
+----+----+----+
| 3  | 4  | 5  |
+----+----+----+
```

正好是 `AnimTex` 着色器假定的顺序（着色器内部把 V 轴翻转过，所以不需要手动镜像）。

## 填进材质的参数

| 参数 | 填什么 |
|---|---|
| `MainTex` | 生成的 `.atlas.png` |
| `Columns` / `Rows` | 工具打印的列数 / 行数 |
| `FrameCount` | 实际帧数（≤ 列×行） |
| `FPS` | 工具打印的建议值，再按手感微调 |
| `PingPong` | 1 = 来回播，0 = 循环 |
| `FrameOffset` | 多个物件想错开时填不同起始帧 |
| `TimeScale` | 0 会定格，1 正常 |

## 注意

- 精灵表是**严格等分网格**，没有帧间边距；材质里把采样过滤设成 **Point**，否则帧边缘会渗色。
- 大图集（>4096）建议限宽 2048，KK 对 2 的幂尺寸更友好。
- 网页版和 Python 版的帧顺序、网格算法一致，同一张 GIF 出来的图可以直接互换。

## 配套着色器

`AnimTexToon` / `AnimTexUnlit` 打包在 `MUSE.AnimTex.zipmod` 里（Koikatsu，MaterialEditor 3.5+）。
参数中文说明见 zipmod 的 manifest 描述。

## 维护

`deploy-pages.ps1` 会把 `index.html`、`README.md`、`gif2atlas.py` 一起推到 GitHub Pages 仓库：

```powershell
.\deploy-pages.ps1              # 仓库不存在则创建，然后推送 + 开 Pages
.\deploy-pages.ps1 -NoCreate    # 只推送
```
