# image-to-music-prompt

An Agent Skill that derives a text-to-music prompt from an image.

It combines two layers. A semantic layer reads subject, art style, era,
culture and mood to decide genre. A signal layer measures colour,
grayscale, entropy, edges and horizontal or vertical scan profiles to
decide tempo, key, mode, melody contour, rhythm, harmony and structure.
Output covers Suno style prompts, descriptive prompts for Udio or Stable
Audio, a Chinese version, a JSON specification and an optional MIDI file
of the scanned melody.

## Layout

```text
image-to-music-prompt/
├── SKILL.md                  # skill instructions and metadata
├── scripts/
│   └── analyze_image.py      # signal analysis, prompt drafting, MIDI export
├── references/
│   ├── mapping.md            # deterministic mapping rules and thresholds
│   ├── manual-estimation.md  # rubric for agents without code execution
│   └── existing_projects.md  # prior art and references
├── assets/examples/          # worked example with report and JSON
├── requirements.txt
└── README.md
```

## Install

From GitHub with the skills CLI:

```bash
npx skills add akgv0000/image-to-music-prompt
```

Or copy the whole `image-to-music-prompt` folder into your agent's skills
directory. The folder name must stay `image-to-music-prompt` because it
has to match the `name` field in `SKILL.md`.

| Agent | Personal skills | Project skills |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` or `~/.agents/skills/` | `.cursor/skills/` or `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.opencode/skills/` |

OpenCode, Cursor and Gemini CLI also read the shared `~/.agents/skills/`
folder, so one copy there covers several agents at once. Claude Code is
the main exception and wants `~/.claude/skills/`.

For agents without a skills system, such as a plain web chat, paste the
contents of `SKILL.md` into the conversation or into a custom instruction
or project knowledge file, then attach an image. Without code execution
the skill falls back to manual estimation, so results are coarser but the
workflow still holds.

## Dependencies

The analysis script needs Python 3.9 or later with Pillow and numpy.

```bash
python3 -m pip install -r requirements.txt
```

## Use

Ask the agent with an image attached, for example:

- "Use the image-to-music-prompt skill on this picture and give me a Suno
  prompt."
- "根据这张图生成音乐提示词，横向扫描，导出 MIDI。"

Or run the script directly:

```bash
python3 scripts/analyze_image.py path/to/image.jpg \
  --out report.md --json spec.json --midi melody.mid
python3 scripts/analyze_image.py path/to/image.jpg --scan vertical
```

## How it works

- Dominant hue maps to a tonic through the circle of fifths. Brightness,
  saturation, warmth and arousal choose the mode.
- Arousal from edge density, contrast, entropy and saturation converts to
  BPM. The semantic layer may correct tempo when static detail inflates
  the signal.
- Horizontal scanning treats left to right as time and visual-weight
  height as pitch. The contour is smoothed and quantized to the mode.
  Edge peaks become rhythm accents. Local hue per scan quarter becomes
  the chord progression.
- Every mapping is deterministic and documented in
  `references/mapping.md`, including known limitations. The same image
  gives the same specification on every run, which makes cross-model
  prompt comparison meaningful.

## Limitations

- Text-to-music models rarely reproduce an exact note sequence from text.
  Treat notes as contour guidance, or use the MIDI export for exact
  control.
- Key and meter inference can be weak for near-monochrome or very smooth
  images. The report states confidence instead of hiding it.
- Mappings are aesthetic conventions, not physical laws. Their value is
  reproducibility and comparability across images and models.

## License

MIT. See [LICENSE](LICENSE).
