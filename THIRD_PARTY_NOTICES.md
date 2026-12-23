# Source credits and reuse limits

The [MIT License](LICENSE), copyright (c) 2026 Quigles1337, covers the
original software, tests and accompanying original documentation of this
project. It grants no rights in third-party material. The authors and
publishers of the research below retain their respective rights. Citing
a source does not imply endorsement.

No third-party packages, source code, papers, facsimiles, scans, photographs,
publisher illustrations or complete inscription editions are distributed
here. The CLI uses the Python standard library. The separate KOBER Linear A
project served as a design reference only.

## Research inputs

**F14 — Tony Freeth (2014).** [Eclipse Prediction on the Ancient Greek
Astronomical Calculating Machine Known as the Antikythera Mechanism](https://doi.org/10.1371/journal.pone.0103275),
PLOS ONE 9(7), e103275. © 2014 Tony Freeth. The
[article's copyright notice](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0103275)
links to [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
We implemented the published rules, selected and annotated calibration
signs and examples, and converted the numerical order in Fig. 7 into
the month sequence in [solver.py](antikythera/solver.py). The
[calibration records](data/calibration.json) and reports distinguish
observed signs from reconstructed entries. The article's figures are
not included.

**IJ19 — Paul Iversen and Alexander Jones (2019).**
[The Back Plate Inscription and eclipse scheme of the Antikythera
Mechanism revisited](https://doi.org/10.1007/s00407-019-00229-9),
Archive for History of Exact Sciences 73, 469–511. © The Authors 2019.
The [publisher's rights notice](https://link.springer.com/article/10.1007/s00407-019-00229-9#rightslink)
specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
We selected individual sign readings from §§2.4–2.5, converted them to
typed observations, summarized qualifications in our own words and
compared them against frozen predictions. See the
[review register](followup/readings.json), [results](followup/results.json)
and [discussion of the correction](followup/README.md).

Where these files contain material covered by CC BY 4.0, its source
license continues to apply. Retain the applicable credits, license link
and indications of changes when sharing that material. Check individual
credit lines before reusing illustrations or other separately credited
content from the publications.

**F06 — T. Freeth et al. (2006).**
[Decoding the ancient Greek astronomical calculator known as the
Antikythera Mechanism](https://doi.org/10.1038/nature05357), Nature 444,
587–591. [gears.py](antikythera/gears.py) uses gear identifiers and
tooth counts from the reconstruction in the supplementary notes and
calculates the ratios independently. No license to reproduce the
publication or diagrams is assumed.

**F08 — Tony Freeth, Alexander Jones, John M. Steele and Yanis Bitsakis
(2008).** [Calendars with Olympiad display and eclipse prediction on
the Antikythera Mechanism](https://doi.org/10.1038/nature07130), Nature
454, 614–617. We used cell classifications and fragment identifiers
to check earlier availability of readings. The [supplementary copyright
notice](https://antikythera-mechanism.gr/system/files/0802_nature-supplementary.pdf#page=42)
reserves illustration rights to the Antikythera Mechanism Research Project
and specifies written permission for publication of those illustrations.
None are reproduced here.

**IAM16 — M. Anastasiou, Y. Bitsakis, A. Jones, J. M. Steele and
M. Zafeiropoulou (2016).** [The Back Dial and Back Plate
Inscriptions](https://doi.org/10.1484/J.ALMAGEST.5.110735), Almagest
7(1), 138–215. We used reported fragment assignments, imaging methods,
the history of the readings and observations about preservation. The
edition, translations and plates are excluded. No redistribution license
for those materials is assumed.

## Reproducibility files

The files in [analysis/](analysis/), the [six calendars and split
list](followup/frozen/), and the [comparison report](followup/results.json)
are generated locally. They are kept as regression fixtures and a record
of the hypotheses fixed before the evidence search. Some reports repeat
source-derived fields. The same attribution and limits follow those
fields wherever they appear. The MIT notice does not relicense the
underlying scholarship or supply a separate license for third-party data.

See the [source register](PROGRAM/SOURCES.md) and the
[follow-up review](followup/README.md) for locators, other works
consulted, uncertainties and excluded evidence.
