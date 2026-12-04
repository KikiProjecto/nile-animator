# 制作与导出

在 skill 目录运行以下命令。示例中的作品路径换为工作项目里的路径。已验证工具为 Blender 5.3、Python 3.10+ 和含 libx264/AAC 的 FFmpeg；proof 只需 Blender 和 Python。程序不在 PATH 时，渲染命令支持 `--blender` 和 `--ffmpeg`。可用 `--engine cycles`。输出目录用新目录或空目录。

## 新曲目用空盘底稿

先听实际剪辑，写一个项目内的 `my_world.py` 和 `look.json`。世界模块负责地点、动作、道具、封套与机关；底稿提供可工作的机械和共享的时间线。拍表以成片第零秒为起点。先把最难的一句做顺。以下三条分别是关键帧、带声排练和最终成片的正常入口。

```sh
python scripts/render.py --world ./my_world.py --config ./look.json --soundtrack ./aligned.wav --mode proof --out ./proof
blender --factory-startup -b ./proof/paper-vinyl.blend --python-exit-code 1 -P scripts/rehearse_phrase.py -- --mix ./aligned.wav --start 3 --end 5.5 --out ./review/phrase.mp4
python scripts/render.py --world ./my_world.py --config ./look.json --soundtrack ./aligned.wav --mode final --out ./film
```

试排时间换成自己的乐句。修改模块后重新构建工程。最终输出为 `paper-vinyl.mp4` 和 `paper-vinyl.blend`。提供的单曲混音会打包进新世界的工程；若主动制作无声视觉稿，可省去混音。选用足够长的音乐片段，编码器会用静音补齐过短的混音。核对最后一个有效声音和约定结尾。

### 单曲持续展开与换壳

```json
{
  "timeline": {"duration": 16, "land": 0.4, "bpm": 96, "fps": 60, "ending": "hold"},
  "resolution": [1920, 1080],
  "camera_locked": true,
  "camera": [1.6, -13.5, 6.3],
  "camera_target": [-1.0, 0.0, 1.25],
  "camera_width": 9.7,
  "proof_times": [0, 0.42, 3.6, 8.25, 12, 15.96]
}
```

新世界默认固定全景、横版 1920×1080；用实际最高与最宽的姿态调 `camera_target` 和正交宽度。24、48、60 fps 按动作和预算选择。`timeline.bpm` 决定转速尺度，音乐的实际触发点另外采样。需要旧式轻推镜时可明确设置 `camera_locked: false` 并自行确认构图。制作不同画幅时用 `resolution`。

| 接口 | 如何使用 |
| --- | --- |
| `build(stage)` | 在模块里建立对象并返回 `update(frame, seconds, beat, spin)`。beat 从落针开始累计，spin 是弧度。持续运动使用连续位置与时间，冲击按录音的帧表触发。 |
| `stage.place`、`stage.rotor`、`stage.add_floor` | 地纸和承重件共用盘面局部空间。以 `support_ready(x,y)` 得到扇区铺稳的拍位，再让物件展开。`hold` 用 `stage.unfold(beat,start,rise)` 一次展开；要收折用 `ending: lift`、`lift` 秒和倒序的退场动作。 |
| `build_case(stage)`、`build_arm(stage)` | 可分别实现。覆写哪组就隐藏哪组旧几何。底座托住盘圈与转轴；可动臂、配重接 `stage.arm`，局部 +X 朝唱头。`arm_length` 给平面长度，`pivot.location` 给轴座位置，`needle_xy` 为世界落针点。保有原针尖、悬臂、铰链和真实间隙。 |
| `stage.cover`、`stage.ground`、`stage.camera` | 封面朝局部 −Y。可换封套印面与承托材料，将远景板挂在相机下或建远处的实体景，留意天空和飞行路径的明暗。 |
| `stage.surface(name, kind, hex_color)` | kind 为 `paper`、`lacquer`、`brushed_metal` 或 `water`。同一盏光下比较不同表面的高光。六位十六进制色值不带井号。`stage.materials` 接口也可用。 |
| 灯位与亮度 | `key_position`、`key_size`、`key_light`、`key_power` 控制主光，`rim_light/rim_power`、`fill_light/fill_power` 控制边光与补光（分别是两个键）。`ambient` 与 `ambient_strength` 控制环境色和强度。按底座、盘片和主角的全景反射调灯。 |

可查 [Blender 底稿与所有 stage 方法](../assets/stylus_stage.py)、[时间线](../assets/world_timeline.py)、[材料诊断](set-and-hardware.md)。沿用旧项目时可显式配置原画幅、宽度和运镜。若世界模块引用旧版底稿代码，把配套模块一并复制。

### 雕刻独立唱头

自订拾音头时实现 `build_head(stage)`。它接管唱头壳、固定螺钉、唱头和针托的外形；底稿继续驱动可动支架、真实悬臂与针尖。把新壳接到 `stage.arm`，以其局部 `x=stage.arm_length` 定位，在当前底稿中与局部 `z≈−0.294` 的悬臂根部接合。旧世界只覆写唱臂时会继续沿用原唱头。可直接对照[雪岸样片](lakeshore.md)。

## 双轨模板《街角开舞》

```sh
python scripts/render.py --preset sidewalk --mode proof --out ./street-proof
python scripts/render.py --preset sidewalk --mode final --out ./street-film
blender -b ./street-proof/paper-vinyl.blend --python-exit-code 1 -P scripts/check_sequence.py
```

24 秒、24 fps，final 为 1800×1200。默认在本地合成原创音乐与拟音。替换两轨可用 `--tracks ./a.wav ./b.wav --track-starts 2 4.5`，每轨需 9.856 秒可用素材。可复制 [scene.json](../assets/scene.json)、[sidewalk_groove.py](../assets/sidewalk_groove.py) 和同级的字体目录，用 `--scene`、`--config` 指向自己的副本。地纸、角色足点与收折顺序由 `plan_support`、`resolve_exits` 等函数共同处理；更改动线后再跑检查。

## 单轨模板《控制室》

```sh
python scripts/render.py --preset control-room --mode proof --out ./room-proof
python scripts/render.py --preset control-room --mode final --out ./room-film
blender -b ./room-proof/paper-vinyl.blend --python-exit-code 1 -P scripts/check_control_room.py
```

24.5 秒、24 fps，final 为 1608×1072。自带合成配乐。用 [control_room.json](../assets/control_room.json) 改封套、字体、材料或 `onsets.kick/reply` 的 32 个成片秒数。若改 Python 场景，同目录保留 [control_room_cues.py](../assets/control_room_cues.py) 与字体文件。原机关的节拍约 89 BPM，换歌要重排旅行、回弹和实际起音。新地点优先走新世界入口。

### 成片音轨对齐

全片要求固定全景时，可先在工程中逐帧检查机位与视锥。用 `--object` 重复传入需要留边的具体网格名（如封套、底座），对旋转件可选机身上的小型见证部件。包围盒是保守估算；自然遮挡、泛光和编码后的构图仍须目视。[全景检查脚本](../scripts/check_wide_shot.py)

```sh
blender -b ./film/paper-vinyl.blend --python-exit-code 1 -P scripts/check_wide_shot.py
```

```sh
python scripts/check_audio_sync.py --source ./track.m4a --film ./film/paper-vinyl.mp4 --media-in 18 --film-in 1.2 --anchors 19 24.5 31 --limit-ms 20
```

检查原曲媒体时间、截取点和成片入点。从**导出的画面**独立认出约定的接触帧，按锚点顺序追加 `--visual-frames`、`--fps`、`--visual-limit-ms`。时间均用同一基准。恒定偏移先查起点，逐渐走偏先查帧率、变速和重采样。传播故意延后时，测量响应的先后与方向。低相关性应换一个辨识度高的锚点。

正常速度看完整文件，再抽查首拍、背面、最高点、休止、重入和末帧。用 FFprobe 核对流与时长，FFmpeg 整片解码。若交付工程，将它复制到另一目录回读，用打包的纹理、声音和可用字体渲一张相同画幅。[带声试排](beat-rehearsal.md) · [《夜樱双鹤》可离线检查的工程](yozakura.md)
