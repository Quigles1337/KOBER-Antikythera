# Six frozen Saros calendars against published readings

**Independent validation remains untested for all six.** At seven positions
where the forecasts differ, a later edition reports legible eclipse signs
on already studied material. D66 agrees with all seven. Each other candidate
omits the lunar sign at 79 and the solar sign at 178. Either sign alone
distinguishes D66 in this set. Both were published by 2008.

## Reproduce the comparison

Run from the project root with Python 3.11.9. All commands work offline.
The original solver, observations, predictions and reports are unchanged.

~~~powershell
python -B -m followup.freeze
python -B -m followup.compare
python -B -m followup.compare --json
python -B -m antikythera analyze
python -B -m antikythera solve
python -B -m unittest discover -v
~~~

[Results](results.json) join every registered reading to all six forecasts
and identify the conflicting candidates. Each candidate also has the list
of counterexample IDs for each comparison. Use
`python -B -m followup.compare --report another-run.json` to save a new
copy. Existing outputs are protected. Exit 0 means the comparison ran,
including when a candidate has conflicts. Invalid inputs, changed frozen
files or file errors give exit 2.

## What was frozen

On **2026-12-23 at 03:50:06 UTC**, before this search, the
[protocol](PROTOCOL.md), baseline inputs, code, tests, reports and six
complete 223-month forecasts were recorded in a [manifest](frozen/manifest.json).
Its SHA-256 was recorded before the search and is checked by
[compare.py](compare.py) before the file checks.

~~~text
5289f9d26c1922fd69f851089bbf026ab944d49424b5752fabb15f662ed7e2a1
~~~

This is a local record of the order of work. There is no external
timestamp authority. Preserve the original bytes, including LF endings.

The public tree retains the original manifest and all six calendars.
Of the 32 files it lists, **27 match the original bytes**. Five have
separate [publication fingerprints](publication.py). The root README
and source notes omit workstation paths and add attribution links,
`.gitattributes` keeps LF on checkout, `.gitignore` protects local
files, and `freeze.py` verifies the two sets of fingerprints. These
five versions were prepared after the study. The verifier checks all
32 paths and rejects any other change. The source records, model code,
protocol, test fixtures and numerical results keep their original hashes.

The comparison reads the six CSVs directly without rerunning the search.
[Tests](../tests/test_followup.py) separately regenerate all 1,338 rows
and check the complete [list of differences](frozen/splits.csv). The
60 differing questions concern 37 cells, with 20 questions each about a
lunar sign, a solar sign or any glyph. The three questions can overlap.

The [baseline grid](../analysis/grid.json) selected six out of 1,784 by
three aggregate counts and four observed signs. Each has A = D + 223,
solar limits 20 north and 7 south, lunar limit 20 and second-month
suppression. D denotes the descending node in eclipse-year units.
We already knew the published model and the results for months 78 and
149. The freeze prevents later parameter changes from affecting these
forecasts. It cannot make the original evidence blind.

## Counterexample review

L means a lunar sigma on line 1. S means a solar eta on line 2 in
these double glyphs. Each listed sign is reported present in the
[2019 edition](https://link.springer.com/article/10.1007/s00407-019-00229-9#Sec6)
and predicted absent by the candidate in that row. The last column
excludes 184, the one sign with stronger photographic support in that
edition. It is a sensitivity check on the same evidence.

| Forecast | Omitted signs | Conflicts / 7 | Without 184 |
| --- | --- | ---: | ---: |
| [D56](frozen/D56.csv) | 26 L, 79 L, 114 L, 120 L, 131 S, 178 S, 184 S | 7 | 6/6 |
| [D58](frozen/D58.csv) | 79 L, 120 L, 131 S, 178 S | 4 | 4/6 |
| [D60](frozen/D60.csv) | 79 L, 120 L, 131 S, 178 S | 4 | 4/6 |
| [D62](frozen/D62.csv) | 79 L, 131 S, 178 S | 3 | 3/6 |
| [D64](frozen/D64.csv) | 79 L, 178 S | 2 | 2/6 |
| [D66](frozen/D66.csv) | None | 0 | 0/6 |

Two calculations explain the closest alternative.

* **79, Fragment F.** With D64 the full moons of 78 and 79 are 20 and
  18 units from A. Both qualify, so the second is suppressed. With D66
  the distances are 22 and 16. Only 79 qualifies. The positive sigma
  at 79 tests that difference without assuming a missing sigma at 78.
* **178, Fragment A.** The new moon is at 72 units. With D64 this is
  8 units south, one beyond the solar limit. With D66 it is 6 south.
  D64 gives lunar alone and D66 gives both. The second-line eta tests
  the extra solar prediction directly.

No admitted positive separates D58 from D60. Their type predictions
differ only for solar signs at 8, 19, 37 and 48 and lunar signs at
72, 73, 160 and 161. No negative observation was accepted. Positive
signs alone cannot reject a model merely for predicting additional
signs. These are conditional checks of a finite set, with no statistical
significance, historical uniqueness or proof claim.

## Source and preservation audit

Sources checked 2026-12-23 UTC. The object is the lower back dial of
Athens National Archaeological Museum X 15087. This is a review of
published readings. I did not examine the bronze, process raw scans or
independently transcribe the underlying photographs. The data record
selected sign-level facts and my screening decisions. No facsimile,
complete inscription or full surviving-glyph inventory is bundled.

1. **F08** — Freeth, Jones, Steele and Bitsakis,
   [Nature 454, 614–617 (2008)](https://doi.org/10.1038/nature07130).
   [Supplementary Notes 4, Fig. 16, pp. 27–28](https://www.nature.com/nature/journal/v454/n7204/extref/nature07130-s1.pdf#page=27)
   already lists lunar 26, 79, 114 and 120 and doubles 131, 178 and
   184. Section 4.3 uses 79 to constrain lunar spacing. A type in that
   inventory does not guarantee every letter survived. See 184 below.
2. **F14** — Tony Freeth,
   [Glyph distribution and Fig. 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC4116162/#pone-0103275-g006)
   describe tuning the limits to the data. The four signs in the
   [local calibration set](../data/calibration.json) are only a sample.
   The earlier inventory and the 2019 apparatus provide evidence of prior
   availability. There is no complete ledger of which particular marks
   entered each fitting step here. The separate 2014 supplementary
   PDFs, including Table S2, were not independently audited.
3. **IAM16** — Anastasiou, Bitsakis, Jones, Steele and Zafeiropoulou,
   [The Back Dial and Back Plate Inscriptions, Almagest 7 (2016)](https://doi.org/10.1484/J.ALMAGEST.5.110735).
   See [the repository text](https://archive.nyu.edu/bitstream/2451/71597/9/IAM%206%20anastasiou-et-al-2016-the-back-dial-and-back-plate-inscriptions.pdf#page=21),
   §4.4 pp. 158–162 for fragment assignments and imaging, §4.7
   pp. 181–183 for 8, 61 and 149. The history on pp. 154–155,
   especially note 34, describes a 2012 draft and prior communication of
   related results to Freeth. The repository's live viewer was unavailable
   during review. Its indexed paper text supplied these details.
4. **IJ19** — Paul Iversen and Alexander Jones,
   [The Back Plate Inscription and eclipse scheme of the Antikythera Mechanism revisited (2019)](https://link.springer.com/article/10.1007/s00407-019-00229-9),
   Archive for History of Exact Sciences 73, 469–511.
   Compare [Fig. 1](https://link.springer.com/article/10.1007/s00407-019-00229-9/figures/1),
   [§2.4](https://link.springer.com/article/10.1007/s00407-019-00229-9#Sec6)
   and the [critical apparatus, §2.5](https://link.springer.com/article/10.1007/s00407-019-00229-9#Sec7).
   Use the qualification on the actual sign in preference to a summary
   in [Table 1](https://link.springer.com/article/10.1007/s00407-019-00229-9/tables/2).
   Iversen led the edition. Jones also coauthored F08 and IAM16. The
   acknowledgments identify shared research-project CT and surface
   imaging and additional Fragment A photographs by Niels Bos. These
   publications do not represent independent samples of the object.
   The [July 2019 correction](https://link.springer.com/content/pdf/10.1007/s00407-019-00234-y.pdf#page=1)
   concerns mean lunar latitudes in Tables 2 and 4. This comparison
   uses the type readings in §2, independently of those numbers.

The comparison uses the matching printed cell labels of F08, F14, IAM16
and IJ19. IAM16 note 31 explains the older spiral origin. For example,
IJ19 explicitly maps the 2006 cells 107 and 206 to 79 and 178.
No general shift was fitted. CT means X-ray computed tomography. PTM
means polynomial texture mapping, a form of surface imaging.

| Cell and sign | Location and imaging in IAM16 | Preservation and dependence |
| --- | --- | --- |
| 26 L | F, CT | The doubtful eta is the index, separate from the initial sigma. |
| 79 L | F, CT | The initial sigma persists across editions that differ on the hour. |
| 114 L | E, CT | The numeral and index were clarified later. The sigma was known. |
| 120 L | A, CT | The hour remains uncertain. The initial sigma is clear. |
| 131 S | F, CT | Read the line 2 eta separately from the night abbreviation and the barred index. |
| 178 S | A, PTM | The apparatus traces this eta back to Price and Stamires, 1974. |
| 184 S | A, PTM | The sign was restored in F08 and F14 and dotted in IAM16. IJ19 reports the eta clear in photographs. Only that later report is scored. The damaged corner is on the index sigma. |

The [register](readings.json) counts each secure sign once. Its six
`known` signs and one `strengthened` sign are rechecks. The latter
has a pre-existing double classification and no established isolation of
the photographic evidence from earlier work. The clearer reading adds
one conflict for D56. It does not change the conclusion.

## What did not enter the recheck

The review matched the [frozen differences](frozen/splits.csv) against
IJ19's edition, apparatus and table, checked earlier inventories, then
looked for additional imaging or independent readings. The register includes
representative exclusions with their forecasts so that disagreements
in either direction are visible. Excluded rows have `conflicts: null`.
This means unscored. An empty conflict list means an actual comparison
found none.

| Cell(s) | Decision and evidence |
| --- | --- |
| **61** | Separate context, outside the 37 differing cells. IAM16 p. 161 already reports the initial sigma on Fragment E. IJ19 describes its surviving left half. F14 Fig. 6A shows a reconstruction. IAM16's draft history leaves it unresolved whether that particular trace was available before the fit. The disclosure of related exchanges does not establish that this trace was shared. All six predict a lunar sign. |
| **8** | The separating question is solar. F08 p. 28 had a possible trace. IAM16 describes blurry Fragment A CT volume A6 and an unresolved type. IJ19 prints a dotted eta and describes faint strokes. Its summary table alone is insufficient. A secure eta would contradict D56 and D58. |
| **25, 72, 78, 119** | The separating question is lunar. The editions give solar readings. Even a reported space after eta in 25 or 78 does not by itself document the full area relevant to excluding a lunar sign. No complementary negatives were scored. |
| **73** | IJ19 §2.5 describes a misplaced join on Fragment A, a possible cell boundary and no secure letters. There is no localized glyph trace to score even as presence of any type. |
| **113, 189** | Table 1 indicates no eclipses in 113. [IJ19 §4.1](https://link.springer.com/article/10.1007/s00407-019-00229-9#Sec13) specifically describes 189 as surviving and vacant. I could not verify coverage and legibility of the relevant surface to the protocol's standard or establish isolation from the fit. Accepting the reported vacancy in 189 would conflict with solar predictions D56 through D64. That conditional comparison is excluded from the counts. |
| **149** | [IJ19 §3.3, point 5](https://link.springer.com/article/10.1007/s00407-019-00229-9#Sec11) and IAM16 n. 90 identify a lost cell. A proposed solar sign, even if several models agree, supplies no observation. |
| **207, 208, 213, 214** | IJ19 §4.1 argues from index letters, spacing and lunar latitudes. Its proposed lunar placement in 213 conflicts with D66's placement at 214. The 49-glyph reconstruction also differs from the 51 in all six calendars. Neither a model total nor the inferred placements were scored as direct readings. |
| **1, 19, 31, 32, 37, 48, 55, 66, 84, 95, 102, 142, 160, 161, 166, 167, 195** | No qualifying direct observation on the differing question identified in the reviewed material. The register makes no assertion about survival in these cells. |

This accounts for the 37 differing cells when combined with the seven
rechecks. It is a targeted search. Other material may exist.

* The [2018 improved CT study, Fig. 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC6226198/)
  addresses the times in 13 and 125. Neither cell separates these
  calendars.
* [Freeth's 2019 discussion of 149](https://www.nature.com/articles/s41599-018-0210-9#Sec8)
  concerns continuity of the proposed scheme. It supplies no surviving
  type mark in that cell.
* [Voulgaris, Mouratidis and Vossinakis, preprint v3 (2025)](https://arxiv.org/abs/2412.07023v3)
  distinguish inherited readings from computed events. Their comparison
  on [p. 14](https://arxiv.org/pdf/2412.07023v3#page=14) relies on
  previous editions and uses different numbering. Simulated events
  were excluded.

## What could change validation

An eligible observation needs a documented reading, preservation and
cell assignment independent of the forecasts. It also needs positive
evidence of separation from the 2014 fit and this candidate selection.
A securely mapped new fragment with a dated discovery record and a blind
reading would be a useful example. The same type in a source published
later can still repeat old information. A negative needs a demonstrably
intact and legible area where the sign could have been detected.

For a future study record the source, image identifier, dating, alignment,
condition and isolation rationale before comparing. Follow the
[baseline schema](../PROGRAM/EVIDENCE.md) in a separate file, then run
`python -B -m followup.compare --holdout new-study.json --report new-result.json`.
Keep this register, snapshot and output intact. There is no holdout file
in this study. The optional input accepts lunar and solar readings.
An untyped positive needs a separately reviewed extension for the frozen
`any` question. The code rejects overlap with original observed calibration
pairs, previously screened pairs in the register and certain exact source
identifiers. It cannot identify all aliases, authenticate photographs
or certify historical independence. Reopening an excluded cell requires
a separately versioned review. Synthetic test inputs are temporary and
are never part of the saved comparison.

For source credits and reuse limits see the
[third-party notices](../THIRD_PARTY_NOTICES.md).
