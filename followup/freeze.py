"""Create once before source review. Default action verifies the frozen record."""

import csv
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from antikythera.__main__ import write_csv
from antikythera.eym import Hypothesis, generate
from antikythera.solver import describe

from .publication import ORIGINAL_MANIFEST_SHA256, PUBLIC_SHA256

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FROZEN = HERE / "frozen"
MANIFEST = FROZEN / "manifest.json"
NODES = (56, 58, 60, 62, 64, 66)
NAMES = tuple(f"D{n}" for n in NODES)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def create():
    baseline = json.loads((ROOT / "analysis/grid.json").read_bytes())
    candidates = baseline["predictions_before_month_checks"]
    models = [Hypothesis(d) for d in NODES]
    if [describe(m) for m in models] != [c["hypothesis"] for c in candidates]:
        raise ValueError("unexpected calibration grid")
    FROZEN.mkdir(exist_ok=False)
    columns = {}
    for name, model in zip(NAMES, models, strict=True):
        write_csv(FROZEN / f"{name}.csv", model)
        columns[name] = generate(model)
    with (FROZEN / "splits.csv").open("x", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["month", "question", *NAMES])
        for n in range(1, 224):
            for question in ("lunar", "solar", "any"):
                answers = []
                for name in NAMES:
                    row = columns[name][n - 1]
                    value = row.glyph != "none" if question == "any" else getattr(row, question)
                    answers.append(int(value))
                if len(set(answers)) > 1:
                    writer.writerow([n, question, *answers])
    paths = [ROOT / f for f in (".gitattributes", ".gitignore", "ruff.toml", "README.md")]
    for folder in ("analysis", "antikythera", "PROGRAM", "data", "tests"):
        paths.extend(p for p in (ROOT / folder).iterdir() if p.is_file())
    paths += [HERE / f for f in ("freeze.py", "__init__.py", "PROTOCOL.md")]
    paths.extend(FROZEN.glob("*.csv"))
    manifest = {
        "frozen_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "candidates": dict(zip(NAMES, map(describe, models), strict=True)),
        "sha256": {p.relative_to(ROOT).as_posix(): digest(p) for p in paths},
    }
    with MANIFEST.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(manifest, indent=2, sort_keys=True) + "\n")


def verify():
    """Check the historical commitment and the exact public versions of five files."""
    if digest(MANIFEST) != ORIGINAL_MANIFEST_SHA256:
        raise ValueError("manifest differs from the pre-search fingerprint")
    manifest = json.loads(MANIFEST.read_bytes())
    if set(PUBLIC_SHA256) != {
        ".gitattributes",
        ".gitignore",
        "README.md",
        "PROGRAM/SOURCES.md",
        "followup/freeze.py",
    }:
        raise ValueError("unexpected publication paths")
    for relative, original in manifest["sha256"].items():
        expected = PUBLIC_SHA256.get(relative, original)
        if digest(ROOT / relative) != expected:
            raise ValueError(f"changed after freeze: {relative}")
    return manifest


if __name__ == "__main__":
    if sys.argv[1:] == ["--create"]:
        create()
    elif sys.argv[1:]:
        sys.exit("usage: python -B -m followup.freeze [--create]")
    info = verify()
    print(info["frozen_utc"], len(info["sha256"]) - len(PUBLIC_SHA256), "original hashes verified")
    print(len(PUBLIC_SHA256), "publication hashes verified")
    print("Manifest SHA-256", digest(MANIFEST))
