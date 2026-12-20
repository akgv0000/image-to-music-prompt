# Manual estimation rubric

Use this when the agent can see the image but cannot run code, for example
in a web chat. Estimate each metric on a 0 to 1 scale, mark every number
as an estimate, then apply the mapping rules in `mapping.md` unchanged.

## Metric anchors

| Metric | 0.2 looks like | 0.5 looks like | 0.8 looks like |
|---|---|---|---|
| Brightness | night scene, mostly dark | balanced daylight | snow, beach noon, mostly white |
| Contrast | fog, flat pastel | normal photo | hard sun and deep shadow, poster |
| Saturation | near monochrome | natural colour photo | neon, saturated anime key visual |
| Warmth | blue and teal dominate | mixed warm and cool | red, orange and gold dominate |
| Edge density | smooth sky, minimal shapes | portrait with clear forms | foliage, lace, crowd, city detail |
| Information entropy | few flat tones | varied but readable | dense texture everywhere |
| Negative space | frame filled edge to edge | subject with breathing room | tiny subject in vast space |
| Sharpness | soft focus, watercolour bleed | normal rendering | crisp line art, hard speculars |
| Symmetry | strongly off-centre, diagonal | roughly balanced | frontal, mirrored, architectural |

## Estimating the scan without code

1. Divide the image mentally into a 4 by 4 grid. Rate each cell's visual
   weight from 0 to 3 by detail, contrast against neighbours and subject
   importance.
2. For a horizontal scan, each column of four cells is one time segment.
   The pitch height is the weight-averaged row, with the top row highest.
   Read the four segment heights as a coarse melody contour, then refine
   to eight steps by splitting each column in half.
3. Rhythm accents sit in columns with the most edge detail. Columns that
   are mostly empty become rests.
4. Harmony follows the dominant hue of each quarter. Convert hue to a
   tonic with the circle-of-fifths table in `mapping.md`, and pick chord
   quality from that quarter's brightness.
5. Section energy is the total weight per column quarter. The heaviest
   quarter is the peak.
6. For a vertical scan, swap rows and columns and repeat.

## Worked micro-example

A portrait with a bright sky on the left, a detailed figure in the centre
and a dark column on the right gives column weights roughly low, high,
high, medium. Pitch starts mid, rises over the figure, then settles.
Rhythm accents cluster in the centre columns. Energy peaks in the second
or third quarter, so the arrangement builds early and releases into the
dark right side with lower register and sparser texture.

## Honesty rules

- Say the run was Tier B and the numbers are estimates.
- Do not report more than one decimal place. False precision misleads.
- When two adjacent anchor descriptions both fit, take the midpoint and
  note the ambiguity where it changes tempo or mode.
