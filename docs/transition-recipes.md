# Transition recipes

Use these starting points when mapping a beat to a specific transition.
Each recipe is written for a 1080 × 1920, 30 fps timeline, but the
geometry uses the actual output width and height. Keep the motion
direction consistent with the adjacent shots. Do not use an effect
merely to fill time.

## Frame and easing conventions

- `W` and `H` are the output width and height in pixels.
- `f` is the local frame index, beginning at 0.
- `N` is the duration in frames. At frame 0 the outgoing shot is intact;
  at frame `N` the incoming shot is fully revealed and settled.
  Duration is `N / fps` seconds. Frame `N` is the next shot's first
  fully settled frame, not a second copy of the last transition frame.
- For an element starting at frame `s` and taking `d` frames,
  set `u = clamp((f - s) / d, 0, 1)`. Time everything from these
  absolute frame boundaries rather than accumulating rounded durations.
- At another frame rate, convert each frame boundary from its 30 fps
  time using `round(f * fps / 30)`; ensure each active move still has
  at least one frame. Snap the sound endpoint to the resulting cut frame.
- `lerp(a, b, t) = a + (b - a) * t`. Easing changes `t`, not the
  start or end coordinates.

The curves below are exact normalized formulas, independent of the
animation library or editor. Clamp the input to the range 0–1.

| Curve | Formula |
| --- | --- |
| easeOutQuint | `1 - (1 - u)^5` |
| easeOutCubic | `1 - (1 - u)^3` |
| easeInCubic | `u^3` |
| easeInOutCubic | `4*u^3` for `u < 0.5`; otherwise `1 - (-2*u + 2)^3 / 2` |
| smootherstep | `6*u^5 - 15*u^4 + 10*u^3` |

In expressions, `^` means exponentiation, not bitwise XOR.
Blur angles denote the fraction of one frame sampled (`angle / 360`).
For editors without motion-blur controls, use the indicated sample count
over that interval, or leave blur off for mask-only moves. These are
starting settings rather than quality-gate thresholds.

| Recipe | Frames | Duration | Main easing | Cut cue |
| --- | ---: | ---: | --- | --- |
| Bar wipe | 24 | 0.80s | easeOutQuint | Last bar tick |
| Halftone wipe | 27 | 0.90s | smootherstep | Soft whoosh |
| Smoke wipe | 30 | 1.00s | easeInOutCubic | Soft texture swell |
| Whip pan | 12 | 0.40s | easeInCubic / easeOutCubic | Short whip; seam at f6 |
| Mask slash | 30 | 1.00s | easeOutCubic | Final panel tick |

## Bar wipe

**Use for:** a precise graphic reveal into a hero detail.

- Divide the frame into six vertical bars. For bar `i = 0…5`, use
  horizontal boundaries `floor(i*W/6)` and `floor((i+1)*W/6)`.
  This also covers widths not divisible by six without gaps.
- Start each bar at `s = 2*i`, duration `d = 14` frames.
  Reveal height `H * easeOutQuint(u)`. Even bars reveal from the top,
  odd bars from the bottom. Use the incoming shot as the image under
  each growing mask, leaving the outgoing shot visible elsewhere.
- Start frames: 0, 2, 4, 6, 8, 10. Finish frames: 14, 16, 18, 20,
  22, 24. All bars are fully open at f24.
- Keep image and mask edges sharp (0° blur). If using a narrow moving
  edge accent, limit its blur to 90° / 4 samples; remove the accent
  completely at f24.

**SFX:** short, varied ticks ending at each bar's finish frame. The
final tick must end at f24; avoid six overlapping long tails.

**Review:** frame 0 is entirely outgoing, f10 has staggered columns,
and f24 is entirely incoming. Check for thin seams at bar boundaries.

## Halftone wipe

**Use for:** a graphic or printed-texture reveal without covering the
artwork with an extra texture after the transition.

- Tile the frame with square cells of pitch `p = max(1, round(0.045*W))`
  (49 px at 1080 wide), including partial edge cells. Place a circular
  reveal mask at each cell centre.
- Stagger cell columns by `s = round(6*i/(columns-1))`, with `s = 0`
  if there is only one column. Duration `d = 21` frames per cell.
- Radius is `(p/sqrt(2)) * smootherstep(u)`. The end radius reaches
  every corner of a square cell. Clip circles to their own cells;
  union the masks and clip to the frame. At f0 use an empty mask;
  at f27 use the full incoming frame.
- Mask-only blur: 0°. Use a 1 px antialiased edge at output scale,
  with no residual dots once the incoming frame is fully revealed.

**SFX:** a soft whoosh or filtered swish beginning at f0 and ending
at f27. No repeated tick for every dot.

**Review:** check a partial edge cell and sample the centre and corners
at f27; no outgoing pixels or dotted overlay should remain.

## Smoke wipe

**Use for:** a quiet mood change when the reference calls for a soft
organic edge. This is a moving transparency mask, not a fire, ember,
or opaque fog overlay.

- Use horizontal position `x` and row `y` in output pixels.
  Set feather half-width `b = 0.08*W` and edge wobble
  `w = 0.04*W*sin(2*pi*y/H)`.
- Over all 30 frames, move a reveal front from `-0.15*W` to
  `1.15*W` using `easeInOutCubic(u)`, where `s = 0`, `d = 30`.
  Incoming opacity is
  `smootherstep(clamp((front - x + w + b)/(2*b), 0, 1))`.
  Composite the incoming shot over the outgoing shot with this mask.
- The travel margin exceeds the feather and wobble combined, so the
  mask is completely empty at f0 and completely full at f30.
- No added motion blur (0°); the feather already supplies a soft edge.
  Keep typography above the mask or introduce it after f30.
  No residual smoke, particles or glow at the end.

**SFX:** a low, soft texture swell across frames 0–30, ending on the
first fully revealed frame. Avoid a booming impact if the beat is quiet.

**Review:** inspect the top, centre and bottom at the endpoints; check
a midpoint for a single continuous soft edge rather than an opaque cloud.

## Whip pan

**Use for:** an energetic, matched-direction cut where the outgoing
and incoming framing can tolerate a short crop.

- Use a leftward screen-space pan. Over frames 0–6, move the outgoing
  shot from `0` to `-0.12*W` using easeInCubic. Over frames 6–12,
  move the incoming shot from `+0.12*W` to `0` using easeOutCubic.
  Swap the source at f6 (the incoming shot is displayed from f6).
- Preserve the negative motion direction on both sides of the seam.
  Reverse both offsets together for a rightward whip.
- Set scale to `1.06 + 0.26*q`, where
  `q = abs(horizontal_offset)/(0.12*W)`. The crop begins and ends
  at 106%; it reaches 132% near the seam to avoid exposing an edge.
- Outgoing and incoming blur ramp with `q`: shutter angle
  `180*q` degrees, eight samples, with any sample offset capped
  at ±`0.03*W` relative to the frame's centre position.
  Sample each source separately; do not blend the two shots across the
  edit seam. Fade blur to zero at f0 and f12.

**SFX:** one short whip or swish ending at the actual source cut, f6,
not the end of the settling move at f12. If a different beat lands
at f12, give that action its own short cue instead of extending the whip.

**Review:** step through f5, f6 and f7 to verify the source swap and
matched motion. Check f0–f12 for exposed background; the crop must
cover the largest translation plus the blur margin. If the source
cannot be cropped safely, use a different transition.

## Mask slash

**Use for:** a panel-based diagonal reveal that builds into a framed
hero without a flashy overlay.

- Divide the frame into four horizontal panels using
  `floor(j*H/4)` to `floor((j+1)*H/4)`, for `j = 0…3`.
  Within the full frame define diagonal coordinate
  `z = x/W + 0.35*y/H` (range 0–1.35).
- For each panel, start at `s = 3*j`, duration `d = 21` frames.
  Move the diagonal front from -0.02 to 1.37 using easeOutCubic.
  Reveal the incoming shot where `z <= front`; for a soft seam
  instead use `smootherstep(clamp((front-z+0.01)/0.02, 0, 1))`.
  Clip each mask to its panel. Keep all slashes moving right.
- Start frames: 0, 3, 6, 9. Finish frames: 21, 24, 27, 30.
  With the feather, the front still covers the entire panel at its
  finish. Use either a crisp mask (0°) or the soft edge, not heavy blur.
  Any separate moving accent may use 90° / 4 samples but must vanish
  at its panel's finish.

**SFX:** one small glass-like tick for each panel finish. The last one
ends on f30, not after the full hero reveal.

**Review:** inspect all panel boundaries at f30 and verify no empty
strip, leftover highlight or outgoing source remains.

## Check before delivery

1. Place the chosen recipe in the [beat map](beat-map-template.md)
   with its start, cut and settled frame. Recalculate boundaries for
   the actual timeline fps.
2. Use two distinct solid-colour placeholder shots to inspect the
   masks and crop before adding real artwork. Step through start,
   midpoint and finish, including partial edge cells or panels.
3. Add the cues to an [SFX event sheet](sfx-event-sheet.md). Trim
   the transition cue to the actual cut boundary; verify it is within
   one output frame. Use only original or properly licensed sounds.
4. Check the finished transition against [G6](quality-gates.md).
   Watch muted for visual clarity, then listen to SFX with the music
   muted. A transition that hides text, leaks a frame edge or sounds
   late needs another pass.
