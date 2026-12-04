# 唱片微缩世界 · Paper Vinyl 3.1

把一段音乐做成唱片上的写实立体景观。固定整机镜头里，一个可辨认的实物在每个选定的重音反复响应。唱片上的树、建筑、人物和水面按真实受力与光照来制作，纸艺仍可显式选择。

![写实雪岸与朱伞的转盘全景](skills/paper-vinyl/references/silk-snow-wide.webp)

**解压使用。** 将发行 ZIP 中完整的 `paper-vinyl` 文件夹放入目标项目的 `.agents/skills/`，或放入个人的 `~/.codex/skills/`。保留素材、脚本、字体及许可证的相对目录。在仓库中，等价的安装源为 [skills/paper-vinyl](skills/paper-vinyl/)。在新会话中调用：

> 用 $paper-vinyl 给这段音乐做一支唱片微缩景观，让一个物理动作反复踩拍，直接交付 MP4 和可编辑工程。

如果使用仓库安装器，从已包含目标版本的仓库安装后，检查 `SKILL.md` 的 `metadata.version`。要使用手上的确切版本，可直接解压发行包。

## 首份完整带声片

先在最终机位排练主要动作，封存第一条完整带声片。3.1 可以从导出的 MP4 核对实际动作相对休止姿态及完整设计行程的剪影变化，并比较首片与母版的制作输入。[制作步骤与检查命令](skills/paper-vinyl/references/first-delivery.md)

## 先看哪里

- [雪岸与断桥的整机实帧](skills/paper-vinyl/references/lakeshore.md)对照空盘与展开时的轮廓。新作可以从底座一直雕到独立的拾音头，并继续使用可落针的悬臂。

- [日光榨橙机](skills/paper-vinyl/references/day-press.md)附六秒原创试音、动作源码和完整命令，可复现白昼场景里的压合与休止。

- 打开[夜樱双鹤拆解与无声样板](skills/paper-vinyl/references/yozakura.md)。看空盘外缘的反光、纸树与晚天的明暗差，再比较第 261、304、347 帧的离檐与落水。可拆灯位、着色节点和关键帧。
- 换歌时，从[听感和场所的对应](skills/paper-vinyl/references/music-led-worlds.md)开始。[材质与整机设计](skills/paper-vinyl/references/set-and-hardware.md)将“有质感”落到光照、厚度、边缘与运动；[节拍工具](skills/paper-vinyl/references/beat-driven-scenes.md)帮助检查稳定脉冲和候选休止。
- 自带《街角开舞》与《控制室》两个可直接渲染的原创配乐示例。[命令、输出规格和新世界接口](skills/paper-vinyl/references/production.md)

从技能目录运行现成的样片：

```sh
python scripts/render.py --preset sidewalk --mode proof --out ./proof
python scripts/render.py --preset control-room --mode final --out ./film
```

运行环境为 Python 3.10+、Blender 5.3、FFmpeg。工程和已打包的材质样板可以直接在 Blender 查看。新曲目使用本地可用的音轨；无声样板包含画面资产与拍点，不附商业录音。

**English.** Install the entire skill directory, then invoke `$paper-vinyl` with a recording. The agent authors a song-specific world, rehearses the most difficult phrase in the final wide shot and exports the film. Both legacy presets retain their original scores and render commands.

代码与文档使用 [MIT 许可证](LICENSE)。字体使用 SIL Open Font License，见 [Barlow](skills/paper-vinyl/assets/fonts/Barlow-OFL.txt) 和 [DM Serif Text](skills/paper-vinyl/assets/fonts/DMSerifText-OFL.txt)。
