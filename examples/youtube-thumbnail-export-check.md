# Example: checking a 16:9 YouTube thumbnail (1280x720)

Use this example for a still PNG or JPEG exported at exactly 1280x720
pixels. Install `ffprobe` from FFmpeg and run the check in Bash. Use
[`poster-check` for a trailer](youtube-trailer-export-check.md), not a
thumbnail: its long-edge gate alone cannot distinguish a landscape image
from a portrait image, and its video checks expect duration and audio.

## Check the dimensions

Save the block as `check-thumbnail.sh` and run `bash check-thumbnail.sh`,
or place it in a Bash CI step. Replace the path with your thumbnail. Keep
it quoted if the name contains spaces. The check compares both dimensions,
in width-height order.

```bash
thumbnail="./my thumbnail.png"

if ! size=$(ffprobe -v error -select_streams v:0 \
    -show_entries stream=width,height -of csv=p=0 -i "$thumbnail"); then
  printf 'ERROR  cannot probe %s\n' "$thumbnail" >&2
  exit 2
fi

case "$size" in
  1280,720)
    printf 'PASS  dimensions: 1280x720\n'
    ;;
  ""|0,*|*,0)
    printf 'ERROR  no usable dimensions in %s\n' "$thumbnail" >&2
    exit 2
    ;;
  *)
    printf 'FAIL  expected 1280x720; got %s (width,height)\n' "$size" >&2
    exit 1
    ;;
esac
```

## Expected output

```text
PASS  dimensions: 1280x720
```

A 720x1280 portrait and a 1920x1080 landscape both fail. The portrait has
the same long edge as the target; the landscape has the right aspect
ratio but the wrong pixel dimensions.

Exit code `0` means the size matches, `1` means it differs, and `2` means
the probe failed or did not return usable dimensions. This checks dimensions
only, not the file format, file size, image integrity, or upload eligibility.
