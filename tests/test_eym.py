import unittest

from antikythera.eym import (
    FREETH,
    Hypothesis,
    counts,
    generate,
    lunar_candidate,
    position,
    solar_prediction,
)
from antikythera.solver import SOLAR_BY_DISTANCE


class GeometryTests(unittest.TestCase):
    def test_closure_and_residues(self):
        rows = generate()
        self.assertEqual([r.number for r in rows], list(range(1, 224)))
        self.assertEqual(223 * 38, 19 * 446)
        self.assertEqual([rows[0].full.eyu, rows[0].new.eyu], [17, 36])
        self.assertEqual([rows[-1].full.eyu, rows[-1].new.eyu], [425, 444])
        self.assertEqual(sorted(m.full.eyu for m in rows), list(range(1, 446, 2)))
        self.assertEqual(sorted(m.new.eyu for m in rows), list(range(0, 446, 2)))
        for r, following in zip(rows, rows[1:] + rows[:1], strict=True):
            self.assertEqual((r.new.eyu - r.full.eyu) % 446, 19)
            self.assertEqual((following.full.eyu - r.full.eyu) % 446, 38)

    def test_every_position_against_neighboring_copies_of_both_nodes(self):
        # Independent distance oracle, using an unwrapped timeline.
        for model in (FREETH, Hypothesis(0), Hypothesis(445)):
            nodes = [
                (n + shift, label)
                for n, label in [(model.descending, "D"), (model.ascending, "A")]
                for shift in (-446, 0, 446)
            ]
            for time in range(446):
                t, label = min(nodes, key=lambda p: abs(time - p[0]))
                pos = position(time, full=False, model=model)
                self.assertEqual((pos.node, pos.offset), (label, time - t))
                self.assertEqual(pos, position(time - 446, full=False, model=model))
                self.assertEqual(pos.north, -position(time, full=True, model=model).north)
        self.assertEqual(position(445, full=False).offset, -67)

    def test_solar_inclusive_signed_boundaries_at_both_nodes(self):
        for node, direction in ((66, -1), (289, 1)):
            for north, expected in (
                (21, False),
                (20, True),
                (19, True),
                (0, True),
                (-6, True),
                (-7, True),
                (-8, False),
            ):
                with self.subTest(node=node, north=north):
                    p = position(node + direction * north, full=False)
                    self.assertEqual(p.north, north)
                    self.assertIs(solar_prediction(p), expected)

    def test_lunar_inclusive_boundaries_at_both_nodes(self):
        for node in (66, 289):
            for delta in (-21, -20, -19, 0, 19, 20, 21):
                p = position(node + delta, full=True)
                self.assertIs(lunar_candidate(p), abs(delta) <= 20)

    def test_invalid_parameter_values(self):
        for d in (-1, 446, 0.5, True):
            with self.assertRaises(ValueError):
                Hypothesis(descending=d)
        for south in (-1, 21, False):
            with self.assertRaises(ValueError):
                Hypothesis(south_limit=south)
        with self.assertRaises(ValueError):
            Hypothesis(suppress_second=1)


class CalendarTests(unittest.TestCase):
    def setUp(self):
        self.rows = generate()

    def test_published_counts_and_partition(self):
        self.assertEqual(
            counts(self.rows),
            {
                "months": 223,
                "glyphs": 51,
                "lunar": 38,
                "solar": 28,
                "both": 15,
                "lunar_candidates": 41,
                "suppressed": 3,
                "none": 172,
                "lunar_only": 23,
                "solar_only": 13,
            },
        )

    def test_every_month_against_explicit_intervals(self):
        for r in self.rows:
            f, n = r.full.eyu, r.new.eyu
            self.assertEqual(r.solar, 46 <= n <= 73 or 282 <= n <= 309)
            # A later full moon at +18, +19 or +20 loses to the preceding one.
            self.assertEqual(r.candidate, 46 <= f <= 86 or 269 <= f <= 309)
            self.assertEqual(r.lunar, 46 <= f <= 83 or 269 <= f <= 306)

    def test_consecutive_pairs_are_ordered_by_time_not_nearness(self):
        self.assertEqual([m.number for m in self.rows if m.suppressed], [38, 126, 173])
        for first, offsets in ((37, (-19, 19)), (125, (-20, 18)), (172, (-18, 20))):
            early, late = self.rows[first - 1 : first + 1]
            self.assertEqual((early.full.offset, late.full.offset), offsets)
            self.assertTrue(early.candidate and late.candidate)
            self.assertEqual((early.glyph, late.glyph), ("both", "none"))
        raw = generate(Hypothesis(suppress_second=False))
        self.assertEqual(counts(raw)["glyphs"], 54)
        self.assertEqual([m.lunar for m in raw], [m.candidate for m in self.rows])
        self.assertEqual([m.solar for m in raw], [m.solar for m in self.rows])

    def test_shifted_cycle_seam(self):
        rows = generate(Hypothesis(descending=444))
        self.assertEqual(rows[-1].glyph, "both")
        self.assertTrue(rows[0].suppressed)
        self.assertEqual(rows[0].full.offset, 19)
        self.assertEqual(counts(rows)["lunar"], 38)

    def test_figure_6b_and_solar_limits(self):
        m2, m13, m37, m207 = [self.rows[n - 1] for n in (2, 13, 37, 207)]
        self.assertEqual((m2.full.eyu, m2.full.north, m2.glyph), (55, -11, "lunar"))
        self.assertEqual((m13.new.eyu, m13.new.north, m13.glyph), (46, 20, "solar"))
        self.assertEqual((m37.new.eyu, m37.new.north, m37.glyph), (66, 0, "both"))
        self.assertEqual((m207.new.eyu, m207.new.north, m207.glyph), (282, -7, "solar"))

    def test_78_and_149(self):
        m78 = self.rows[77]
        self.assertEqual((m78.full.eyu, m78.new.eyu), (267, 286))
        self.assertEqual((m78.new.node, m78.new.north, m78.glyph), ("A", -3, "solar"))
        m149 = self.rows[148]
        self.assertEqual((m149.full.eyu, m149.new.eyu), (289, 308))
        self.assertEqual((m149.full.offset, m149.new.north, m149.glyph), (0, 19, "both"))

    def test_figure_7_month_order_and_distances(self):
        solar = sorted(((r.new.north, r.number) for r in self.rows if r.solar), reverse=True)
        self.assertEqual(solar, list(zip(range(20, -8, -1), SOLAR_BY_DISTANCE, strict=True)))

    def test_cyclic_lunar_spacing(self):
        lunar = [r.number for r in self.rows if r.lunar]
        gaps = [b - a for a, b in zip(lunar, lunar[1:] + [lunar[0] + 223], strict=True)]
        self.assertEqual(sorted(gaps), [5] * 5 + [6] * 33)
        short = [i for i, gap in enumerate(gaps) if gap == 5]
        groups = [b - a for a, b in zip(short, short[1:] + [short[0] + 38], strict=True)]
        target = [8, 7, 8, 7, 8]
        self.assertIn(groups, [target[i:] + target[:i] for i in range(5)])
