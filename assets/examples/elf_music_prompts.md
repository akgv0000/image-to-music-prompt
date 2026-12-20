# 示例：银发精灵露台图

用本 skill 对一张日系动漫插画的完整演示。画面是一位银发精灵女性站在临湖石质露台上，深藏青长裙配黑色蕾丝，午后强光，神情清冷疏离。

## 语义层

- 主体与场景：成年精灵女性，临湖露台，石栏杆与石柱，远景湖面与晴空。
- 媒介与画风：高品质日系动漫插画，半写实精细渲染，商业插画质感。
- 年代与文化：西式奇幻贵族服饰，金色十字纹样带一点宗教仪式感，但不指向具体宗教音乐。
- 叙事瞬间：凝固的站姿，低头侧望，像乐曲展开前的静止或间奏的留白。
- 情绪：清冷、优雅、疏离，阳光明亮但人物不热烈，明暗情绪有反差。
- 暗示的声音：湖面微风、远处水声、裙料轻响，没有人群和机械声。

## 信号层

脚本测量结果见 `elf_example_report.md`，关键数值如下。

- 亮度 0.621，对比度 0.73，饱和度 0.168，暖度 0.532。
- 主导色相偏红但集中度只有 0.541，高饱和点缀色是红、蓝、天蓝三家竞争，肤色对色相判断有干扰，调性置信度标为中。
- 边缘密度 0.417，信息熵 0.924，负空间 0.579。蕾丝纹理抬高了边缘和熵，但画面本身安静，速度需要语义层下调。
- 效价 0.534，唤醒度 0.528，张力 0.595，判为 C Dorian，清冷中带希望，与语义情绪吻合。
- 扫描旋律 16 步：F5 F5 D#5 D5 C5 A#4 F4 F4 F4 D#5 D#5 A4 A4 C5 D#5 F5，波浪轮廓，中段下沉后回升。
- 节奏型密度 0.688，和声按扫描四段为 Gmaj7、D#sus4、Fsus4、Gmaj7，能量峰值在第二段。

## 冲突与取舍

- 脚本速度 100 BPM 偏快。边缘密度主要来自蕾丝和发丝等静态细节，不是运动能量。音乐化版下调到 84 BPM。
- 脚本曲风提示是电影感器乐流行。语义层修正为奇幻新古典，乐器换成竖琴、弦乐和钢片琴，保留脚本的调式、旋律轮廓和段落能量。
- 脚本编曲判为密集。负空间其实不小，音乐化版改为中等密度，副歌段再加密。

## 三个变体

### 忠实版

贴近扫描数据，不做语义修正。

```text
cinematic instrumental pop, instrumental, bittersweet, flowing, 100 BPM, 4/4, C dorian, high strings and bells, bright piano, warm acoustic bass, airy synth pads, wave-like undulating melody, dense layered arrangement, medium plate reverb, polished production, no vocals, no lyrics
```

### 音乐化版（推荐）

```text
fantasy neoclassical instrumental, elegant and aloof, sunlit lakeside terrace mood, 84 BPM, 4/4, C dorian, harp arpeggios, solo violin, felt piano, celesta sparkle, wave-like melody that sinks in the middle and rises back, sparse intro, flowing build, luminous peak, quiet release, medium hall reverb, polished and airy production, no vocals, no lyrics
```

中文版：

```text
奇幻新古典纯音乐，优雅清冷，临湖露台的午后阳光感，84 BPM，4/4拍，C Dorian调式，竖琴琶音、独奏小提琴、毛毡钢琴与钢片琴点缀，旋律波浪起伏、中段下沉后回升，稀疏引入、流动推进、明亮高潮、安静收束，中等大厅混响，通透精致的混音，无人声无歌词
```

### 风格重混版

保留旋律轮廓和调式，换成梦幻慢板电子。

```text
dreamy downtempo electronic, instrumental, cool and distant, 88 BPM, 4/4, C dorian, soft synth pads, muted plucked synth, gentle sub bass, vinyl warmth, wave-like melody over a slow four-chord loop, sparse arrangement with long silences, large reverb, no vocals, no lyrics
```

## 负面提示词

```text
no vocals, no lyrics, no artist imitation, no heavy drums, no sudden genre changes, avoid cheerful pop chords
```

## 附带交付

- `elf_example_report.md`：脚本完整报告。
- `elf_example_spec.json`：结构化规格，含全部指标与三版草稿提示词。
- 扫描旋律与和声根音的 MIDI 可用脚本 `--midi` 参数重新生成，导入编曲软件换音色。仓库不附带二进制示例文件。
