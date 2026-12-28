# Getting Started

Five minutes from clone to your first checked poster edit.

## 1. Install the checker

```bash
git clone https://github.com/Akhilappu1527/cinematic-poster-video-editing.git
cd cinematic-poster-video-editing
pip install -e .
```

You also need `ffmpeg` and `ffprobe` on your PATH.

## 2. Check an export

```bash
poster-check my-edit.mp4
poster-check my-edit.mp4 --loudness --motion
```

The checker reports resolution, frame rate, duration and audio stream, and
with the flags above also loudness (gate G8, about -14 LUFS) and near-still
ratio (gate G1, at most 15 percent).

## 3. Plan the edit before rendering

- Copy the [beat-map template](beat-map-template.md) and write one claim line
  per beat. If a line has no visual state change, rewrite it.
- Set up [depth planes](depth-planes.md) with different movement speeds
  before animating the scene.
- Copy the [SFX event sheet](sfx-event-sheet.md) and give every visual action
  a sound before you open your editor.
- Run the [quality gates](quality-gates.md) G1-G10 on the export. Any gate
  failing means re-render, not ship.

## 4. Study a worked example

The [examples](../examples/) folder has filled beat maps for a poster film, a
launch film and a comic-panel edit. For checking a landscape delivery, see the
[16:9 YouTube trailer export check](../examples/youtube-trailer-export-check.md).

## Companion projects

Poster layouts, sound sheets and colour palettes live in companion template
repositories by the same author: poster-design-templates,
sfx-event-sheet-templates and cinematic-color-palettes.
