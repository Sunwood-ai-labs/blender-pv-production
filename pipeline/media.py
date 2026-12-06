"""Verify a VANGUARD water PV MP4 and extract six cuts plus motion-adjacent frames."""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
import subprocess
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw


FPS = 30
FRAMES = 600
DURATION = 20.0
SIZE = (1920, 1080)
SHOT_CUTS = (
    ("light-sweep", 1.5), ("front-cue", 2.2), ("70mm-macro", 4.2),
    ("wire", 6.0), ("wire-to-clay", 7.0), ("clay", 7.733),
    ("clay-to-beauty", 8.5), ("beauty", 9.233), ("moving-profile", 11.5),
    ("rear-cue", 14.133), ("rear-wake", 14.633), ("hero-title", 18.5),
)
ADJACENT = {
    "rotor": (3.80, 4.00, 4.20, 4.40),
    "wake": (13.40, 13.80, 14.20, 14.60),
}


@dataclass(frozen=True)
class MediaProbe:
    video: dict
    audio: dict
    format: dict


def probe(path: Path) -> MediaProbe:
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)
    ], text=True, timeout=20))
    return MediaProbe(
        next(item for item in data["streams"] if item["codec_type"] == "video"),
        next(item for item in data["streams"] if item["codec_type"] == "audio"),
        data["format"],
    )


def validate_media(path: Path) -> MediaProbe:
    if not path.is_file():
        raise FileNotFoundError(path)
    media = probe(path)
    video = media.video
    expected = ("h264", 1920, 1080, "yuv420p", "30/1", 600)
    actual = (video.get("codec_name"), video.get("width"), video.get("height"), video.get("pix_fmt"), video.get("avg_frame_rate"), int(video.get("nb_frames", 0)))
    if actual != expected:
        raise RuntimeError(f"unexpected video contract: {actual} != {expected}")
    if abs(float(media.format["duration"]) - DURATION) > 0.04 or media.audio.get("codec_name") != "aac":
        raise RuntimeError("unexpected duration or audio codec")
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-"], check=True, timeout=40)
    return media


def frame_timestamps(path: Path) -> dict:
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "frame=best_effort_timestamp_time", "-of", "csv=p=0", str(path)
    ], text=True, timeout=30)
    times = [float(line.strip().split(",", 1)[0]) for line in raw.splitlines() if line.strip()]
    deltas = [b - a for a, b in zip(times, times[1:])]
    return {
        "timestamp_count": len(times),
        "duplicate_pts": sum(1 for delta in deltas if delta <= 1e-9),
        "max_frame_delta": max(deltas) if deltas else None,
        "min_frame_delta": min(deltas) if deltas else None,
        "expected_frame_delta": 1 / FPS,
    }


def extract(path: Path, evidence: Path, label: str, timestamp: float) -> Path:
    target = evidence / f"{label}.png"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-ss", f"{timestamp:.3f}", "-i", str(path),
        "-frames:v", "1", "-vf", "scale=480:270:flags=lanczos", str(target),
    ], check=True, timeout=15)
    with Image.open(target) as image:
        if image.size != (480, 270):
            raise RuntimeError(f"unexpected extraction size for {target}: {image.size}")
    return target


def contact_sheet(images: list[tuple[str, Path]], target: Path) -> None:
    columns, cell_w, cell_h = 3, 480, 305
    sheet = Image.new("RGB", (columns * cell_w, ((len(images) + columns - 1) // columns) * cell_h), "#11171a")
    draw = ImageDraw.Draw(sheet)
    for index, (label, image_path) in enumerate(images):
        x = index % columns * cell_w
        y = index // columns * cell_h
        with Image.open(image_path) as image:
            sheet.paste(image.convert("RGB"), (x, y + 30))
        draw.text((x + 12, y + 8), label, fill="#f0f4f5")
    sheet.save(target, quality=94)


def tailnet_readback(url: str, local: Path, target: Path) -> dict:
    target.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(Request(url, headers={"Range": "bytes=0-1023"}), timeout=10) as response:
        sample = response.read()
        if response.status != 206 or response.headers.get_content_type() != "video/mp4" or not response.headers.get("Content-Range", "").startswith("bytes 0-1023/") or len(sample) != 1024:
            raise RuntimeError("Tailnet MP4 Range response failed")
    with urlopen(url, timeout=20) as response:
        if response.status != 200 or response.headers.get_content_type() != "video/mp4":
            raise RuntimeError("Tailnet MP4 response failed")
        target.write_bytes(response.read())
    local_hash = hashlib.sha256(local.read_bytes()).hexdigest()
    remote_hash = hashlib.sha256(target.read_bytes()).hexdigest()
    if local_hash != remote_hash:
        raise RuntimeError("Tailnet MP4 hash differs from local export")
    return {"url": url, "range_status": 206, "content_type": "video/mp4", "sha256": remote_hash, "bytes": target.stat().st_size}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--url", help="Exact Tailnet HTTPS MP4 address to verify")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    source = args.video
    report = {}
    if args.url:
        url = urlsplit(args.url)
        if url.scheme != "https" or not (url.hostname or "").endswith(".ts.net") or not url.path.endswith(".mp4"):
            parser.error("Expected the exact HTTPS Tailnet MP4 URL")
        source = args.out / "readback.mp4"
        if source.resolve() == args.video.resolve():
            parser.error("Readback must not overwrite the input file")
        report["tailnet"] = tailnet_readback(args.url, args.video, source)

    probe = validate_media(source)
    timing = frame_timestamps(source)
    if (timing["timestamp_count"] != FRAMES or timing["duplicate_pts"] or
            abs(timing["max_frame_delta"] - 1 / FPS) > .001 or
            abs(timing["min_frame_delta"] - 1 / FPS) > .001):
        raise ValueError(f"Invalid frame cadence: {timing}")
    report.update(width=probe.video["width"], height=probe.video["height"], fps=probe.video["avg_frame_rate"],
                  frames=int(probe.video["nb_frames"]), seconds=float(probe.format["duration"]), timing=timing,
                  sha256=hashlib.sha256(source.read_bytes()).hexdigest(), decoded_entire_file=True)
    motion = [(f"{name}-{index}", stamp) for name, stamps in ADJACENT.items() for index, stamp in enumerate(stamps)]
    for name, frames in (("shots", SHOT_CUTS), ("motion", motion)):
        contact_sheet([(f"{stamp:.2f}s | {label}", extract(source, args.out, label, stamp)) for label, stamp in frames],
                      args.out / f"{name}.jpg")
    (args.out / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
