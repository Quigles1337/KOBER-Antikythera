"""F06, Supplementary Notes 3, pp. 19–20. All ratios are magnitudes."""

from dataclasses import dataclass, replace
from fractions import Fraction
from math import prod


@dataclass(frozen=True)
class Mesh:
    driver: str
    driven: str
    teeth_in: int
    teeth_out: int

    def __post_init__(self):
        if any(type(t) is not int or t <= 0 for t in (self.teeth_in, self.teeth_out)):
            raise ValueError("tooth counts must be positive integers")

    @property
    def ratio(self) -> Fraction:
        return Fraction(self.teeth_in, self.teeth_out)


SAROS = (
    Mesh("b2", "l1", 64, 38),
    Mesh("l2", "m1", 53, 96),
    Mesh("m3", "e3", 27, 223),
    Mesh("e4", "f1", 188, 53),
    Mesh("f2", "g1", 30, 54),
)
EXELIGMOS = (Mesh("g2", "h1", 20, 60), Mesh("h2", "i1", 15, 60))


def check_gears(m3: int = 27) -> dict:
    """Compare tooth products to targets independently derived from dial periods."""
    train = tuple(replace(m, teeth_in=m3) if m.driver == "m3" else m for m in SAROS)
    saros = prod(m.ratio for m in train)
    step = prod(m.ratio for m in EXELIGMOS)
    months_per_year = Fraction(235, 19)
    checks = (
        ("saros_turns_per_year", saros, Fraction(4, 223) * months_per_year),
        ("exeligmos_per_saros_turn", step, Fraction(1, 3 * 4)),
        ("exeligmos_turns_per_year", saros * step, months_per_year / (3 * 223)),
        ("saros_turns_in_223_months", saros * 223 / months_per_year, 4),
        ("exeligmos_turns_in_669_months", saros * step * 669 / months_per_year, 1),
    )
    return {
        "source": "F06, Supplementary Notes 3, pp. 19-20",
        "status": "reconstructed",
        "hypothetical_m3": m3,
        "meshes": [f"{m.driver}/{m.driven}={m.teeth_in}/{m.teeth_out}" for m in train + EXELIGMOS],
        "checks": [
            {"id": label, "actual": str(value), "expected": str(target), "match": value == target}
            for label, value, target in checks
        ],
    }
