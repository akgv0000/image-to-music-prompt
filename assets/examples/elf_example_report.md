# Image to music analysis: 1797524349341_0_0mzw.jpg

Signal layer only. Add the semantic reading (subject, era, culture,
medium, story) before finalizing genre and instrumentation.

## Measured image metrics

- Size 756x1344, portrait, aspect 0.562
- Brightness 0.621, contrast 0.73, dynamic range 0.841, dark 0.173, light 0.45
- Saturation 0.168, dominant hue red 9.4 deg, hue concentration 0.541, warmth 0.532
- Edge density 0.417, sharpness 0.714, diagonal share 0.143
- Information entropy 0.924, color entropy 0.778, negative space 0.579
- Symmetry left-right 0.21, top-bottom 0.0, saliency centroid [0.486, 0.503], horizon y 0.558
- Palette: #F1F2F3 neutral 32%, #82726C neutral 17%, #2C252D neutral 16%, #E1CFBD neutral 13%, #574A4F neutral 10%, #A79DA2 neutral 8%
- Saturated accent hues: [{'hue': 'red', 'share_of_saturated': 0.439}, {'hue': 'blue', 'share_of_saturated': 0.238}, {'hue': 'azure', 'share_of_saturated': 0.212}]
- Scan mode horizontal, energy period 16.0 steps, motif repeat lag 8 steps (similarity 0.865)

## Derived musical specification

- Valence 0.534, arousal 0.528, tension 0.595
- Key C dorian (confidence: medium (several hue families compete))
- Tempo 100 BPM, meter 4/4, groove syncopated
- Mood: bittersweet, flowing
- Genre hint from signal only: cinematic instrumental pop
- Instruments: high strings or bells, bright piano, warm acoustic bass, airy synth pads
- Melody contour: wave-like, undulating
- Melody 16 steps: F5 F5 D#5 D5 C5 A#4 F4 F4 F4 D#5 D#5 A4 A4 C5 D#5 F5
- Rhythm pattern 32 steps: ....x.x.xxxx.xXxxxXxXxXxxxx..xX. (density 0.688)
- Chords by scan quarter: Gmaj7 - D#sus4 - Fsus4 - Gmaj7
- Structure: energy by quarter [0.731, 0.981, 0.835, 0.682], peak in quarter 2, map to intro, build, peak and release accordingly
- Arrangement: dense layered arrangement, medium plate reverb, dry and close production

## Draft prompts

Suno style:

```text
cinematic instrumental pop, instrumental, bittersweet, flowing, 100 BPM, 4/4, C dorian, high strings or bells, bright piano, warm acoustic bass, airy synth pads, wave-like, undulating melody, dense layered arrangement, medium plate reverb, dry and close production, no vocals, no lyrics
```

Descriptive (Udio / Stable Audio / generic):

```text
An instrumental cinematic instrumental pop piece at 100 BPM in 4/4, key of C dorian, bittersweet, flowing. Lead melody follows a wave-like, undulating contour over the progression Gmaj7 - D#sus4 - Fsus4 - Gmaj7. Instrumentation: high strings or bells, bright piano, warm acoustic bass, airy synth pads. Dense layered arrangement with medium plate reverb and a dry and close mix. Structure follows the image energy curve: energy by quarter [0.731, 0.981, 0.835, 0.682], peak in quarter 2, map to intro, build, peak and release accordingly.
```

Chinese:

```text
电影感器乐流行风格纯音乐，苦甜交织, 流动，100 BPM，4/4拍，C dorian调式，乐器以高音弦乐与铃声, 明亮钢琴, 温暖原声贝斯, 空灵合成器铺底为主，旋律呈波浪起伏走向，密集分层编曲，中等板式混响，干声贴近的混音质感，无人声无歌词
```

Negative: no vocals, no lyrics, no artist imitation, avoid sudden genre changes

Text-to-music models rarely reproduce an exact note sequence from text. Treat the notes as a contour reference, or export the MIDI for exact control.
