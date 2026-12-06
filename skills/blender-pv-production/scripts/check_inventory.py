"""Check a revision's QA inventory and its local release evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit

CORE = {"scope", "asset-origin", "environment-action", "motion", "visual", "audio", "encoding", "delivery"}
ACTIVE = {"executed", "adapted", "inherited"}
MODES = ACTIVE | {"planned", "unused", "blocked"}
STATES = {"verified", "pending", "failed", "blocked"}
MEDIA_FIELDS = ("width", "height", "fps", "frames", "seconds")
SHA256 = re.compile(r"[0-9a-f]{64}")


def required_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: expected nonempty text")
    return value


def mapping(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label}: expected object")
    return value


def sequence(value, label):
    if not isinstance(value, list):
        raise ValueError(f"{label}: expected array")
    return value


def keyed(items, label):
    result = {}
    for row in sequence(items, label):
        row = mapping(row, label)
        key = required_text(row.get("id"), f"{label}.id")
        if key in result:
            raise ValueError(f"{label}: duplicate ID {key}")
        result[key] = row
    return result


def read_json(path):
    return mapping(json.loads(path.read_text(encoding="utf-8-sig")), str(path))


def file_path(base, value, label):
    path = base / required_text(value, label)
    if not path.is_file():
        raise ValueError(f"{label}: missing file {path}")
    return path


def evidence_revisions(row, base, label, release):
    revisions = set()
    for proof in sequence(row.get("evidence"), f"{label}.evidence"):
        proof = mapping(proof, f"{label}.evidence")
        revisions.add(required_text(proof.get("revision"), f"{label}.evidence.revision"))
        required_text(proof.get("observation"), f"{label}.evidence.observation")
        if release:
            file_path(base, proof.get("path"), f"{label}.evidence.path")
        else:
            required_text(proof.get("path"), f"{label}.evidence.path")
    return revisions


def sha256(path):
    with path.open("rb") as source:
        checksum = hashlib.sha256()
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            checksum.update(chunk)
        return checksum.hexdigest()


def probe_mp4(path, artifact):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,avg_frame_rate,nb_frames:format=format_name,duration",
            "-of", "json", str(path),
        ],
        capture_output=True, text=True, timeout=20,
    )
    if result.returncode:
        raise ValueError("artifact ffprobe could not open a video container")
    probe = json.loads(result.stdout)
    streams = probe.get("streams", [])
    container = probe.get("format", {})
    if not streams or "mp4" not in container.get("format_name", "").split(","):
        raise ValueError("artifact is not a readable MP4 video")
    video = streams[0]
    actual = (
        video.get("width"), video.get("height"), video.get("avg_frame_rate"),
        int(video.get("nb_frames", 0)), float(container.get("duration", 0)),
    )
    if actual[:4] != tuple(artifact[key] for key in MEDIA_FIELDS[:4]) or abs(actual[4] - artifact["seconds"]) > .04:
        raise ValueError("physical MP4 dimensions, frame rate, frame count or duration do not match the inventory")


def check_delivery(data, base):
    artifact = mapping(data.get("artifact"), "artifact")
    artifact_path = file_path(base, artifact.get("path"), "artifact.path")
    expected = required_text(artifact.get("sha256"), "artifact.sha256")
    if not SHA256.fullmatch(expected) or sha256(artifact_path) != expected:
        raise ValueError("artifact SHA-256 does not match actual file")
    delivery = mapping(data.get("delivery"), "delivery")
    report = read_json(file_path(base, delivery.get("readback_report"), "delivery.readback_report"))
    if report.get("sha256") != expected or report.get("decoded_entire_file") is not True:
        raise ValueError("readback must match the file hash and confirm full decoding")
    for field in MEDIA_FIELDS:
        if artifact.get(field) is None or artifact[field] != report.get(field):
            raise ValueError(f"readback does not match artifact.{field}")
    probe_mp4(artifact_path, artifact)
    if delivery.get("kind") == "tailnet":
        url = required_text(delivery.get("url"), "delivery.url")
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not (parsed.hostname or "").endswith(".ts.net") or not parsed.path.lower().endswith(".mp4"):
            raise ValueError("delivery.url must be a Tailnet HTTPS MP4 URL")
        network = mapping(report.get("tailnet"), "readback.tailnet")
        if (
            network.get("url") != url or network.get("range_status") != 206
            or network.get("content_type") != "video/mp4" or network.get("sha256") != expected
        ):
            raise ValueError("Tailnet readback must match URL, MP4 MIME, Range 206 and file hash")
    elif delivery.get("kind") != "local":
        raise ValueError("delivery.kind must be tailnet or local")


def check_dream_loop(data, base):
    path = file_path(base, data.get("dream_loop_report"), "dream_loop_report")
    report = read_json(path)
    file_path(path.parent, report.get("target"), "dream_loop.target")
    if report.get("artifact_sha256") != data["artifact"]["sha256"]:
        raise ValueError("dream-loop review must identify the final MP4")
    rounds = sequence(report.get("rounds"), "dream_loop.rounds")
    if len(rounds) < 2:
        raise ValueError("dream-loop needs a baseline and a post-change review")
    captures = set()
    reviews = set()
    for index, value in enumerate(rounds, 1):
        label = f"dream_loop.rounds[{index}]"
        row = mapping(value, label)
        required_text(row.get("reviewer"), f"{label}.reviewer")
        required_text(row.get("change"), f"{label}.change")
        captures.add(file_path(path.parent, row.get("capture"), f"{label}.capture"))
        reviews.add(file_path(path.parent, row.get("review"), f"{label}.review"))
    if len(captures) != len(rounds) or len(reviews) != len(rounds):
        raise ValueError("each dream-loop round needs a distinct capture and review record")


def check(path, release, required_set=None):
    data = read_json(path)
    if data.get("schema_version") != 1:
        raise ValueError("unsupported schema_version")
    required_text(data.get("project"), "project")
    revision = required_text(data.get("revision"), "revision")
    repos = keyed(data.get("repositories"), "repositories")
    checks = keyed(data.get("checks"), "checks")
    requirements = mapping(data.get("required_repositories"), "required_repositories")
    if required_set:
        missing = read_json(required_set).keys() - requirements.keys()
        if missing:
            raise ValueError(f"required set entries absent from inventory: {', '.join(sorted(missing))}")
    for key, modes in requirements.items():
        if not sequence(modes, f"required_repositories.{key}") or set(modes) - ACTIVE:
            raise ValueError(f"{key}: required usage modes must be executed, adapted or inherited")
        if release and (key not in repos or repos[key].get("usage") not in modes):
            raise ValueError(f"{key}: missing required usage (allowed: {', '.join(modes)})")
    for key, row in repos.items():
        label = f"repositories.{key}"
        required_text(row.get("url"), f"{label}.url")
        required_text(row.get("contribution"), f"{label}.contribution")
        mode = row.get("usage")
        if mode not in MODES:
            raise ValueError(f"{label}: invalid usage")
        revisions = evidence_revisions(row, path.parent, label, release)
        if release and mode in ACTIVE:
            if revision not in revisions:
                raise ValueError(f"{label}: missing evidence from current revision {revision}")
            if mode == "inherited" and not revisions - {revision}:
                raise ValueError(f"{label}: inherited usage also needs evidence from its source revision")
    if release and CORE - checks.keys():
        raise ValueError(f"missing core checks: {', '.join(sorted(CORE - checks.keys()))}")
    for key, row in checks.items():
        label = f"checks.{key}"
        required_text(row.get("acceptance"), f"{label}.acceptance")
        status = row.get("status")
        if status not in STATES:
            raise ValueError(f"{label}: invalid status")
        revisions = evidence_revisions(row, path.parent, label, release)
        if release and (status != "verified" or revision not in revisions):
            raise ValueError(f"{label}: release needs verified evidence from {revision}")
    if release:
        check_delivery(data, path.parent)
        if data.get("dream_loop_required") is True:
            check_dream_loop(data, path.parent)
    return {
        "status": "release_inventory_valid" if release else "inventory_structure_valid",
        "revision": revision,
        "repositories": {mode: sum(row["usage"] == mode for row in repos.values()) for mode in sorted(MODES)},
        "checks": len(checks),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--release", action="store_true", help="Check required tools, finished QA and readback evidence")
    parser.add_argument("--required-set", type=Path, help="Pin minimum repository IDs from an external requirements preset")
    options = parser.parse_args()
    try:
        print(json.dumps(check(options.inventory, options.release, options.required_set), ensure_ascii=False))
    except (ValueError, OSError, TypeError, subprocess.TimeoutExpired) as error:
        print(f"QA blocked: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
