# Cinematic Poster Video Editing

[![CI](https://github.com/Akhilappu1527/cinematic-poster-video-editing/actions/workflows/ci.yml/badge.svg)](https://github.com/Akhilappu1527/cinematic-poster-video-editing/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/Akhilappu1527/cinematic-poster-video-editing/badge)](https://scorecard.dev/viewer/?uri=github.com/Akhilappu1527/cinematic-poster-video-editing)
[![PyPI](https://img.shields.io/pypi/v/cinematic-poster-checker.svg)](https://pypi.org/project/cinematic-poster-checker/)
[![PyPI downloads](https://img.shields.io/pypi/dm/cinematic-poster-checker.svg)](https://pypi.org/project/cinematic-poster-checker/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A practical, open-source playbook and agent skill for turning a still cinematic
poster into a professional short video — structure first, layered depth,
kinetic typography, designed sound, and measurable quality gates.

> A poster zoom with text slides is not an edit. This project documents how to
> make one persistent world move: state change every beat, sound on every
> action, and a premium signature close.

## What is inside

- [`skill/SKILL.md`](skill/SKILL.md) — the complete editing skill / playbook
- [`docs/quality-gates.md`](docs/quality-gates.md) — measurable pre-delivery gates
- [`docs/beat-map-template.md`](docs/beat-map-template.md) — plan before rendering
- [`docs/transition-recipes.md`](docs/transition-recipes.md) — frame-accurate transition recipes
- [`docs/sfx-event-sheet.md`](docs/sfx-event-sheet.md) — sound design worksheet
- [`examples/`](examples/) — worked beat maps (poster film, launch film, comic panels)
  and export checks for a [16:9 YouTube trailer](examples/youtube-trailer-export-check.md)
  and a [vertical 9:16 reel](examples/portrait-reel-export-check.md)
- [`ROADMAP.md`](ROADMAP.md) — honest growth roadmap

## Quick start

1. Write the structure first: 5–6 claim lines. If a line has no visual state
   change, rewrite it.
2. Fill in a [beat map](docs/beat-map-template.md): time, visual, text,
   transition, sound.
3. Build [depth planes](docs/depth-planes.md) (background / midground /
   foreground) and move the camera through one persistent world.
4. Design sound on an [SFX event sheet](docs/sfx-event-sheet.md); rotate the
   palette every edit.
5. Measure the export against the [quality gates](docs/quality-gates.md).
   If it fails, re-render — do not deliver.

## Core principles

- **Hook in 1–3 seconds.** Contrast, motion, a question, or a built word.
- **One idea per beat.** Beats of roughly 0.8–1.5 seconds.
- **Withhold the peak.** Land the full reveal on an impact after a silence dip.
- **Clean execution.** No unsuitable overlays; effects must serve the story.
- **Typography with hierarchy.** Display serif for story lines, tracked sans
  for labels, one accent colour for the keyword.
- **Sound is half the edit.** Every visual action gets a sound; whooshes end
  exactly on the cut; normalise near −14 LUFS.
- **Premium close.** Artwork, title, tagline, handle — held long enough to read.

## Quality-gate checker CLI

Install from [PyPI](https://pypi.org/project/cinematic-poster-checker/)
(requires `ffprobe` from ffmpeg on PATH):

```bash
pip install cinematic-poster-checker
poster-check your-export.mp4
poster-check your-export.mp4 --loudness --motion
poster-check your-export.mp4 --json --loudness --motion
```

It checks resolution, frame rate, duration and audio-stream presence
against the [quality gates](docs/quality-gates.md), exiting non-zero on
any failure. Run tests with `python -m unittest discover -s tests`
(with `PYTHONPATH=src`).

Use `--json` for scripts and CI: stdout is one JSON object containing
`resolution` (width and height in pixels), `fps`, `duration` (seconds),
`audio_present`, overall `ok`, and the individual `checks` (name, ok, detail).
`--loudness` adds `loudness_lufs` and `true_peak_db`; `--motion` adds
`near_still_ratio` (0 to 1). Optional metrics are omitted unless requested;
non-finite measurements and resolution/fps for a missing video stream are
`null`. Without `--json`, output is unchanged. Both modes exit 0 for a pass,
1 for a failed gate, and 2 on a probe/analysis error (reported on stderr).

For a 1080x1350 portrait deliverable, see the
[4:5 export check](examples/linkedin-portrait-export-check.md) for exact
dimensions or a ratio tolerance.

### JSON output in CI

Run the checker on a one-second silent test clip to see a failed audio gate.

```bash
ffmpeg -f lavfi -i 'color=c=black:s=1080x1920:r=30:d=1' -an -c:v libx264 -pix_fmt yuv420p sample.mp4
poster-check sample.mp4 --json
```

```json
{
  "resolution": {
    "width": 1080,
    "height": 1920
  },
  "fps": 30.0,
  "duration": 1.0,
  "audio_present": false,
  "ok": false,
  "checks": [
    {
      "name": "resolution",
      "ok": true,
      "detail": "1080x1920 (long edge >= 1080px)"
    },
    {
      "name": "frame rate",
      "ok": true,
      "detail": "30.00 fps (>= 24.0)"
    },
    {
      "name": "duration",
      "ok": true,
      "detail": "1.00s (0 < duration <= 60.0s)"
    },
    {
      "name": "audio stream",
      "ok": false,
      "detail": "missing - sound is half the edit (gate G8)"
    }
  ]
}
```

After installing `poster-check` and `ffprobe` and producing `your-export.mp4`,
add this step to your GitHub Actions job. The JSON appears in the step log,
and the checker's nonzero exit code fails the job on a failed gate or probe error.

```yaml
- name: Check the poster video export
  run: poster-check your-export.mp4 --json
```

## Using it as an agent skill

Copy `skill/SKILL.md` into your agent's skills directory, or point your agent
at this repository and ask it to follow the playbook and quality gates.

## Contributing

Contributors are very welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and the
`good first issue` / `help wanted` labels. Please follow the
[Code of Conduct](CODE_OF_CONDUCT.md).

## Security

See [SECURITY.md](SECURITY.md) for how to report vulnerabilities.

## Licence

MIT — see [LICENSE](LICENSE).

## Companion projects

- [poster-design-templates](https://github.com/Akhilappu1527/poster-design-templates) — cinematic poster layout templates
- [sfx-event-sheet-templates](https://github.com/Akhilappu1527/sfx-event-sheet-templates) — sound-design worksheets
- [cinematic-color-palettes](https://github.com/Akhilappu1527/cinematic-color-palettes) — dark-fantasy palettes with hex codes

## Keywords

Cinematic poster design, Photoshop poster manipulation, dark fantasy
poster, poster video editing, kinetic typography, motion graphics,
sound design, SFX event sheet, beat map, quality gates, ffprobe,
ffmpeg loudness check, agent skill.
