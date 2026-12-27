# Quality gates

Measure these on the exported file. Any failure means re-render, not deliver.

| Gate | Check | Target |
| --- | --- | --- |
| G1 Motion | Near-still frame intervals | ≤ 15% |
| G2 Anti-slideshow | Same framing repeated / beats without state change | None |
| G3 Composition | Hero artwork height in hook and peak; empty void | ≥ 90% height; void ≤ 10% |
| G4 Depth | Depth planes and adjacent speed ratio; visible seams | ≥ 3 planes; ≥ 2× ratio; no seams |
| G5 Typography | Caption size, sync, duplication of baked-in text | ≥ 64px on 1080 wide; word-synced; no duplication |
| G6 Transitions | Duration, motion blur, sound ending on cut | Sound ends on cut ±1 frame |
| G7 Pacing | Beat length, shot length, peak position, close hold | Beats 0.8–1.5s; shots ≤ 6s; peak 65–80%; close ≥ 2s |
| G8 Audio | SFX sheet complete, silent pops, loudness | No silent pops; ≈ −14 LUFS, true peak ≤ −1 dB |
| G9 Review | Muted phone-size watch + SFX-only listen | Story reads muted; rhythm survives without music |
| G10 Rubric | Self-score hook/motion/composition/type/transitions/audio/pacing/close | Mean ≥ 6/10 or re-render |

## How to measure

- Probe the export with `ffprobe` for resolution, frame rate, duration, streams.
- Extract a contact sheet with `ffmpeg` and inspect text clipping and framing.
- Measure loudness with the `ffmpeg loudnorm` analysis pass, then re-check.
- Estimate near-still intervals from mean absolute frame differences.
- For G4, use the [depth-plane diagrams and measurement example](depth-planes.md)
  to check adjacent motion speeds and visible seams.
