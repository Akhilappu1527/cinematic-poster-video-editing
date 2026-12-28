# Example: checking a 16:9 YouTube trailer export (1920x1080)

A trailer for YouTube is usually a landscape 1920x1080 export that runs longer
than the 60 seconds the checker allows by default. This example shows the
flags that fit that delivery, what the output looks like, and how to use it in
CI.

## The command

```bash
poster-check trailer-16x9.mp4 --min-width 1920 --max-duration 150
```

- `--min-width 1920` asks for a full-HD long edge. The default (1080) would
  also pass a 1280x720 render.
- `--max-duration 150` allows a trailer of up to 2 minutes 30 seconds. Set it
  to the longest cut you would accept.
- The frame-rate gate stays at its default of 24 fps.

## Expected output

For a 90-second 1920x1080, 24 fps export with an audio track:

```text
PASS  resolution: 1920x1080 (long edge >= 1920px)
PASS  frame rate: 24.00 fps (>= 24.0)
PASS  duration: 90.00s (0 < duration <= 150.0s)
PASS  audio stream: present
```

The exit code is `0`.

Without `--max-duration`, the same file fails the duration gate and the
exit code is `1`:

```text
FAIL  duration: 90.00s (0 < duration <= 60.0s)
```

A 1280x720 export with no audio track fails two gates:

```text
FAIL  resolution: 1280x720 (long edge >= 1920px)
PASS  frame rate: 24.00 fps (>= 24.0)
PASS  duration: 90.00s (0 < duration <= 150.0s)
FAIL  audio stream: missing - sound is half the edit (gate G8)
```

Add `--loudness` before uploading to check the -14 LUFS target and the true
peak (gate G8).

## The checker does not check the aspect ratio

The resolution gate only measures the long edge, so a vertical 1080x1920
render also passes `--min-width 1920`. To confirm the export really is 16:9,
read the size with ffprobe:

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 trailer-16x9.mp4
```

```text
1920,1080
```

## In CI

Use `--json` to keep the measurements in the job log, or `--quiet` when
only the exit code matters. Both exit `0` on a pass, `1` on a failed gate
and `2` when the file cannot be probed, so either one fails the job when
something is wrong.

```yaml
- name: Check the YouTube trailer export
  run: poster-check trailer-16x9.mp4 --min-width 1920 --max-duration 150 --json
```

```yaml
- name: Check the YouTube trailer export (exit code only)
  run: poster-check trailer-16x9.mp4 --min-width 1920 --max-duration 150 --quiet
```

## Try it without a real trailer

ffmpeg can make a 90-second test clip with a tone as its audio track:

```bash
ffmpeg -f lavfi -i testsrc2=size=1920x1080:rate=24 -f lavfi -i sine=frequency=440:sample_rate=48000 \
  -t 90 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest trailer-16x9.mp4
poster-check trailer-16x9.mp4 --min-width 1920 --max-duration 150
```
