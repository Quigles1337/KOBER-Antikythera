# Source register

Consulted on 2026-12-23 UTC. Only small, attributed sets of facts and
computations are stored here. No paper, image, or third-party code is bundled.

## F14 · Eclipse predictions

Tony Freeth (sole author), [*Eclipse Prediction on the Ancient Greek
Astronomical Calculating Machine Known as the Antikythera Mechanism*](https://pmc.ncbi.nlm.nih.gov/articles/PMC4116162/),
PLOS ONE 9(7), e103275 (2014), [doi:10.1371/journal.pone.0103275](https://doi.org/10.1371/journal.pone.0103275).
The article states Creative Commons Attribution, © Tony Freeth 2014. The
transcription selections, signs in code and derived tables are ours.

* [Results, Glyph distribution and Fig. 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC4116162/#pone-0103275-g006).
  Count from the first crescent, starting month 1 at zero. Use the **mean**
  lunation of 38 eclipse-year units (EYu). One Saros spans
  223 × 38 = 19 × 446 = 8,474 EYu. Reduce each phase modulo 446
  after adding 17 for full moon or 36 for new moon to the month start.
  The paper fits the descending node at 66, the ascending at 289 and
  the cutoffs by trial and error. Full moon qualifies within 20 units
  on either side. At new moon allow 20 north and 7 south, inclusive.
  At the node the distance is zero. Fig. 6B puts new moon 46 in month
  13 north of D and full moon 55 in month 2 south of D. The phases
  have opposite latitude conventions. Solar windows in the fitted
  coordinates are [46, 73] at D and [282, 309] at A. The observed
  solar sign at 13 is taken from the bright cell in Fig. 6B and
  Freeth's use of that glyph to set the orientation.
* **Consecutive months.** The prose says to exclude a second lunar
  prediction but says “in the same month”. The formula gives only one
  full moon per month. I interpret this as keeping the first of two
  consecutive lunar candidates. Fig. 6A puts both marks in 37 and
  leaves 38 unmarked. A direct check is possible without a full
  transcription. Two full moons 38 apart can both pass only at offsets
  (−20,+18), (−19,+19), (−18,+20). These occur in months 125–126,
  37–38 and 172–173 respectively. The intervening new moons have
  offsets −1, 0, +1 and qualify in all three first months. In each
  pair, selecting the later lunar month would add a glyph-bearing
  month. The reported 51 glyphs with 38 lunar and 28 solar predictions
  require all 15 overlaps. This resolves the rule for this cycle,
  including the case where the second is closer. Other parameter
  settings use the same rule by assumption.
* [Fig. 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC4116162/#pone-0103275-g007).
  Read the solar month numbers **in order of decreasing signed distance**,
  from +20 to −7, including zero. This is a model check. Colors of the
  index letters do not certify the preservation of the eclipse symbols.
  The text in the index-group discussion describes odd new-moon residues.
  The stated formula and the figure give **even** new-moon residues.
  We follow those and use odd residues for full moons.
* [Fig. 4 and the worked example](https://pmc.ncbi.nlm.nih.gov/articles/PMC4116162/#pone-0103275-g004).
  From Fig. 4 only the red eclipse-type signs in the two labeled insets
  are used as observed readings, as reported by Freeth. The object is Athens National
  Archaeological Museum X 15087, lower back dial. These are readings of
  the published tracing, without first-hand examination or independent
  attribution of individual marks to fragments. The model's two symbols
  for 149 are from the comparison with the previous model in *Glyph
  distribution*. They remain reconstructed.

The main text and the article's figures were checked directly. No claim
is made to have checked the separate supplementary PDFs, transcribed
Table S2 or independently read the CT images.

## F06 · Reconstructed trains

T. Freeth et al., [*Decoding the ancient Greek astronomical calculator
known as the Antikythera Mechanism*](https://doi.org/10.1038/nature05357),
Nature 444, 587–591 (2006). See [Fig. 5 and its caption](https://www.antikythera-mechanism.gr/sites/default/files/amrp/documents/0608_Nature.pdf#page=11)
and [Supplementary Notes 3, The Gear Trains, pp. 19–20](https://www.antikythera-mechanism.gr/system/files/0608_Nature-Supplementary.pdf#page=19).
Use the gear pairs under *The Saros Gearing*, the annual b shaft, and
235 mean synodic months per 19 years. Fig. 5 identifies m3 as a
hypothetical addition on a broken shaft. The entire choice of tooth
counts and connections is treated as reconstructed. Only numerical
relationships and gear identifiers are used. No reuse license for
the figures is assumed.

## Design reference

The separate KOBER Linear A project was a read-only design reference
for conditional claims, reading-level provenance, reproducible checks
and separation of calibration from validation. This repository includes
no code or data from that project and runs independently.

See [third-party notices](../THIRD_PARTY_NOTICES.md) for source licenses,
attribution and the scope of the project's MIT license.
