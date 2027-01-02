# Example: checking a vertical 9:16 reel (1080x1920)

Install [`poster-check`](../README.md#quality-gate-checker-cli) and
`ffprobe`, then run this against your exported `reel.mp4`:

```bash
poster-check reel.mp4 --min-width 1920
```

The default gates still require at least 24 fps, a duration greater than zero
and at most 60 seconds, and an audio stream. For a two-second, 30 fps reel
with an audio stream, the expected output is:

```text
PASS  resolution: 1080x1920 (long edge >= 1920px)
PASS  frame rate: 30.00 fps (>= 24.0)
PASS  duration: 2.00s (0 < duration <= 60.0s)
PASS  audio stream: present
```

Despite its name, `--min-width` checks the **long edge**, not the width.
A 1920x1080 landscape export or a 1440x2560 portrait export can pass that
gate. To require exactly 1080x1920, also compare the width and height in
that order. These examples check the first video stream's reported
dimensions, not rotation metadata or pixel aspect ratio.

## In CI

Add **one** of these GitHub Actions steps after installing the tools and
producing the export. The JSON step also needs `jq` on PATH.

### Save a JSON report

`--json` writes the measurements and gate results to stdout. For the
passing reel, `resolution` is `{"width": 1080, "height": 1920}` and
`ok` is `true`. That `ok` covers only the built-in gates; the next
command separately enforces the exact dimensions.

```yaml
- name: Check the reel and save a JSON report
  shell: bash
  run: |
    poster-check reel.mp4 --min-width 1920 --json > reel-check.json
    if ! jq -e '.resolution == {width: 1080, height: 1920}' reel-check.json >/dev/null; then
      echo "Expected 1080x1920; see reel-check.json." >&2
      exit 1
    fi
```

Keep `reel-check.json` as a CI artifact if you want the report after the job.
A failed built-in gate still writes a JSON report; a probe error writes no
JSON.

### Check without a report

`--quiet` suppresses stdout, so use `ffprobe` to read the dimensions.
A passing step prints nothing.

```yaml
- name: Check the reel without a report
  shell: bash
  run: |
    poster-check reel.mp4 --min-width 1920 --quiet
    size=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 reel.mp4)
    if [[ "$size" != "1080,1920" ]]; then
      printf 'Expected 1080,1920 (width,height); got %s\n' "$size" >&2
      exit 1
    fi
```

In either mode, `poster-check` exits `0` if its gates pass, `1` if a gate
fails, and `2` on a probe error. Probe errors still go to stderr in quiet
mode. The exact-size comparison runs only if the checker succeeds and
fails the step if the dimensions differ. Do not combine `--json` and
`--quiet`: quiet mode suppresses the JSON report.
