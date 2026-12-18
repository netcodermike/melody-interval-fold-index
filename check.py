"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

from core import analyze, pitch

assert report["span"] == 20
assert [step["semitones"] for step in report["steps"]] == [4, 16, -4, -12, 0]
assert { (item["direction"], item["folded"]): item["count"] for item in report["groups"] } == {
    ("up", 4): 2, ("down", 4): 1, ("down", 0): 1, ("unison", 0): 1,
}
assert pitch("B#3") == pitch("C4")
assert analyze({"notes": ["C-1", "G9"]})["steps"][0]["folded"] == 7
rejects({"notes": ["C4"]})
rejects({"notes": ["C4", "G#9"]})
rejects({"notes": ["C4", True]})

print("Synthetic sample and edge cases passed.")

root = Path(__file__).resolve().parent
with TemporaryDirectory() as directory:
    path = Path(directory) / "case.json"
    data = json.loads((root / "sample.json").read_text(encoding="utf-8"))
    data.update({'notes': ['C4', 'C6', 'B5']})
    path.write_text(json.dumps(data), encoding="utf-8-sig")
    args = [sys.executable, "app.py"] + [str(path)]
    text = subprocess.check_output(args, cwd=root, timeout=30)
    assert b"Largest leap:" in text
    args.append("--json")
    actual = json.loads(subprocess.check_output(args, cwd=root, timeout=30))
    assert actual["largest_leap"] == 24, actual

    data.update({'notes': ['A4', 'H4']})
    path.write_text(json.dumps(data), encoding="utf-8")
    bad = subprocess.run(args, cwd=root, capture_output=True, timeout=30)
    assert bad.returncode == 2 and bad.stderr and not bad.stdout, bad
print("largest_leap and input validation passed.")
