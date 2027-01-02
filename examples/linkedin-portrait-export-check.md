# Example: checking a LinkedIn 4:5 portrait export (1080x1350)

Use this example when your delivery target is a 1080x1350 portrait video.
Install [`poster-check`](../README.md#quality-gate-checker-cli) and `ffprobe`,
then run the built-in gates on the export:

```bash
poster-check ./linkedin-portrait.mp4 --min-width 1350
```

For a two-second, 30 fps export with an audio stream, expect:

```text
PASS  resolution: 1080x1350 (long edge >= 1350px)
PASS  frame rate: 30.00 fps (>= 24.0)
PASS  duration: 2.00s (0 < duration <= 60.0s)
PASS  audio stream: present
```

Despite its name, `--min-width` checks the **long edge**, not the width.
The built-in gates can pass a 1350x1080 landscape video, so check the
reported width and height separately. These checks use the first video
stream's dimensions, not its display rotation or pixel aspect ratio.

## Check dimensions in CI

Use exact mode when the deliverable must be 1080x1350. If the delivery
allows a small variation, ratio mode accepts a width-to-height ratio of
0.80 ± 0.01 (0.79 through 0.81, inclusive). This is an example tolerance,
not a platform limit. Both modes still require the built-in gates to pass.

Save this as `check-portrait.sh` and run it with Bash and `jq` installed.

```bash
set -euo pipefail

video=${1:-./linkedin-portrait.mp4}
mode=${2:-exact}
case "$mode" in
  exact|ratio) ;;
  *) printf 'Expected mode exact or ratio; got %s\n' "$mode" >&2; exit 2 ;;
esac

poster-check --min-width 1350 --json -- "$video" > portrait-check.json
if ! jq -e --arg mode "$mode" '
  .resolution | if $mode == "exact" then
    .width == 1080 and .height == 1350
  else
    .height > 0 and .width * 100 >= .height * 79 and .width * 100 <= .height * 81
  end
' portrait-check.json >/dev/null; then
  printf 'Failed %s dimension check; see portrait-check.json\n' "$mode" >&2
  exit 1
fi
```

```bash
bash check-portrait.sh ./linkedin-portrait.mp4 exact
bash check-portrait.sh ./linkedin-portrait.mp4 ratio
```

With all other gates passing:

| Export | Built-in gates | Exact mode | Ratio mode |
| --- | --- | --- | --- |
| 1080x1350 | Pass | Pass | Pass |
| 1090x1350 | Pass | Fail | Pass |
| 1350x1080 | Pass | Fail | Fail |
| 864x1080 | Fail (long edge) | Not reached | Not reached |

A passing script exits 0. `poster-check` exits 1 for a failed gate and 2
for a probe error; the script stops at either. A dimension mismatch exits 1
even when the JSON report's built-in `ok` is `true`. Keep the report for
the gate results and dimensions; probe errors go to stderr instead.
