---
name: image-to-music-prompt
description: Derive a text-to-music prompt from an image by combining a semantic reading of subject, style, era and mood with measured colour, grayscale, entropy and horizontal or vertical scan profiles that map to genre, tempo, key, mode, melody contour, rhythm, harmony and structure. Use when the user provides an image and asks for a Suno, Udio or Stable Audio prompt, image sonification, music that matches a picture, or a melody and rhythm read from an image. 根据图片生成音乐提示词、图片转音乐、看图作曲时使用。
license: MIT
compatibility: Requires Python 3.9 or later with Pillow and numpy for the bundled signal-analysis script. Works without code execution in a reduced manual-estimation mode. Best with a vision-capable agent.
metadata:
  version: "1.0.0"
  author: "zess"
---

# Image to Music Prompt

Turn an image into a text-to-music prompt through two layers that stay
separate until the final merge.

- The semantic layer reads subject, medium, style, era, culture, narrative
  moment and mood. It decides the genre family and cultural context.
- The signal layer measures pixels: colour, grayscale, entropy, edges,
  composition and scan profiles. It decides tempo, key, mode, melody
  contour, rhythm density, dynamics and arrangement density.
- Label every conclusion with its source and confidence. Measured numbers
  are measurements. Style judgements are inferences. Never dress an
  inference up as a measurement.
- Default to instrumental music. People in the image do not imply vocals.
  Add vocals only when the user asks or the scene is a performance.
- Never name living artists or bands in the prompt. Describe the sound with
  genre, era, instruments and production texture instead.
- Text-to-music models rarely reproduce an exact note sequence. Deliver the
  melody as contour language, and export MIDI when exact control matters.

## Capability tiers

Use the highest tier the current agent supports, and state which tier ran.

- Tier A, vision plus code execution: run the full workflow below.
- Tier B, vision without code execution: estimate the signal metrics with
  the rubric in [manual estimation](references/manual-estimation.md), then
  apply the same mapping rules. Mark all numbers as estimates.
- Tier C, code execution without vision: run the script, present the
  signal-derived specification as provisional, and ask the user for the
  subject, style and mood before finalizing genre and instrumentation.
- Tier D, neither: ask the user to describe the image, then work from the
  description with Tier B estimation.

## Workflow

1. Read the image semantically. Record subject, scene, medium, art style,
   era cues, cultural elements, narrative moment and mood. Note implied
   sounds such as rain, waves, streets, machines or crowds.
2. Judge motion. A frozen instant, an action in progress and strong
   directional movement imply very different tempo and groove.
3. Run the signal analysis from this skill folder:

   ```bash
   python3 scripts/analyze_image.py <image> \
     --out report.md --json spec.json --midi melody.mid
   ```

   Add `--scan vertical` for a vertical scan, and `--steps` to change scan
   resolution. Install dependencies with
   `python3 -m pip install -r requirements.txt` if Pillow or numpy is
   missing.
4. Compare the script report with the semantic reading. When they conflict,
   decide whether image content is misleading the pixel metrics or a style
   prior is suppressing real visual energy, then state who yields and why.
5. Merge into one music specification: genre, mood, tempo, meter, key and
   mode, lead instruments, melody contour, rhythm pattern, chord
   progression, section structure, arrangement density, reverb and
   production texture.
6. Rewrite for the target platform. When the user names no platform,
   deliver a Suno style version, a descriptive version and a Chinese
   version.
7. Offer three variants. A faithful variant follows the scan data closely.
   A musicalized variant makes listening-first trade-offs and is the
   recommendation. A genre-remix variant keeps the melody contour and
   changes the genre family.
8. Include a negative prompt. Exclusions matter as much as positive
   description.

## Semantic reading checklist

- Subject and relationships. People, animals, architecture, landscape,
  still life and abstract pattern imply different instrumentation and
  narrative distance.
- Medium and art style. Photography, oil painting, watercolour, anime,
  pixel art, printmaking and 3D rendering suggest recorded realism,
  classical arrangement, light chamber music, pop melody, chiptune,
  minimalism and electronic synthesis respectively.
- Era and culture cues. Clothing, buildings, typography, objects and
  terrain locate time and place. Use only cues that hold up musically, and
  avoid stacking cultural symbols into stereotypes.
- Time of day in the light. Dawn, noon, dusk and night map to different
  register, tempo and reverb space.
- Narrative position. Decide whether the image is an opening, a
  development, a climax or an aftermath. It decides whether the music
  introduces, pushes, erupts or resolves.
- Text and logos. Words in the image may inspire a lyric theme or title.
  Never copy trademarks or slogans into lyrics.
- Negative space and breathing room. The smaller the subject share, the
  sparser the arrangement and the longer the silences between phrases.

## Signal layer and scanning

- Horizontal scan: left to right is time. Each column's visual-weight
  height is pitch, edge peaks are rhythm accents, and the energy curve is
  dynamics and section shape.
- Vertical scan: top to bottom is time, and the three horizontal bands
  read as layers. The top band suggests high instruments, the middle band
  harmony, the bottom band bass and rhythmic foundation. Dark bands get
  lower register.
- Strong diagonal or spiral composition invites diagonal or spiral
  scanning. Diagonals suggest syncopation and swing. Spirals suggest
  loops and gradual unfolding.
- Read colour in two parts. The coverage palette sets the overall tone.
  Small saturated accents often carry the emotion and timbre decision.
- Read grayscale for brightness, contrast, dynamic range and dark ratio.
  They drive valence, dynamic contrast, dynamic span and bass weight.
- Read information content through grayscale entropy, edge density and
  negative space. High information means more arrangement layers. Large
  negative space means sparse arrangement and long reverb.
- Read composition through symmetry, saliency centroid, horizon height
  and rule-of-thirds energy. Symmetry suggests regular meter and phrase
  repetition. An offset centroid suggests syncopation and asymmetric
  phrases.
- Read periodicity through the scan energy spectrum and self-similarity
  at musical lags. They hint at meter, loop length and motif repetition.
- Full mapping rules and thresholds live in
  [mapping reference](references/mapping.md). Read it before changing any
  mapping. Do not invent correspondences on the fly.

## Mapping and conflict handling

- Map dominant hue to a tonic through the circle of fifths. Choose mode
  from brightness, saturation, warmth and arousal. Declare low key
  confidence for near-monochrome images, where the tonic is a convention
  rather than a measurement.
- Convert arousal from edge density, contrast, entropy and saturation
  into tempo. Fine static detail such as lace or foliage inflates edge
  density without implying speed, so the semantic layer may lower tempo
  with a stated reason.
- Quantize the scanned pitch sequence to the chosen mode and smooth it
  with a median filter. Raw pixel contours jump too much to sing.
- Let harmony follow local hue across scan segments. Large hue movement
  travels far harmonically. Stable hue stays near the tonic.
- Keep conflicts visible. When an elegant still image has high edge
  density, write down why tempo was lowered instead of hiding the edit.
- Keep mappings deterministic. The same image should give the same result
  on every run. Reserve randomness for variants the user asks to explore.

## Output formats

- Suno style: genre first, then subgenre or era, mood, tempo, meter and
  key, then two to four specific instruments, then vocal requirement and
  production texture. Keep it to one line.
- Descriptive version for Udio, Stable Audio and similar models: full
  sentences covering genre, mood, instruments, melody direction, harmony
  and section energy.
- Chinese version: the same specification in natural Chinese, keeping BPM,
  meter and key names as standard notation.
- JSON specification: measured metrics, music parameters, melody notes
  and draft prompts. Prefer JSON for batch comparison or further
  development.
- MIDI file when exact melody matters, with a note that it is the
  quantized scan contour and can be re-voiced in any DAW.
- Section structure with bracket tags such as [Intro], [Build], [Peak]
  and [Release] for instrumental work, or [Verse] and [Chorus] when
  vocals are requested.
- Change one dimension per variant. Faithful versus musicalized changes
  trade-off degree. The remix changes only genre family. This lets the
  user attribute differences correctly.

## Validation and iteration

- Self-check before delivering: genre first, two to four concrete
  instruments, explicit tempo and mode, explicit vocal requirement,
  complete exclusions.
- When the user reports a generated result, locate the deviation by
  layer. Wrong genre means fix the semantic layer. Wrong tempo or density
  means fix signal mapping. Wrong melody means change scan direction or
  smoothing.
- Change one variable per iteration and record the change. In batch
  tests, fix the prompt and vary the model, or fix the model and vary one
  gradient. Never move both at once.
- For loopable music, check whether scan energy matches at head and tail.
  A large gap calls for fades or a spiral-scan loop structure.
- For video scoring, ask duration and edit points first. Align scan
  energy peaks to cuts and derive bar count from duration.
- Background and prior art live in
  [existing projects](references/existing_projects.md). Credit mapping
  ideas borrowed from them and never copy prompt templates wholesale.

## Alternatives for better results

- Run both horizontal and vertical scans and compare which melody contour
  sings better. Portrait subjects often follow the vertical scan.
- Convert the image to high-contrast grayscale before scanning for a
  cleaner rhythm pattern, and keep colour for key and timbre decisions.
- Crop to the subject region before analysis so large sky or background
  areas stop diluting the energy curve.
- Generate all three variants, let the user rank them blind, then save the
  winning mapping parameters as a personal preference profile.
