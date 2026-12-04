---
name: paper-vinyl
description: Design and render a music-synced miniature world on a playing record. Default to realistic 3D scenery on the disc, a locked whole-player shot and a recurring physical beat action. Use for 唱片微缩景观、黑胶音乐动画、唱片折纸、落针与盘面卡点.
license: MIT
metadata:
  author: Rain-dust
  version: "3.1.0"
---

# Paper Vinyl · 唱片上的微缩世界

新作默认在**唱片上制作写实立体场景**。以真实形体、受力、尺度和光照表现草木、建筑、人物与气候。唱机本体、封套、底台按独立的工业设计和所在环境来做。用户明确选择折纸、书页或旧预设时才走对应的纸艺路线。修片沿用已经认可的音乐版本、镜头和动作，用户新的视觉要求优先。

**每次音乐委托都要有一个能被数出来的重复动作。** 指定一个实物、一个可听的重复事件、一个在全景里可定位的接触点。静音时能预测下一次，带声时重合。实际录音里的休止与节奏变化要反映在动作上。默认固定整机全景，封套、盘缘、机脚和唱头均可辨认。[写实造景、转盘遮挡与动作验收](references/real-miniatures.md)

首轮制作直接从[首轮交稿与原片回读](references/first-delivery.md)进入。把歌曲自己的动作、承托、显露和最难的一句放进同一个最终机位，保存首份完整带声剪辑与制作输入，再和交付版同时间码复核。

## 从录音到可交付成片

1. **定落点。** 从实际录音标出听者最容易跟随的一句，选择普通速度下能看清的冲击和回程。建立事件秒表，把已确认的起音转成帧。让另一个连续动作承担旋律。[拍表、休止与密度](references/beat-driven-scenes.md)
2. **定场所。** 画出两种能发生这个动作的场所，选一种匹配情绪的布景。给近景、中景和远景分别安排尺度、遮挡和留白；决定手、枝条、桨、布料或阀件怎样接触。唱机轮廓可安静托景，承托面要接到机脚，并能看出它延伸到哪里。[场所选择](references/music-led-worlds.md) · [整机与材料](references/set-and-hardware.md)
3. **定显露顺序。** 从最终机位挑开场、局部可见、整景可读和转背四种盘面朝向。用前后距离、朝向、初相位和角速度控制谁先出现。要写实时，用真实物体的位移、遮挡、重力或光线变化引导观看；有折叠机构的题材可按承重顺序展开。[场景调度](references/direction.md)
4. **排最难的一句。** 在固定全景里连看数次触发，核对接触帧、屏幕位置和恢复过程。先看缩小的静音试片能否数拍，再带声原速播放。若机关消失在转背里，调整支点、转动范围或把可见回应传到盘面前缘。拍点清楚后，再看是否过亮、是否盖住主景。[带声排练](references/beat-rehearsal.md)
5. **交付。** 验证起止、画幅、帧率、解码与音轨偏移，抽查关键事件实际画面。让约定的可编辑工程在别处重新打开，确认声音、字体和贴图就位。[命令与依赖](references/production.md)

## 对照物

新作在开录前实渲一个空盘全景。把图缩到手机宽度，沿外缘指出底座最宽处、收腰处与承重点，再沿唱臂指出配重、铰轴、拾音头和针尖。读起来仍是方盒与细杆，就回到网格改平面轮廓、侧剖面与端部接合。新世界可分别实现 `build_case`、`build_arm` 和 `build_head`。[从空盘到满景的实作对照](references/lakeshore.md)

先决定观众从哪里看进去，再布置中央景物。用一组有体量的近景建立地点，中景留一处开口给主要动作，远景用尺度、雾和反光交代距离。用一处主色串起视线。按音乐决定哪一层先出现，抽看四分之一圈和半圈时，检查重点能否从遮挡中重新出现。

- 研究传统纸艺版本时可打开[《夜樱双鹤》全景拆解](references/yozakura.md)。同机位实帧、可编辑的无声灯光样板和实际拍位解释每个选择为什么有效。
- 造型拿不准时看[同一把琴的两种外壳](references/first-cut.md)。节拍过密时看[鼓槌的回程](references/attack-and-rebound.md)与[稀疏落露](references/dewfall.md)。飞行生硬时看[路径与尾迹](references/flight-and-trails.md)。多声部或段落转折可看[连续灯光接力](references/flow-and-pulse.md)与[列车停车和放行](references/phrase-choreography.md)。
- 新录音在 Blender 路线从 `scripts/render.py --world` 制作。已有 Three.js 工程也可在最终渲染器逐帧排练和导出，通用成片检查使用相同的首轮流程。明确要复现《街角开舞》或《控制室》时，分别使用 `sidewalk`、`control-room` 预设。[运行命令与依赖](references/production.md)
- 换一首原声试做时，可运行[《日光榨橙机》](references/day-press.md)。同一机位和节奏判断，在白昼吧台变成压杆触底、叶尖回弹。
