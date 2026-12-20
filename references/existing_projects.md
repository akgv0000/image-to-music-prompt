# 既有项目参考

设计本 skill 时参考过的图像转声音项目和研究。借鉴的是映射思路，不复制代码和文案。

## 经典图像发声

- Virtual ANS 是俄罗斯 ANS 光电合成器的软件复刻。纵轴是音高，横轴是时间，扫描声谱图或导入的图像发声，微分音和频谱质感是它的标志。本 skill 的横向扫描借用了这个坐标系，但把连续频谱量化成调式音阶，换取旋律的可唱性。参考 https://www.soundonsound.com/reviews/warmplace-virtual-ans 和 https://www.gearnews.com/virtual-ans-generates-musical-wonders-from-images-sounds-and-sonograms/ 中关于扫描方式的描述。
- Photosounder 把图像当声谱图读写。左到右扫描，像素亮度对应频率能量，暗部给低而弱的音，亮部给高而亮的音。本 skill 借用了亮度与音区、能量的对应，但加入了色相定调和边缘定节奏。参考 https://dhq.digitalhumanities.org/vol/15/1/000508/000508.html 中对它的描述。
- SonicPhoto 和 Paint2Sound 是同类早期应用。Paint2Sound 把每行像素当频带，颜色定频带，亮度定振幅。它们的共同局限是不考虑情绪，本 skill 用效价和唤醒度补这一层。

## 情绪映射研究

- Generating Music from an Image 一文用 HSV 色彩模型连接音乐元素。色相、饱和度和明度分别关联音调、音高、节奏和响度，图像从左到右、从上到下扫描生成音符序列，并用情绪评分验证。本 skill 的 HSV 指标、双向扫描和情绪维度都受它启发，但映射阈值是自行标定的。参考 https://www.researchgate.net/publication/286331343_Generating_Music_from_an_Image
- 考古图像发声研究把像素数据映射到时长、响度、音高、音色和节奏，强调发声是一种带叙事的转译而非还原。本 skill 报告中区分测量与推断，正是这个态度。参考 https://intarch.ac.uk/journal/issue56/8/full-text.html

## 开源实现

- image2sound 提取亮度、对比度、边缘密度和五色色板，色相定调，亮度定速度和音阶，对比度与边缘定强度，再编排和弦、旋律、贝斯和鼓并合成音频。本 skill 的信号层指标选择与它接近，区别是产出提示词规格和 MIDI，而不是直接合成波形。参考 https://pypi.org/project/image2sound-newrealm/0.5.0/
- python-musical-midi 的图像示例把图片切成行列网格，每行一条 MIDI 轨，每列是半拍步进，亮度阈值决定是否发音。本 skill 的网格扫描和休止判定借鉴了这个朴素做法。参考 https://codeberg.org/yonder/python-musical-midi
- Andreas Siess 的 Image to Music 用显著点检测和螺旋扫描把图像转成 MIDI。显著点坐标定音符，螺旋扫描模仿唱片拾音。本 skill 把这两种列为可选扫描方式。参考 https://andi-siess.de/image-to-music/
- BinarySymphony 把任意文件的字节值映射成音符并导出音频和 MIDI。它提醒我们纯数据映射容易失去音乐性，所以本 skill 坚持量化到调式并做平滑。参考 https://github.heygears.com/hexria/BinarySymphony

## 文本生音乐提示词规范

- Suno 和 Udio 的提示词都遵循曲风优先。主曲风放最前面，其次子曲风或年代，再写两到四件具体乐器、情绪、速度和制作质感，人声要求必须写清。参考 https://promtable.com/use-cases/suno-udio-music-prompts
- 结构化简报的五根支柱是曲风与参考框架、能量与速度、编排与结构、人声方向、声音细节与制作。先定目标和约束，再写风格，最后写排除项。参考 https://barichord.com/how-to-write-a-better-suno-or-udio-prompt-a-structured-creative-brief/
- 通用公式是用途加曲风加情绪加速度加乐器加人声加结构加混音加排除项。速度可以给 BPM 数值，模型能响应。参考 https://androidexperto.com/best-ai-music-prompt-formulas-for-suno-and-udio-in-2026/

## 本 skill 与既有方案的区别

- 既有工具大多直接合成声音或 MIDI。本 skill 的主产出是给文本生音乐模型的提示词，MIDI 只是精确控制的附带交付。
- 既有映射大多只有信号层。本 skill 增加语义层读画风、年代、文化和叙事，并明确两层的分工与冲突处理。
- 既有工具很少报告置信度。本 skill 对调性、拍号等弱推断明确标注不确定性。
- 输出同时覆盖 Suno 风格版、描述式版、中文版和 JSON 规格，方便跨模型对比，这与用户做模型偏好测试的习惯一致。
