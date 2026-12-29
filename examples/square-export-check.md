# Example: checking a square 1080x1080 export

This example uses a 12-second square post at 30 fps with an audio stream.
Run the default quality gates with the minimum long edge set explicitly.

```bash
poster-check square.mp4 --min-width 1080
```

## Expected output

```text
PASS  resolution: 1080x1080 (long edge >= 1080px)
PASS  frame rate: 30.00 fps (>= 24.0)
PASS  duration: 12.00s (0 < duration <= 60.0s)
PASS  audio stream: present
```

A 720x720 copy fails the resolution gate. A silent copy fails the audio
gate. Either failure returns exit code 1.

## Confirm the square dimensions

The long edge alone cannot distinguish a square from a portrait export.
Read the dimensions directly and expect `1080,1080`.

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 square.mp4
```

## In CI

Use JSON to retain the measurements and individual gate results.

```bash
poster-check square.mp4 --min-width 1080 --json
```

Check that `resolution.width` and `resolution.height` are both 1080 and
that `ok` is true. For an exit-code-only check, use quiet mode.

```bash
poster-check square.mp4 --min-width 1080 --quiet
```

Both modes return 0 on success, 1 for a failed gate and 2 for a probe error.
Quiet mode still reports probe errors on stderr.
