# Conditional findings and failure review

Run on 2026-12-23 UTC using Python 3.11.9. The code is deterministic
and uses no random seed. [Sources](SOURCES.md) identify F14 and F06.
Each reading set is fingerprinted in its report. All paths below are
relative to this project.

## C1 · Reproduction of F14 — supported within scope

The [baseline](../analysis/baseline.json) matches 35 model checks. Its
[complete prediction table](../analysis/eym-223.csv) has 38 lunar and
28 solar predictions, including 15 double months. Inclusion–exclusion
gives 38 + 28 − 15 = 51 glyphs. Of 41 initial full-moon candidates,
months 38, 126 and 173 are the later members of adjacent pairs.

| Month | Full / new EYu | Offsets from nearest node, full / new | Result |
| ---: | --- | --- | --- |
| 13 | 27 / 46 | D −39 / D −20 | Solar at the north boundary |
| 37 | 47 / 66 | D −19 / D 0 | Both, followed by suppressed lunar 38 |
| 78 | 267 / 286 | A −22 / A −3 | Solar only |
| 125 | 269 / 288 | A −20 / A −1 | Both, despite a closer full moon in 126 |
| 149 | 289 / 308 | A 0 / A +19 | Both, including the solar prediction added by EYM |
| 172 | 271 / 290 | A −18 / A +1 | Both, followed by suppressed lunar 173 |
| 207 | 263 / 282 | A −26 / A −7 | Solar at the south boundary |

For example, month 78 starts at 77 × 38 = 2,926. The two phases
reduce modulo 446 to 267 and 286. Full moon misses the symmetric
window by 2. New moon lies 3 units south of A. Month 149 starts at
148 × 38 = 5,624. Full moon is exactly at A, and new moon is 19 units
north. Both pass. Neither calculation establishes what metal survives.

## C2 · Distinguishability — limited by calibration

The [grid](../analysis/grid.json) evaluates 1,784 hypotheses and 223
months each. There are 223 matching the three counts, 72 compatible with
the four positive type readings, and six in the intersection. Requiring
all the published model outputs selects the published parameterization
in this grid. Matching those fitted outputs is an implementation check.
No independent evidence was used.

| Change to baseline | What failed | What survived |
| --- | --- | --- |
| [D = 64, A = 287](../analysis/shifted-64.json) | Month 78 gains a lunar prediction. Month 149 loses its solar prediction. All 28 signed solar checks fail, including omitted predictions. | All three counts and all four observed signs. |
| Keep consecutive candidates | 41 lunar predictions and 54 glyph months. Fig. 6A's month 38 disagrees. | All 28 solar predictions and the four observed signs. |
| Solar south = 20 | 41 solar predictions and 57 glyph months. | All four observed signs. Positive-only readings have limited power against overprediction. |
| Swap D and A | 50 glyph months. Solar 13 and 137 are predicted absent despite their reported signs. | The two individual type totals, 38 and 28. |

The first three alternatives fail reproduction without contradicting
the four observed signs. The swapped model also conflicts with observed
calibration entries F14-013-S and F14-137-S. These are in-sample
counterexamples. Detectability beyond this grid is unknown.

## C3 · Gear consistency — conditional on F06

All five [gear equalities](../analysis/baseline.json) hold exactly with
27 teeth on m3. Substituting 26 teeth scales each annual rate by 26/27.
The Saros pointer then makes 104/27 turns in 223 months and the Exeligmos
pointer makes 26/27 turns in 669. The downstream reduction remains 1/12.
This isolates why a reduction check alone cannot test the upstream train.

## C4 · Independent validation — untested

The four scored signs are from three cells. Neither the reconstruction
of 149 nor synthetic test fixtures contribute observations. Independent
data would require a separately justified [reading set](EVIDENCE.md).
The results support no statistical confidence level, formal proof or
claim that ancient makers used this particular model.
