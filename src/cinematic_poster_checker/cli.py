"""ffprobe-based quality-gate checker.

Checks the measurable export basics from docs/quality-gates.md:
resolution, frame rate, duration, and presence of an audio stream.
Loudness / motion gates still need the ffmpeg passes described there.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from dataclasses import dataclass

if __package__:
    from . import __version__
else:  # Keep direct execution of cli.py working from a source checkout.
    from __init__ import __version__


@dataclass
class Check:
    name: str
    ok: bool
    detail: str


def probe(path: str) -> dict:
    """Run ffprobe and return parsed JSON. Raises RuntimeError on failure."""
    cmd = [
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_format", "-show_streams", path,
    ]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, check=True)
    except FileNotFoundError as exc:
        raise RuntimeError("ffprobe not found; install ffmpeg first") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"ffprobe failed for {path}: {exc.stderr.strip()}") from exc
    return json.loads(out.stdout)


def _fps(stream: dict) -> float:
    rate = stream.get("avg_frame_rate") or stream.get("r_frame_rate") or "0/1"
    num, _, den = rate.partition("/")
    try:
        return float(num) / float(den or 1)
    except (ValueError, ZeroDivisionError):
        return 0.0


def evaluate(data: dict, *, min_width: int = 1080, min_fps: float = 24.0,
             max_duration: float = 60.0) -> list[Check]:
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    checks: list[Check] = []
    if video is None:
        return [Check("video stream", False, "no video stream found")]
    width, height = int(video.get("width", 0)), int(video.get("height", 0))
    checks.append(Check(
        "resolution", max(width, height) >= min_width,
        f"{width}x{height} (long edge >= {min_width}px)"))
    fps = _fps(video)
    checks.append(Check("frame rate", fps >= min_fps, f"{fps:.2f} fps (>= {min_fps})"))
    duration = float(data.get("format", {}).get("duration", 0) or 0)
    checks.append(Check(
        "duration", 0 < duration <= max_duration,
        f"{duration:.2f}s (0 < duration <= {max_duration}s)"))
    checks.append(Check(
        "audio stream", audio is not None,
        "present" if audio else "missing - sound is half the edit (gate G8)"))
    return checks


def loudness(path: str) -> tuple[float, float]:
    """Return (integrated LUFS, true peak dB) via ffmpeg loudnorm analysis."""
    cmd = ["ffmpeg", "-i", path, "-vn", "-af",
           "loudnorm=print_format=json", "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True)
    match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", out.stderr, re.S)
    if not match:
        raise RuntimeError("loudnorm analysis produced no result")
    data = json.loads(match.group(0))
    return float(data["input_i"]), float(data["input_tp"])


def near_still_ratio(path: str, *, sample_fps: int = 2,
                     width: int = 64, height: int = 64,
                     threshold: float = 1.0) -> float:
    """Fraction of sampled frame intervals that are near-still (gate G1).

    Frames are decoded to small grayscale rawvideo; an interval counts as
    near-still when mean absolute pixel difference is below threshold
    (0-255 scale).
    """
    cmd = ["ffmpeg", "-v", "error", "-i", path,
           "-vf", f"fps={sample_fps},scale={width}:{height},format=gray",
           "-f", "rawvideo", "-"]
    out = subprocess.run(cmd, capture_output=True)
    frame_size = width * height
    frames = [out.stdout[i:i + frame_size]
              for i in range(0, len(out.stdout) - frame_size + 1, frame_size)]
    if len(frames) < 2:
        return 0.0
    still = 0
    for prev, cur in zip(frames, frames[1:]):
        diff = sum(abs(a - b) for a, b in zip(prev, cur)) / frame_size
        if diff < threshold:
            still += 1
    return still / (len(frames) - 1)


def _finite_number(value: float) -> float | None:
    """JSON has no NaN or infinity; represent unbounded measurements as null."""
    return value if math.isfinite(value) else None


def _json_report(data: dict, checks: list[Check], analysis: dict) -> dict:
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    return {
        "resolution": ({"width": int(video.get("width", 0)),
                        "height": int(video.get("height", 0))}
                       if video is not None else None),
        "fps": _finite_number(_fps(video)) if video is not None else None,
        "duration": _finite_number(float(data.get("format", {}).get("duration", 0) or 0)),
        "audio_present": any(s.get("codec_type") == "audio" for s in streams),
        **analysis,
        "ok": all(c.ok for c in checks),
        "checks": [c.__dict__ for c in checks],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="poster-check",
        description="Check a poster video export against basic quality gates.")
    parser.add_argument("file", help="video file to probe")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--min-width", type=int, default=1080)
    parser.add_argument("--min-fps", type=float, default=24.0)
    parser.add_argument("--max-duration", type=float, default=60.0)
    parser.add_argument("--json", action="store_true",
                        help="output one JSON object with metrics and check results")
    parser.add_argument("--quiet", action="store_true",
                        help="print nothing on stdout; rely on the exit code "
                             "(errors still go to stderr)")
    parser.add_argument("--loudness", action="store_true",
                        help="also check integrated loudness / true peak (gate G8)")
    parser.add_argument("--motion", action="store_true",
                        help="also check near-still ratio <= 15%% (gate G1)")
    args = parser.parse_args(argv)
    try:
        data = probe(args.file)
        checks = evaluate(data, min_width=args.min_width,
                          min_fps=args.min_fps, max_duration=args.max_duration)
        analysis: dict = {}
        if args.loudness:
            lufs, peak = loudness(args.file)
            analysis.update(loudness_lufs=_finite_number(lufs),
                            true_peak_db=_finite_number(peak))
            checks.append(Check("loudness", -16.0 <= lufs <= -12.0,
                                f"{lufs:.1f} LUFS (target about -14)"))
            checks.append(Check("true peak", peak <= -1.0,
                                f"{peak:.1f} dB (<= -1 dB)"))
        if args.motion:
            ratio = near_still_ratio(args.file)
            analysis["near_still_ratio"] = _finite_number(ratio)
            checks.append(Check("near-still ratio", ratio <= 0.15,
                                f"{ratio:.1%} (<= 15%)"))
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not args.quiet:
        if args.json:
            print(json.dumps(_json_report(data, checks, analysis),
                             indent=2, allow_nan=False))
        else:
            for c in checks:
                print(f"{'PASS' if c.ok else 'FAIL'}  {c.name}: {c.detail}")
    return 0 if all(c.ok for c in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
