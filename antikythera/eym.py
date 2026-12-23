"""Integer Eclipse Year Model. See PROGRAM/SOURCES.md, F14."""

from dataclasses import dataclass
from itertools import product

MONTHS = 223
MONTH = 38
YEAR = 446
FULL = 17
NEW = 36
LUNAR_LIMIT = 20
NORTH_LIMIT = 20


@dataclass(frozen=True)
class Hypothesis:
    """Vary the node pair, southern solar limit and lunar exclusion rule."""

    descending: int = 66
    south_limit: int = 7
    suppress_second: bool = True

    def __post_init__(self):
        if type(self.descending) is not int or not 0 <= self.descending < YEAR:
            raise ValueError("descending node must be an integer in 0..445")
        if type(self.south_limit) is not int or not 0 <= self.south_limit <= NORTH_LIMIT:
            raise ValueError("southern limit must be an integer in 0..20")
        if type(self.suppress_second) is not bool:
            raise ValueError("suppress_second must be boolean")

    @property
    def ascending(self) -> int:
        return (self.descending + YEAR // 2) % YEAR


FREETH = Hypothesis()


def hypotheses():
    """Finite sensitivity analysis, not a search through all possible models."""
    for args in product(range(YEAR), (7, 20), (True, False)):
        yield Hypothesis(*args)


@dataclass(frozen=True, slots=True)
class Position:
    eyu: int
    node: str
    offset: int  # Chronological displacement from the nearest node, positive after
    north: int  # EYu north (+), south (-), or at the node (0)


def position(eyu: int, *, full: bool, model: Hypothesis = FREETH) -> Position:
    """Use shortest circular displacement. Half the node spacing is nonintegral."""
    eyu %= YEAR
    half = YEAR // 2
    delta = (eyu - model.descending + half) % YEAR - half
    if abs(delta) <= half // 2:
        node = "D"
    else:
        node = "A"
        delta += half if delta < 0 else -half
    # At new moon the north side is before D or after A. Reverse at full moon.
    north = -delta if node == "D" else delta
    return Position(eyu, node, delta, -north if full else north)


def lunar_candidate(full: Position) -> bool:
    return abs(full.offset) <= LUNAR_LIMIT


def solar_prediction(new: Position, model: Hypothesis = FREETH) -> bool:
    return -model.south_limit <= new.north <= NORTH_LIMIT


@dataclass(frozen=True, slots=True)
class Month:
    number: int
    full: Position
    new: Position
    candidate: bool
    lunar: bool
    solar: bool

    @property
    def suppressed(self) -> bool:
        return self.candidate and not self.lunar

    @property
    def glyph(self) -> str:
        if self.lunar:
            return "both" if self.solar else "lunar"
        return "solar" if self.solar else "none"


def generate(model: Hypothesis = FREETH) -> tuple[Month, ...]:
    """Enumerate one repeating Saros. A 20-unit limit permits pairs, never triples."""
    rows = []
    # A shifted node can produce a pair spanning 223 -> 1.
    previous = lunar_candidate(position(FULL - MONTH, full=True, model=model))
    for number in range(1, MONTHS + 1):
        start = MONTH * (number - 1)
        full = position(start + FULL, full=True, model=model)
        new = position(start + NEW, full=False, model=model)
        candidate = lunar_candidate(full)
        lunar = candidate and not (model.suppress_second and previous)
        rows.append(Month(number, full, new, candidate, lunar, solar_prediction(new, model)))
        previous = candidate
    return tuple(rows)


def counts(rows: tuple[Month, ...]) -> dict[str, int]:
    lunar = sum(m.lunar for m in rows)
    solar = sum(m.solar for m in rows)
    both = sum(m.lunar and m.solar for m in rows)
    glyphs = lunar + solar - both
    return {
        "months": len(rows),
        "lunar_candidates": sum(m.candidate for m in rows),
        "suppressed": sum(m.suppressed for m in rows),
        "lunar": lunar,
        "solar": solar,
        "both": both,
        "lunar_only": lunar - both,
        "solar_only": solar - both,
        "glyphs": glyphs,
        "none": len(rows) - glyphs,
    }
