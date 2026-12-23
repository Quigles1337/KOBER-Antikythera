# KOBER–Antikythera

An offline falsification solver for a specific reconstruction of the eclipse
dials. It generates a complete Saros, checks the result against Tony Freeth's
[2014 Eclipse Year Model](https://pmc.ncbi.nlm.nih.gov/articles/PMC4116162/),
and compares predictions with explicitly sourced readings. It also checks
two reconstructed gear trains using exact fractions.

**The baseline reproduces 51 glyph-bearing months in 223.** Four published
signs are encoded as observations for calibration. No independent test set
is bundled. The independent verdict is **untested**.

The [follow-up study](followup/README.md) compares six frozen calendars
against seven published rechecks. Only D66 agrees with all seven in this
set. Earlier scholars already knew the relevant glyphs, so these rechecks
do not establish independent validation.

## Run locally

From the repository root in PowerShell, use Python 3.11. No packages,
installation, network access, or sibling project are required.

```powershell
python -B -m unittest discover -v
python -B -m antikythera analyze
python -B -m antikythera solve
python -B -m antikythera gears
python -B -m followup.freeze
python -B -m followup.compare
```

The saved [baseline report](analysis/baseline.json) includes parameters,
input hash, evidence decisions and gear fractions. The [223-month CSV](analysis/eym-223.csv)
is entirely computed. The [grid report](analysis/grid.json) covers the
bounded search. The [shifted-node report](analysis/shifted-64.json)
shows how the totals can agree while individual predictions disagree.
The test suite regenerates all four samples and checks their bytes.
Keep the input JSON and saved reports in their original LF line endings
because the evidence fingerprint uses the exact file bytes.

Use fresh file names to save another run. Export never overwrites an
existing file. The three `antikythera` commands and `followup.compare`
accept `--json` for JSON on stdout and `--report FILE` to save the same information.

```powershell
python -B -m antikythera analyze --csv cycle.csv --report run.json
python -B -m antikythera analyze --months 13 37 38 78 125 126 149 172 173 207
python -B -m antikythera solve --report comparison.json
python -B -m antikythera analyze --help
```

These alternative hypotheses deliberately return code 1. Inspect the
reported constraint, target and prediction for each failure.

```powershell
python -B -m antikythera analyze --descending 64
python -B -m antikythera analyze --descending 289
python -B -m antikythera analyze --solar-south 20
python -B -m antikythera analyze --keep-consecutive
python -B -m antikythera gears --m3 26
```

| Exit | Meaning |
| --- | --- |
| 0 | No applicable mismatch, or the search found at least one calibration fit. Check holdout coverage separately. |
| 1 | A paper target, observed reading or gear equality failed, or no grid member fit. The report identifies which. |
| 2 | Invalid input, unsupported option or file error. |

## Model and constraints

[Source notes](PROGRAM/SOURCES.md) map the equations and readings to the
article and figures, including two ambiguities in the text. For month
`m = 1..223`, compute full and new moon positions in eclipse-year units.

```text
start = 38 × (m − 1)
full  = (start + 17) mod 446
new   = (start + 36) mod 446
D = 66              A = (D + 223) mod 446 = 289
```

Use the nearest node on a circle. In the CSV, `offset` is positive after
that node and negative before it. At new moon the signed distance north
is `−offset` at D and `offset` at A. Reverse the signs at full moon.
Zero means at the node.

* **Lunar** candidates have absolute full-moon offset at most 20.
  Drop the later of two consecutive candidates. The cycle wraps at
  223 → 1. A run of three is impossible with these fixed widths.
  The later month loses even when closer. Months 125 and 126 are 20 and
  18 units from A respectively, and 125 wins.
* **Solar** predictions require `−7 ≤ new_north ≤ 20`. No lunar
  exclusion can remove a solar prediction. A month with both types
  occupies one glyph cell.

| Predicted result | Count |
| --- | ---: |
| Lunar candidates | 41 |
| Later candidates suppressed, months 38, 126, 173 | 3 |
| Lunar predictions | 38 |
| Solar predictions | 28 |
| Lunar only / solar only / both | 23 / 13 / 15 |
| Glyph-bearing / neither | 51 / 172 |

CSV flags use 1 for true and 0 for false. A computed `none` is a model
prediction. It says nothing about survival or legibility of the metal.

### What the comparisons mean

1. **Reproduction** checks three published totals, the four examples
   37, 38, 78 and 149, and all 28 predicted solar month/distance pairs
   read from Fig. 7. The 35 checks overlap. The ordered numbers in
   [solver.py](antikythera/solver.py) represent the published model.
   A null actual solar distance in a failed check means the alternative
   omitted that prediction.
2. **Calibration readings** come from [data/calibration.json](data/calibration.json).
   The observed positives are solar at 13, 78 and 137, and lunar at 137.
   These come from the same paper that set the parameters. Two
   reconstructed entries at 149 are displayed and skipped as observations.
   No negative observations, uncertain readings, or missing cells were
   added to fill out a dataset.
3. **Held-out readings** are supplied separately to `analyze` only.
   The program gives each observed disagreement an ID, month, type,
   expected value, prediction and locator. With zero observed comparisons
   the verdict is `untested`. Follow the [evidence guide](PROGRAM/EVIDENCE.md).

`solve` tries all 446 placements of D, with A opposite, southern limits
7 or 20, and lunar suppression on or off. All other parameters are
fixed. Of 1,784 cases, 223 reproduce the totals, 72 match the four
observed signs, and **six meet both requirements**. Only D = 66
also matches every published example and signed solar distance.

| Descending node in those six fits | Month 78 | Month 149 |
| --- | --- | --- |
| 56, 58, 60, 62, 64 | Both | Lunar only |
| 66 | Solar only | Both |

The positive solar reading at 78 does not separately establish a lunar
absence. The reconstruction at 149 cannot validate itself. The final
selection measures fidelity to the fitted model. See the
[claim and failure review](PROGRAM/CLAIMS.md).

### Reconstructed gears

The [gear code](antikythera/gears.py) uses the
[2006 supplementary gear analysis](https://www.antikythera-mechanism.gr/system/files/0608_Nature-Supplementary.pdf#page=19).
Take one input turn of shaft b per year and 235 mean synodic months in
19 years. Compare rotation **magnitudes** using `fractions.Fraction`.

| Output | Tooth product | Period target | Result |
| --- | --- | --- | --- |
| Saros turns per year | 64/38 × 53/96 × 27/223 × 188/53 × 30/54 | (4/223) × (235/19) | 940/4237 |
| Exeligmos turns per Saros pointer turn | 20/60 × 15/60 | 1/(3 × 4) | 1/12 |
| Exeligmos turns per year | Product of both trains | (235/19) / 669 | 235/12711 |

The ratios give four pointer turns over 223 mean months and one
Exeligmos turn over 669. Gear m3 is hypothetical. Exact arithmetic tests
the internal consistency of an ideal train, without measuring tooth
counts, rotation directions, wear, clearances or assembly feasibility.

## Scope

The solver covers eclipse **possibilities** on mean months. It does not
compute visibility, geographic paths, historical dates, glyph times, the
ZigZag Model or the entire mechanism. It cannot establish the maker's
algorithm or the historical use of these units. Enumeration here is a
finite software check. No claim of ancient uniqueness, formal proof or
blind validation follows.

## License and attribution

Copyright (c) 2026 Quigles1337. The [MIT License](LICENSE) applies to
the original project code and its accompanying original documentation.
Third-party material remains subject to its own terms. See
[source credits and reuse limits](THIRD_PARTY_NOTICES.md) for the
research inputs, derived records and applicable attribution.
