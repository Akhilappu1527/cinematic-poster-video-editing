# Depth planes and parallax

Use three or more planes to make a single scene feel spatial. The
[depth quality gate](quality-gates.md) (G4) requires at least three planes,
a minimum 2× adjacent speed ratio, and no visible seams.

## 1. Separate the artwork

![Three isolated depth planes combine into one scene: distant hills, a subject, and nearer framing elements.](images/depth-plane-stack.svg)

- **Background:** keep distant shapes on a continuous plate; extend or fill
  areas hidden by the other layers so movement cannot uncover a hole.
- **Midground:** isolate the hero subject with a clean alpha mask. Preserve
  its original pixels and fill behind it on the background plate.
- **Foreground:** isolate near objects or edges on a separate alpha layer.
  They should occlude the subject naturally, not act as decorative overlays.

Composite in that order, back to front. If only a flat poster is available,
request layered artwork for true depth; describe parallax crops as simulated
depth rather than claiming they are true extracted planes.

## 2. Set one camera move

For a simple lateral drift, animate each plane in the same screen-space
direction, over the same duration, with the same easing curve.
Keep the background slowest and the foreground fastest. For example, in a
1.2-second shot, use these horizontal displacements:

| Plane | Displacement | Mean speed | Ratio to previous plane |
| --- | ---: | ---: | ---: |
| Background | 12 px | 10 px/s | — |
| Midground | 24 px | 20 px/s | 2× |
| Foreground | 48 px | 40 px/s | 2× |

![Movement chart with displacements of 12, 24, and 48 pixels; each adjacent plane doubles in speed.](images/depth-plane-motion.svg)

These are illustrative movement amounts, not required pixel values.
With equal durations, the displacement ratios equal the mean-speed ratios;
using the same easing also preserves the speed ratios while moving.
Choose the actual amounts to suit the composition and frame size.
Do not divide instantaneous speeds at stationary keyframes.

## 3. Check the composite before export

1. Scrub the shot, including its endpoints. Extend plates or adjust cropping
   so translations never reveal the canvas edge.
2. Inspect overlapping masks at the actual output size. Look for halos,
   visible cut-out edges, or holes exposed as the layers separate.
3. Measure the visible screen-space displacement of a fixed landmark
   on each plane from start to end. For this lateral example, divide each
   distance by the shot duration and compare each adjacent pair.
4. Re-check the final export against G4 and the other
   [quality gates](quality-gates.md). The diagrams show the setup, not proof
   that an export passes.

Both diagrams use original geometric artwork; no external imagery is needed.
