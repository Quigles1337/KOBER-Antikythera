"""Separate reproduction of a published model from tests against readings."""

from dataclasses import asdict

from .evidence import ReadingSet, assess
from .eym import (
    FULL,
    LUNAR_LIMIT,
    MONTH,
    NEW,
    NORTH_LIMIT,
    YEAR,
    Hypothesis,
    Month,
    counts,
    generate,
    hypotheses,
)
from .gears import check_gears

# F14 Fig. 7, lower blocks. Model output in signed order, grouped as printed.
# fmt: off
SOLAR_BY_DISTANCE = (
    13, 149, 60, 102, 107,  # +20 ... +16
    55, 154, 8, 201,        # +15 ... +12
    184, 25, 137, 72, 90,   # +11 ... +7
    119, 43, 166, 219,      # +6  ... +3
    213, 172, 37, 125, 84,  # +2  ... -2
    78, 131, 31, 178, 207,  # -3  ... -7
)
# fmt: on
TOTALS = {"glyphs": 51, "lunar": 38, "solar": 28}
EXAMPLES = {
    37: ("both", "F14 Fig. 6A"),
    38: ("none", "F14 Fig. 6A"),
    78: ("solar", "F14 Fig. 4"),
    149: ("both", "F14 Glyph distribution"),
}


def reproduction(rows: tuple[Month, ...], totals: dict) -> dict:
    """Failures here mean disagreement with F14, not with an artifact."""
    errors = []

    def compare(key, source, expected, actual):
        if expected != actual:
            errors.append(dict(id=key, source=source, expected=expected, actual=actual))

    for key, expected in TOTALS.items():
        compare(key, "F14 Glyph distribution", expected, totals[key])
    for number, (expected, source) in EXAMPLES.items():
        compare(f"glyph[{number}]", source, expected, rows[number - 1].glyph)
    for index, number in enumerate(SOLAR_BY_DISTANCE):
        row = rows[number - 1]
        compare(
            f"solar_north[{number}]", "F14 Fig. 7", 20 - index, row.new.north if row.solar else None
        )
    return {
        "checks": len(TOTALS) + len(EXAMPLES) + len(SOLAR_BY_DISTANCE),
        "failures": errors,
        "matches_totals": all(totals[k] == v for k, v in TOTALS.items()),
    }


def describe(model: Hypothesis) -> dict:
    return {
        **asdict(model),
        "ascending": model.ascending,
        "month_eyu": MONTH,
        "year_eyu": YEAR,
        "full_eyu": FULL,
        "new_eyu": NEW,
        "lunar_limit": LUNAR_LIMIT,
        "north_limit": NORTH_LIMIT,
    }


def analyze(
    model: Hypothesis,
    calibration: ReadingSet,
    holdout: ReadingSet | None = None,
    *,
    months=(78, 149),
    m3=27,
) -> dict:
    if calibration.role != "calibration" or (holdout and holdout.role != "holdout"):
        raise ValueError("analyze requires calibration followed by a separate holdout")
    rows = generate(model)
    totals = counts(rows)
    return {
        "hypothesis": describe(model),
        "counts": totals,
        "suppressed_months": [m.number for m in rows if m.suppressed],
        "selected": [{**asdict(m), "glyph": m.glyph} for m in rows if m.number in months],
        "reproduction": reproduction(rows, totals),
        "calibration": assess(rows, calibration),
        "holdout": assess(rows, holdout),
        "gears": check_gears(m3),
    }


def solve(calibration: ReadingSet) -> dict:
    """Audit a fixed grid with no access to any held-out file."""
    if calibration.role != "calibration":
        raise ValueError("the grid search accepts calibration data only")
    tested = total_matches = compatible = 0
    combined = []
    survivors = []
    controls = []
    for model in hypotheses():
        rows = generate(model)
        totals = counts(rows)
        checks = reproduction(rows, totals)
        observed = assess(rows, calibration)
        tested += 1
        total_matches += checks["matches_totals"]
        compatible += observed["verdict"] == "compatible"
        if checks["matches_totals"] and observed["verdict"] == "compatible":
            # Contrast predicted types before requiring agreement with the
            # published reconstructions. Neither column adds new evidence.
            combined.append(
                {
                    "hypothesis": describe(model),
                    "month_78": rows[77].glyph,
                    "month_149": rows[148].glyph,
                }
            )
        if not checks["failures"] and not observed["counterexamples"]:
            survivors.append(describe(model))
        if model in (Hypothesis(66, 7, False), Hypothesis(66, 20), Hypothesis(289, 7)):
            controls.append(
                {
                    "hypothesis": describe(model),
                    "counts": totals,
                    "first_reproduction_failure": next(iter(checks["failures"]), None),
                    "observed_conflicts": [
                        r["id"] for r in observed["readings"] if r["outcome"] == "counterexample"
                    ],
                }
            )
    return {
        "scope": "Calibration only. D=0..445, A opposite, south=7 or 20, suppression on or off.",
        "calibration_sha256": calibration.sha256,
        "tested": tested,
        "matching_totals_alone": total_matches,
        "compatible_with_observations_alone": compatible,
        "matching_totals_and_observations": len(combined),
        "predictions_before_month_checks": combined,
        "matching_all_calibration": survivors,
        "controls": controls,
    }
