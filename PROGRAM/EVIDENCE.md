# Adding independent evidence

The unit of comparison is a single type of eclipse in a numbered Saros
cell. A damaged lunar sign can coexist with a securely read solar sign.
Omitting a cell makes no assertion about it.

## Before inspecting the new readings

1. Record the comparison to be made, the alignment of fragment cells to
   months, the rules for legibility, and the hypothesis and selection
   criteria. Save the current code and calibration fingerprints. For
   example, in the project root run the commands below.

   ```powershell
   Get-FileHash -Algorithm SHA256 -Path .\antikythera\*.py, .\data\calibration.json
   python -B -m antikythera analyze --report before-holdout.json
   ```

2. Establish why the readings are independent. A new edition of the same
   tracing or a new transcription of a model-generated table cannot by
   itself establish independence. Check what Freeth used in fitting the
   original model, including material beyond the four signs here. If the
   new material informed the settings, keep it in a separate calibration
   study. Document any selection prompted by differences between models.
3. Keep the original files and the separately prepared reading set with
   their provenance, damage descriptions, rights and version information.
   Never choose an ambiguous cell alignment by which model fits better.
   Put alternative alignments or editorial readings in separately labeled
   files and report each result.

## Create a reading set

Create a UTF-8 JSON file in the project, for example `data/independent.json`.
Use one source and edition per file. This empty template deliberately
provides zero observations. Replace the three descriptive fields with
actual provenance, then populate the array.

```json
{
  "role": "holdout",
  "source": "Source ID and edition",
  "reference": "Full citation and stable URL or archival reference",
  "basis": "Who recorded the readings, how they were isolated from fitting, and when",
  "readings": []
}
```

Use the structure of individual entries in
[calibration.json](../data/calibration.json), with new IDs and real
source-specific details. Each row has the following fields.

| Field | Meaning |
| --- | --- |
| `id` | Unique reading reference within this study. |
| `month` | Integer from 1 through 223 in the paper's numbering. |
| `kind` | `lunar` or `solar`. Record both separately if evidence supports both. |
| `locator` | Object and fragment ID, cell, edition, plate, image or line where the reading can be checked. |
| `note` | What was seen, damage or restoration, and how it maps to this month and type. |
| `status`, `value` | Use the table below. Values are JSON booleans or null. |
| `absence_basis` | Required for observed false only. Identify the preserved, readable space and why an absent sign could have been detected. |

| Status | Allowed value | Effect |
| --- | --- | --- |
| `observed` | `true` for a legible sign, `false` for an explicitly established absence | A disagreement is a counterexample to that hypothesis under this reading. |
| `uncertain` | `true`, `false` or `null` | Preserves a tentative or indeterminate reading. Skipped. |
| `reconstructed` | `true` or `false` | Preserves an inferred or restored value. Skipped. |
| `missing` | `null` only | No comparison. A boolean is rejected even if the model predicts no glyph. |

A break, a lost fragment, a cropped view, silence in a catalogue or a
visible sign of the other type never supplies an observed absence. The
baseline records the solar sign in 78. A separate lunar reading there
would require its own provenance. A test of the predicted solar sign
in 149 likewise needs evidence independent of that prediction.

## Run once against the chosen hypothesis

```powershell
python -B -m antikythera analyze --holdout data/independent.json --report independent-run.json
```

Add the previously fixed hypothesis flags if testing a variant.
`solve` has no holdout argument. The loader rejects malformed records,
duplicate keys or IDs, repeated month/type pairs, reuse of the exact
calibration source or reference, and overlap with an observed calibration
cell of the same type. It permits a genuinely new observation of a
previously reconstructed sign. The software cannot detect all source
aliases, certify legibility or establish historical independence.

Review `holdout` separately from `reproduction` and `calibration`.
The report records the SHA-256 of the exact input bytes, the provenance,
each prediction and each disposition. `compatible` means one or more
observed comparisons and no observed contradiction. `untested` means
there were none to score. Inspect the source and alignment for any
counterexample before revising a model. If tuning follows, that material
has become calibration for the next version.
