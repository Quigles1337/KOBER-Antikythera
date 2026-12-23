"""Validate reading sets before comparing them with any hypothesis."""

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path

from .eym import MONTHS, Month

CALIBRATION = Path(__file__).resolve().parents[1] / "data" / "calibration.json"
STATUSES = ("observed", "uncertain", "reconstructed", "missing")


@dataclass(frozen=True)
class Reading:
    id: str
    month: int
    kind: str
    status: str
    value: bool | None
    locator: str
    note: str
    absence_basis: str | None = None

    def __post_init__(self):
        for key in ("id", "locator", "note"):
            require_text(getattr(self, key), key)
        if type(self.month) is not int or not 1 <= self.month <= MONTHS:
            raise ValueError(f"{self.id}: month must be an integer in 1..{MONTHS}")
        if self.kind not in ("lunar", "solar") or self.status not in STATUSES:
            raise ValueError(f"{self.id}: invalid kind or status")
        if self.value is not None and type(self.value) is not bool:
            raise ValueError(f"{self.id}: expected a boolean or null")
        if self.status == "missing" and self.value is not None:
            raise ValueError(f"{self.id}: missing evidence must be null")
        if self.status in ("observed", "reconstructed") and self.value is None:
            raise ValueError(f"{self.id}: {self.status} needs an explicit boolean")
        if self.status == "observed" and self.value is False:
            require_text(self.absence_basis, f"{self.id}: absence_basis")
        elif self.absence_basis is not None:
            raise ValueError(f"{self.id}: absence_basis only applies to observed false")

    @property
    def cell(self):
        return (self.month, self.kind)


def require_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text")


@dataclass(frozen=True)
class ReadingSet:
    role: str
    source: str
    reference: str
    basis: str
    readings: tuple[Reading, ...]
    sha256: str


def _unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key: {key}")
        obj[key] = value
    return obj


def load_readings(path: Path, *, calibration: ReadingSet | None = None) -> ReadingSet:
    """Passing the calibration set requests a separate, declared holdout."""
    raw = path.read_bytes()
    obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique_keys)
    fields = {"role", "source", "reference", "basis", "readings"}
    if not isinstance(obj, dict) or set(obj) != fields:
        raise ValueError(f"{path}: expected exactly {sorted(fields)}")
    role = "holdout" if calibration is not None else "calibration"
    if obj["role"] != role:
        raise ValueError(f"{path}: expected role {role}")
    for key in ("source", "reference", "basis"):
        require_text(obj[key], key)
    if not isinstance(obj["readings"], list):
        raise ValueError(f"{path}: readings must be an array")
    try:
        readings = tuple(Reading(**row) for row in obj["readings"])
    except TypeError as exc:
        raise ValueError(f"{path}: malformed reading ({exc})") from exc
    if len({r.id for r in readings}) != len(readings):
        raise ValueError(f"{path}: duplicate reading id")
    if len({r.cell for r in readings}) != len(readings):
        raise ValueError(f"{path}: duplicate month and kind, use separate variant files")
    if calibration is not None:
        for key in ("source", "reference"):
            if obj[key].strip().casefold() == getattr(calibration, key).strip().casefold():
                raise ValueError(f"{path}: holdout reuses calibration {key}")
        used_ids = {r.id for r in calibration.readings}
        fitted = {r.cell for r in calibration.readings if r.status == "observed"}
        for r in readings:
            if r.id in used_ids or r.cell in fitted:
                raise ValueError(f"{r.id}: overlaps calibration readings")
    return ReadingSet(
        role,
        obj["source"],
        obj["reference"],
        obj["basis"],
        readings,
        hashlib.sha256(raw).hexdigest(),
    )


def assess(rows: tuple[Month, ...], data: ReadingSet | None) -> dict:
    """Only observed type readings can contradict a prediction."""
    results = []
    if data is not None:
        for reading in data.readings:
            month = rows[reading.month - 1]
            predicted = getattr(month, reading.kind)
            if reading.status != "observed":
                outcome = "skipped"
            elif reading.value == predicted:
                outcome = "match"
            else:
                outcome = "counterexample"
            results.append({**asdict(reading), "predicted": predicted, "outcome": outcome})
    tested = sum(r["outcome"] != "skipped" for r in results)
    failures = sum(r["outcome"] == "counterexample" for r in results)
    return {
        "role": data.role if data else "holdout",
        "source": data.source if data else None,
        "reference": data.reference if data else None,
        "basis": data.basis if data else None,
        "sha256": data.sha256 if data else None,
        "tested": tested,
        "counterexamples": failures,
        "skipped": len(results) - tested,
        "verdict": "contradicted" if failures else "compatible" if tested else "untested",
        "readings": results,
    }
