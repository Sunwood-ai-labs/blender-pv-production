import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "skills/blender-pv-production/scripts")]
from audio import cue_mix, synthesize, water_mix
from check_inventory import check_dream_loop


class WorkflowTests(unittest.TestCase):
    def test_score_is_twenty_seconds_of_stereo_audio(self):
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            score = synthesize(temp / "score.wav")
            wet = water_mix(score, temp / "water.wav")
            mix = cue_mix(wet, temp / "mix.wav")
            with wave.open(str(mix), "rb") as wav:
                self.assertEqual((wav.getnchannels(), wav.getframerate(), wav.getnframes()), (2, 48000, 960000))
            self.assertNotEqual(wet.read_bytes(), mix.read_bytes())

    def test_single_dream_loop_review_cannot_satisfy_release(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("target.png", "baseline.png", "candidate.png", "first.md", "second.md"):
                (root / name).write_text(name, encoding="utf-8")
            sha = "a" * 64
            report = {"target": "target.png", "artifact_sha256": sha, "rounds": [
                {"reviewer": "first", "change": "Baseline", "capture": "baseline.png", "review": "first.md"}
            ]}
            inventory = {"artifact": {"sha256": sha}, "dream_loop_report": "report.json"}
            report_path = root / "report.json"
            report_path.write_text(json.dumps(report), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "baseline and a post-change review"):
                check_dream_loop(inventory, root)
            report["rounds"].append({"reviewer": "second", "change": "Adjusted lighting", "capture": "candidate.png", "review": "second.md"})
            report_path.write_text(json.dumps(report), encoding="utf-8")
            check_dream_loop(inventory, root)
            inventory["artifact"]["sha256"] = "b" * 64
            with self.assertRaisesRegex(ValueError, "identify the final MP4"):
                check_dream_loop(inventory, root)

    def test_document_local_links_resolve(self):
        paths = list(ROOT.glob("README*.md")) + list((ROOT / "docs").glob("*.md"))
        paths += list((ROOT / "docs/ja").glob("*.md"))
        paths += list((ROOT / "skills/blender-pv-production").rglob("*.md"))
        for path in paths:
            for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if not target.startswith(("https://", "http://", "#")):
                    self.assertTrue((path.parent / target.split("#", 1)[0]).exists(), (path.name, target))


if __name__ == "__main__":
    unittest.main()
