# PIXEL MUSK · 像素版马斯克

一个 80×90 的像素角色企划：深蓝西装、白衬衫、火星、星空，以及一枚随时准备升空的像素火箭。

> 🌐 在线试玩：[https://richa-yuan.github.io/pixel-musk/](https://richa-yuan.github.io/pixel-musk/)

![Pixel Musk 海报](pixel-musk-poster.png)

![Pixel Musk 循环动画](pixel-musk.gif)

## 交付物

| 文件 | 说明 |
| --- | --- |
| [index.html](index.html) | **单文件交互页**，双击即可打开；字体、图层和数据全部内嵌，不依赖网络。 |
| [pixel-musk-poster.png](pixel-musk-poster.png) | 1200×1500 成品海报：复古游戏角色卡排版。 |
| [pixel-musk-scene.png](pixel-musk-scene.png) | 800×900 纯画面版，没有海报文字，适合直接做头像 / 壁纸 / 配图。 |
| [pixel-musk.gif](pixel-musk.gif) | 400×450 循环动图：眨眼、星光闪烁、火箭发射，约 3.96 秒一循环。 |
| [assets/musk-subject.png](assets/musk-subject.png) | 80×90 透明主体精灵，带 1px 墨线轮廓，34 色。 |
| [assets/musk-scene-80x90.png](assets/musk-scene-80x90.png) | 80×90 完整场景原图，57 色。 |
| [preview-desktop.png](preview-desktop.png) / [preview-mobile.png](preview-mobile.png) / [preview-launch.png](preview-launch.png) | 交互页桌面、手机与火箭发射中的截图。 |

## 交互页能做什么

- **LAUNCH ROCKET**：点击按钮、点击画面，或按 `Space`。火箭带着像素尾焰粒子升空，画面会轻微震动，结束后自动归位。
- **自动眨眼**：每隔几秒眨一次；按 `B` 可手动触发。
- **三种配色**：`ORBIT`（默认）/ `MARS`（火星暖色）/ `NIGHT`（夜航紫蓝）。按 `1` `2` `3` 切换，按钮与背景强调色会跟着变。
- **像素音效**：右上角 `SFX OFF / ON` 或按 `M` 开关；用 WebAudio 现场合成方波，不带任何音频文件。
- **DOWNLOAD PNG**：导出当前配色的 800×900 PNG。CSS 里的配色滤镜也会在导出时重新应用。
- **像素级清晰**：画布按 80×90 绘制；页面会把显示尺寸吸附到 80 的整数倍（桌面 8×，手机 4×），避免非整数缩放造成的像素大小不一。
- **响应式 + 无障碍**：窄屏自动改为单列；`aria-live` 气泡播报、按钮 `aria-pressed` 状态、键盘焦点环、`prefers-reduced-motion` 降级都已处理。

> 快捷操作：`Space` 发射 · `B` 眨眼 · `1–3` 换色 · `M` 音效。

## 画面是怎么做出来的

不是给照片套一层“像素滤镜”，而是把参考照片拆成可控的像素图层：

1. **取骨相**：以 U.S. Air Force 2022 年新闻照片为参考，裁成 800×900，再缩到 80×90 网格；人物蒙版由 macOS Vision 的人物分割生成（[reference/person-mask-907x1197.png](reference/person-mask-907x1197.png)）。
2. **重取色**：用自定义色阶分别映射西装（8 级深蓝）、头发（6 级暖棕）、皮肤（10 级蜜桃色）、衬衫（5 级冷白）和中性色；不是直接保留照片颜色。
3. **像素化**：在 80×90 网格上重画轮廓，外沿加 1px 墨色描边；脸部的眼睛位置保留到可以让系统在 80×90 原图上继续识别人脸。
4. **独立图层**：火星（带陨石坑、极冠、受光边缘）、小月亮、46 颗星、4 个四角闪光、7×15 像素火箭和 18 个拖尾像素，都在独立图层上用代码逐像素绘制，和人物图层分开，交互页才能让火箭动起来。
5. **海报排版**：在 600×750 原生画布上用 Silkscreen 像素字体排好版，再最近邻放大 2 倍到 1200×1500。所有文字都做了二值化阈值处理，边缘保持硬朗。
6. **交互页**：Canvas 负责动画，CSS 负责外壳与响应式；字体和 PNG 全部内嵌到单个 HTML 文件里。

核心数字：**80×90 = 7,200 个像素**，人物 34 色，完整场景 57 色，火箭 7×15 像素，海报 1200×1500。

## 复现 / 修改

需要 Python 3、Pillow、numpy。字体和人物蒙版已经放在项目里。

在仓库根目录（本机工作区为 `pixel-musk/`）运行：

```bash
python3 tools/prepare_reference.py   # 裁切参考照片与人物蒙版到 80×90
python3 tools/build_subject.py       # 重新映射人物调色板 → assets/musk-subject.png
python3 tools/build_scene.py         # 绘制火星 / 星空 / 火箭并合成 → assets/musk-scene-80x90.png
python3 tools/build_poster.py        # 排版并导出 1200×1500 海报
python3 tools/build_gif.py           # 导出 GIF 与 800×900 纯画面
python3 tools/build_web.py           # 把字体与图层内嵌进 index.html
```

想改画风，优先看 [tools/build_subject.py](tools/build_subject.py) 里的 `PALETTE` 与各区域的映射范围；想改动作节奏，看 [tools/web-template.html](tools/web-template.html) 里的 `startLaunch()`、`drawFrame()` 和 `META.blink`。`tools/vision_mask.swift` 是可选的人物蒙版生成脚本（仅 macOS；它输出 Vision 内部的 1512×2016 蒙版，随仓库附带的 `reference/person-mask-907x1197.png` 是把它缩放到原图尺寸后的版本），正常复现不需要重新运行它。

## 已验证

- 无头 Chrome 在 1440、1240、1170、1169、1100、1024、820、768、600、560、430、390、360、320 px 宽度下测试：无横向溢出，标题与徽章不重叠。
- 页面无 console error / pageerror；`Space`、画面点击、按钮、`B`、`1–3`、`M` 快捷键均生效。
- 发射时 Canvas 像素哈希发生变化，动画结束后恢复为待机状态；按钮禁用与恢复逻辑正常。
- 下载按钮产出 800×900 PNG；切换 `MARS` 后导出的图片像素确实不同。
- 手机 390 px 宽度下 Canvas 显示为 320×360（4×），内部位图为 80×90；无横向溢出。

## 参考与署名

- **参考照片**：U.S. Air Force photo by Trevor Cokley, *USAFA hosts Elon Musk*, 2022-04-07，经 Wikimedia Commons 的 [Elon Musk Colorado 2022 (cropped2).jpg](https://commons.wikimedia.org/wiki/File:Elon_Musk_Colorado_2022_(cropped2).jpg) 获取；Wikimedia Commons 标注为 **Public domain**。
- **字体**：[Silkscreen](https://fonts.google.com/specimen/Silkscreen)，Copyright 2001 The Silkscreen Project Authors，SIL Open Font License 1.1（见 [assets/fonts/OFL.txt](assets/fonts/OFL.txt)）。
- **性质**：非官方粉丝作品（unofficial fan art），与 Elon Musk 本人及其公司无关联，也不暗示其背书。海报上的能力值（如 `SLEEP 01`）是游戏角色卡式的玩笑，不是事实陈述。
- 人物肖像的像素化表达来自上述公有领域参考照片；火星、火箭、星空、海报版式、交互页面与全部代码为本次创作新作。
