# Example: batch-checking a folder of exports in CI

Run this Bash example from the repository root with `poster-check` and
`ffprobe` installed. It checks regular, non-hidden `.mp4` files directly
inside `exports/` (not recursively or through symlinks). Use a fresh
`reports/` directory for each job to avoid mixing reports from earlier runs.

## Batch check

Put the following in a CI step that uses Bash (or save it as a Bash
script). Quoting the paths preserves file names containing spaces.

```bash
set -euo pipefail
shopt -s nullglob

export_dir="./exports"
report_dir="./reports"
mkdir -p "$report_dir"

count=0
status=0
for video in "$export_dir"/*.mp4; do
  [[ -f "$video" && ! -L "$video" ]] || continue
  count=$((count + 1))
  report="$report_dir/${video##*/}.json"

  if json=$(poster-check "$video" --json); then
    rc=0
  else
    rc=$?
  fi

  if [[ ( "$rc" -eq 0 || "$rc" -eq 1 ) && -n "$json" ]]; then
    printf '%s\n' "$json" > "$report"
    printf 'CHECK %s (exit %s) -> %s\n' "$video" "$rc" "$report"
  else
    printf 'ERROR %s (exit %s): no JSON report\n' "$video" "$rc" >&2
  fi
  if [[ "$rc" -ne 0 || -z "$json" ]]; then
    status=1
  fi
done

if (( count == 0 )); then
  printf 'No MP4 exports found in %s\n' "$export_dir" >&2
  exit 1
fi
printf 'Batch exit: %s\n' "$status"
exit "$status"
```

Each file is checked even if an earlier file fails a gate. The checker
returns 0 for passing gates, 1 for a failed gate and 2 for a probe
error. Reports are written for passes and gate failures; probe errors
appear on stderr and produce no JSON report. The batch returns 1 if
any check fails, any check errors or no matching exports are found.

Keep `reports/` as a CI artifact, including when the check step fails.
Do not combine `--json` with `--quiet`, which suppresses the report.

## Expected output

Suppose `01 good export.mp4` is a 1080x1080 export and
`02 small export.mp4` is a 640x480 export. Both are two seconds long,
at 24 fps, with an audio stream.

```text
CHECK ./exports/01 good export.mp4 (exit 0) -> ./reports/01 good export.mp4.json
CHECK ./exports/02 small export.mp4 (exit 1) -> ./reports/02 small export.mp4.json
Batch exit: 1
```

The passing JSON report contains the measurements and the results
of each gate:

```json
{
  "resolution": {
    "width": 1080,
    "height": 1080
  },
  "fps": 24.0,
  "duration": 2.0,
  "audio_present": true,
  "ok": true,
  "checks": [
    {
      "name": "resolution",
      "ok": true,
      "detail": "1080x1080 (long edge >= 1080px)"
    },
    {
      "name": "frame rate",
      "ok": true,
      "detail": "24.00 fps (>= 24.0)"
    },
    {
      "name": "duration",
      "ok": true,
      "detail": "2.00s (0 < duration <= 60.0s)"
    },
    {
      "name": "audio stream",
      "ok": true,
      "detail": "present"
    }
  ]
}
```

The smaller export's report has `ok: false`, and its resolution
check has `ok: false` with detail
`640x480 (long edge >= 1080px)`. The other three checks pass.

If all exports pass, the batch exits 0. An empty or missing
`exports/` directory instead prints an error and exits 1, so a
missing build artifact cannot accidentally pass CI.
