# 0093 — Matterstack's third test of the record-writing skill

Date: 2026-12-13. Status: accepted. Decided by: Ellad Tadmor. Answers Matterstack's test of `writing-matcore-records` in matcore 0.7.0 (0092). No change to the standard; changes the skill and two checks of the validator.

## Context
Matterstack repeated its test of both modes with the inputs of 0091 and 0092, and read the skill's seven files side by side. Neither agent wrote `Unknown` for a value the producer decides: every remaining error was a required value the agent left out and asked for. Matterstack reported seven gaps the test found and six contradictions between the files.

Each claim was checked against matcore 0.7.0, its bundled 0.12.0 schema, the skill as installed, and the validator on copies of the bundled examples:
- As a checksum algorithm, `SHA-256` gives the warning "'SHA-256' is not a listed term; perhaps 'SHA3-256'.", and `SHA256` gives nothing. The terms are SPDX's names, written without a hyphen. `vasp.md` and `quantum-espresso.md` write "SHA-256".
- A `provenance` entry with `event-type` and `date` only gives "'agent' is a required property". The skill's step 3 names only the event type.
- A record with `dataset-version` 2 and no Version update event validates with no finding, though the note on `dataset-version` makes each such event start a new version.
- `judgments.md` makes an upstream computation a computation of the record but does not say that its method section's required Properties then apply.
- SKILL.md has interview mode write `Unknown` only after the person says the information is unavailable, and also says that leaving a required string out is an error. `judgments.md` says to write `Unknown` in the strings an upstream producer cannot give, without asking.
- The skill does not say whether pipeline mode may produce a draft record before the owner's values are given.
- `minimal › computation › software › file` is repeatable, a list; `dft › … › pseudopotential-or-paw › file` is not. `lammps.md` does not say which.
- `vasp.md` writes the MD integrator "or Unknown", which pipeline mode forbids for the producer's own computations.
- SKILL.md says "A dimensionless value is a bare number, with no unit", while the tables give the number of steps, a generic parameter, "unit dimensionless". A generic parameter of type int or float requires a unit (0084), so the tables are right and the sentence is too broad. The validator does not accept both forms, as Matterstack reports: a generic parameter without its unit is an error.
- `judgments.md` says "Ask for all six" of six values, three of which the agent writes itself: `matcore › standard-version`, `matcore › creation-date`, and the labels.
- SKILL.md's first rule on units converts a value when Annex U lacks the code's unit; the next allows `x-gnu:` where the schema does not fix the Kind. For a stored quantity, e.g. forces in Ry/bohr, the two rules disagree.
- `judgments.md` writes a default "only when the input file shows that the default was used"; an input shows a default only by leaving the variable out, which the tables and `new-code.md` rule 4 treat as the default.
- Pipeline mode lists "method choices" among the configuration's values, while the tables read them from the run's input files.

## Decision
1. **Checksums.** The skill's examples write SPDX's names, e.g. `SHA256`, `MD5`, and say that `checksum` is a list. The validator, before looking for a near miss to an open term, compares terms with case, hyphens, underscores and spaces ignored, so that `SHA-256` is reported with "perhaps 'SHA256'".
2. **A Version update event** has `event-type`, `date` and `agent`, the agent being whoever fixed the version: in pipeline mode the emitter's owner. The skill's step 3 says so.
3. **The validator counts versions.** It warns when `matcore › dataset-version` differs from 1 plus the number of `provenance` entries whose `event-type` is "Version update". A warning, not an error, since `provenance` is optional.
4. **An upstream computation is a full computation of the record**: the required Properties of its method section apply, e.g. a potential's `pim › settings` with `model-type`, `bonding-type` and `particle-style`, written `Unknown` where its producer did not state them.
5. **In interview mode every `Unknown` waits for the person**, an upstream computation's included: the agent asks once. A required value left out while the person answers is expected in the draft; "leaving it out is an error" describes the finished record.
6. **A draft in pipeline mode.** The emitter may run in a draft mode that writes a separate file, e.g. `record.draft.json`, leaving out the owner's values so that the validator's errors list them. A draft is never ingested or published.
7. **`software › file` is a list**, one entry per file; `lammps.md` says so. The two `file` Properties keep the shapes the standard gives them.
8. **No table prescribes `Unknown`.** `vasp.md`'s row names the MD integrator the VASP Wiki states for each setting; where it states none, the row says that the integrator is asked of the person, or in pipeline mode given in the configuration.
9. **A dimensionless value**: a dimensionless Property of the standard is a bare number; a generic parameter's number always carries a unit, `dimensionless` when it has none.
10. **Who supplies the values that never accept `Unknown`.** The agent writes `matcore › standard-version`, `matcore › creation-date` and the labels; it asks the producer for `minimal › creation-date` and `matcore › dataset-version`.
11. **Settings are converted; stored data keep their unit.** A setting of fixed Kind whose unit Annex U lacks is converted into an Annex U unit, as `forc_conv_thr` is. An `included-quantity` describes data as stored, which the record cannot convert, so its unit is the stored one, through `x-gnu:` where Annex U lacks it, e.g. `x-gnu:rydberg/bohrradius`. SKILL.md and `new-code.md` rule 3 say so.
12. **Defaults**: a default is written when the input leaves the variable unset and the documentation of the version run states its value. Never guessed.
13. **The run's input files govern method choices.** The configuration holds only what no file gives: the dataset's id, title, description, record authors, creators and licence, and the upstream computations' marks.

## Consequences
- One pull request carries items 1-13: the skill's files with their tests, and the validator's two checks (items 1 and 3) with theirs. Released with the next version of `matcore`.
- No change to the standard; the bundled examples are reviewed for items 1, 3 and 9.
