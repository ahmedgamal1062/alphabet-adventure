"""Fail on missing measurements or coverage below the agreed floor."""
import json
from pathlib import Path

python = json.loads(Path("python-coverage.json").read_text())
js = json.loads(Path("coverage/coverage-summary.json").read_text())
scripts = {Path(path).resolve(): data for path, data in js.items() if path != "total"}
for script in Path("static/js").rglob("*.js"):
    if script.resolve() not in scripts:
        raise SystemExit(f"Missing coverage for {script}")

# The alphabet script is reported even before it has browser tests.
checks = {
    "Flask statements and branches": (python["files"]["app.py"]["summary"]["percent_covered"], 90),
    "Sight words JS lines": (scripts[Path("static/js/sight_words.js").resolve()]["lines"]["pct"], 85),
}
failed = []
for label, (actual, minimum) in checks.items():
    print(f"{label} = {actual:.2f}% (minimum {minimum}%)")
    if actual < minimum:
        failed.append(label)
if failed:
    raise SystemExit("Coverage below minimum for " + ", ".join(failed))
