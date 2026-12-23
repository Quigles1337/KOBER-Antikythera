"""Compare published readings with the fixed predictions. No model fitting."""

import argparse
import csv
import hashlib
import json
from dataclasses import asdict
from pathlib import Path

from antikythera.evidence import CALIBRATION, Reading, _unique_keys, load_readings, require_text
from antikythera.eym import MONTHS

from .freeze import FROZEN, HERE, MANIFEST, NAMES, digest, verify

PIN = "5289f9d26c1922fd69f851089bbf026ab944d49424b5752fabb15f662ed7e2a1"
REGISTER = HERE / "readings.json"
TRACKS = {
    "known": "recheck",
    "strengthened": "recheck",
    "unresolved": "context",
    "excluded": "skipped",
}


def predictions():
    """Check the external commitment before using any of its file hashes."""
    if digest(MANIFEST) != PIN:
        raise ValueError("manifest differs from the pre-search fingerprint")
    manifest = verify()
    matrix = {}
    for name in NAMES:
        with (FROZEN / f"{name}.csv").open(encoding="utf-8", newline="") as handle:
            for n, row in zip(range(1, MONTHS + 1), csv.DictReader(handle), strict=True):
                if row["month"] != str(n):
                    raise ValueError(f"misaligned {name} cell {n}")
                for kind in ("lunar", "solar"):
                    if row[kind] not in ("0", "1"):
                        raise ValueError(f"invalid prediction in {name} cell {n}")
                    matrix.setdefault((n, kind), {})[name] = row[kind] == "1"
                matrix.setdefault((n, "any"), {})[name] = row["predicted_glyph"] != "none"
    return manifest, matrix


def register(raw):
    """The reviewed publications can never supply this study's holdout."""
    obj = json.loads(raw, object_pairs_hook=_unique_keys)
    if not isinstance(obj, dict) or set(obj) != {"sources", "object", "numbering", "readings"}:
        raise ValueError("invalid register fields")
    for field in ("object", "numbering"):
        require_text(obj[field], field)
    sources = obj["sources"]
    if not isinstance(sources, dict) or set(sources) != {"IJ19", "IAM16", "F08", "F14"}:
        raise ValueError("incomplete source history")
    for key, source in sources.items():
        require_text(source, key)
    if not isinstance(obj["readings"], list):
        raise ValueError("readings must be an array")
    cells, ids = set(), set()
    for row in obj["readings"]:
        if not isinstance(row, dict) or row.get("basis") not in tuple(TRACKS):
            raise ValueError("invalid publication basis")
        require_text(row.get("history"), "history")
        fields = {k: v for k, v in row.items() if k not in ("basis", "history")}
        try:
            r = Reading(**fields)
        except TypeError as exc:
            raise ValueError(f"malformed reading ({exc})") from exc
        if r.id in ids or r.cell in cells:
            raise ValueError(f"{r.id}: duplicate reading or repeated cell/type")
        ids.add(r.id)
        cells.add(r.cell)
        eligible = row["basis"] != "excluded"
        if (r.status == "observed") != eligible:
            raise ValueError(f"{r.id}: inconsistent preservation and eligibility")
        if r.status == "observed" and r.value is not True:
            raise ValueError(f"{r.id}: no certified absences in this review")
        row["track"] = TRACKS[row["basis"]]
    return obj


def add_holdout(review, path):
    """Optional later study. A declaration is subject to human source review."""
    data = load_readings(path, calibration=load_readings(CALIBRATION))
    for tag, citation in review["sources"].items():
        if data.source.strip().casefold() == tag.casefold() or data.reference.strip() in (
            citation,
            citation.split()[-1],
        ):
            raise ValueError("holdout reuses a screened source")
    seen = {row["id"] for row in review["readings"]}
    cells = {(row["month"], row["kind"]) for row in review["readings"]}
    for r in data.readings:
        if r.id in seen or r.cell in cells:
            raise ValueError(f"{r.id}: already screened in this study")
        review["readings"].append(
            {
                **asdict(r),
                "basis": "declared_holdout",
                "history": data.basis,
                "track": "holdout" if r.status == "observed" else "skipped",
            }
        )
    review["declared_holdout"] = {
        "source": data.source,
        "reference": data.reference,
        "basis": data.basis,
        "sha256": data.sha256,
    }


def summarize(rows, name):
    conflicts = [r["id"] for r in rows if name in r["conflicts"]]
    return {
        "tested": len(rows),
        "counterexamples": conflicts,
        "verdict": "contradicted" if conflicts else "compatible" if rows else "untested",
    }


def compare(holdout=None):
    manifest, matrix = predictions()
    raw = REGISTER.read_bytes()
    review = register(raw)
    if holdout is not None:
        add_holdout(review, holdout)
    readings = review["readings"]
    for row in readings:
        forecasts = matrix[row["month"], row["kind"]]
        row["predicted"] = forecasts
        row["conflicts"] = (
            None
            if row["track"] == "skipped"
            else [name for name, sign in forecasts.items() if sign != row["value"]]
        )
    groups = {
        track: [row for row in readings if row["track"] == track]
        for track in ("recheck", "context", "holdout")
    }
    groups["known_only"] = [row for row in readings if row["basis"] == "known"]
    splits = [cell for cell, answers in matrix.items() if len(set(answers.values())) > 1]
    return {
        "manifest_sha256": PIN,
        "frozen_utc": manifest["frozen_utc"],
        "register_sha256": hashlib.sha256(raw).hexdigest(),
        "split_questions": len(splits),
        "split_months": len({month for month, _ in splits}),
        "skipped": [row["id"] for row in readings if row["track"] == "skipped"],
        "candidates": {
            name: {key: summarize(rows, name) for key, rows in groups.items()} for name in NAMES
        },
        **review,
    }


def show(report):
    print("Frozen UTC", report["frozen_utc"], "  Manifest SHA-256", PIN)
    print(f"{report['split_questions']} differing questions in {report['split_months']} cells")
    print("Track      Reading       Type   Observed   " + "  ".join(NAMES))
    for row in report["readings"]:
        if row["track"] == "skipped":
            continue
        marks = "  ".join(f"{'yes' if row['predicted'][n] else 'no':>3}" for n in NAMES)
        print(
            f"{row['track']:10} {row['id']:13} {row['kind']:6} "
            f"{'yes' if row['value'] else 'no':10} {marks}"
        )
    print(f"Skipped {len(report['skipped'])} readings. Context is separate from validation.")
    print("Recheck conflicts include the earlier readings as a subset.")
    for name, result in report["candidates"].items():
        recheck = result["recheck"]
        known = result["known_only"]
        conflicts = recheck["counterexamples"]
        test = result["holdout"]
        print(
            f"{name}  conflicts {len(conflicts)}/{recheck['tested']}  "
            f"(earlier {len(known['counterexamples'])}/{known['tested']})  "
            f"{', '.join(conflicts) or 'none'}"
        )
        print(f"     holdout {test['verdict']} ({test['tested']} tested)", *test["counterexamples"])


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--json", action="store_true", help="print the complete comparison")
    cli.add_argument("--report", type=Path, help="save JSON to a new file")
    cli.add_argument("--holdout", type=Path, help="future separately audited reading set")
    args = cli.parse_args(argv)
    try:
        result = compare(args.holdout)
        rendered = json.dumps(result, indent=2, sort_keys=True)
        if args.report:
            with args.report.open("x", encoding="utf-8", newline="\n") as out:
                out.write(rendered + "\n")
        if args.json:
            print(rendered)
        else:
            show(result)
        return 0
    except (ValueError, OSError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
