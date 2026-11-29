# 0087 — Runs, access, Unknown and other points from a second assessment in use

Date: 2026-11-28. Status: accepted. Decided by: Ellad Tadmor.

## Context
Matterstack assessed MatCore 0.9.0 the way it had assessed 0.8.1 (0086): it rewrote its six records against the release, first without reading the answers of 0086, then with them. Its message:
- contests four answers (P1–P4);
- reports five new gaps (A15, A17–A20); it withdrew A16 (a population whose count is unknown) after reading 0086's answer to C1;
- asks five questions of interpretation (C11–C14, C16; C15 is P4).

Each point was checked against the v0.9.0 sources and decided one by one. Several were revised in review:
- P3: one design put the qualifier on each `conditions` entry instead of on each condition. It was declined because the per-condition qualifiers of 0035 are kept.
- A17: a top-level `quantity`, and then a top-level `dataset-field` naming its computation, were both declined. A field of a computation belongs inside it.
- P4, A18: the names were chosen in review: `handling-restriction` and `predicted-quantity`.

## Decision
**Answers written into the standard**

1. **Notes for 0086's answers** (P1). Answers given in a decision record are not published, so 0086 item 16's answers become notes:
   - **matcore › dataset-version** (C1): a version is an immutable snapshot; rows appended after it belong to the next version.
   - **computation** (C2, C4), beside 0077's note:
     - calculations whose settings follow one rule are one computation, the rule given in the method's settings or `comment`;
     - runs that differ only in the output requested are one computation, each output an `included-quantity` entry;
     - runs that differ only in imposed values are one computation (item 2).
   - **task "Property calculation"** (C3): a computation of any method whose goal is a property has this task.
   - **input role "Source data"** (C6): an example, Wannier functions obtained from a DFT computation.
   - **conditions** (C7): a value used only in post-processing, e.g. a temperature for transport coefficients, is a parameter of that procedure, not a condition.

   C9 stays unanswered: how MatCore ids are assigned is undecided (0084).

**Minimal metadata**

2. **Runs** (P3; amends 0035 and reverses 0086 item 16's "one computation per temperature").
   - `computation › conditions` becomes repeatable, one entry per run. Its note replaces its last sentence with: "Give one entry for each run. A computation groups several runs only when they differ in imposed values alone, e.g. one molecular dynamics simulation at several temperatures; each run's values are then stored in the dataset and listed as `included-quantity` entries. Within an entry, a condition that varies during the run is given as several entries, each with a qualifier; the description explains how it varies."
   - Each repeatable condition keeps its entries with a `qualifier` and gains the note: "Give one entry without a qualifier when the value holds throughout the run. When it varies, give one entry for each qualifier that applies, each at most once, e.g. Initial and Final for a ramp, Minimum and Maximum for a range, Average for a mean. Initial values of different conditions are all taken at the start of the run and Final values at the end, so together they describe the starting and ending states; each condition's Minimum and Maximum are its own lowest and highest values, which need not occur at the same time as another condition's."
   - `chemical-potential`'s note begins "Give one entry for each species when the value holds throughout the run".
   - The `qualifier` note keeps its definitions, with "the simulation" read as "the run".
3. **`computation › quantity`** (0086 item 1) is renamed **`included-quantity`** (A17). Its description: "A quantity the dataset includes for the configurations of this computation: a result, e.g. an energy; a property of a configuration, e.g. its number of atoms; or a setting stored with each result, e.g. the number of k-points." (C16)
4. **`included-quantity › per`** gains the term "Structure": one value for each structure, obtained from many of its configurations, e.g. a gamma surface or a thermal conductivity (A19).
5. **`access`** (P4; amends 0086 item 6).
   - `right` is an enum of four MatCore terms, each mapped in its note to its COAR Access Rights 1.1 term and URI:
     - "open": Data can be freely obtained by anyone reading the record (COAR open access);
     - "embargoed": Data is currently withheld from download but will automatically become open on a specified date (useful for materials datasets tied to pending publications or patents) (COAR embargoed access);
     - "restricted": Data is hosted/obtainable, but only by authorized groups (e.g., internal organization staff, consortium partners, or approved requesters) (COAR restricted access);
     - "metadata-only": Only the descriptive record is available; the underlying dataset cannot be obtained through the system at all (COAR metadata only access).
   - `access` gains an optional, repeatable **`handling-restriction`**: a legal or regulatory control on who may handle the data and how. Members:
     - `regime*`, open terms:
       - "ITAR": United States International Traffic in Arms Regulations (22 CFR chapter I, subchapter M);
       - "EAR": United States Export Administration Regulations (15 CFR chapter VII, subchapter C);
       - "CUI": United States Controlled Unclassified Information (32 CFR part 2002);
       - "EU dual-use": Regulation (EU) 2021/821;
     - `designation`: the regime's own label, e.g. a US Munitions List category (USML Category XIII), an export control classification number, EAR99 or a CUI category;
     - `description`: what the restriction requires, e.g. US persons only.

     Its note says:
     - give one entry for each regime;
     - an entry is informative and does not replace the marking the regime requires;
     - the record itself may be subject to the same control;
     - regimes protecting personal, health or financial data are outside its scope.

     No Annex: no single source lists these markings across jurisdictions.
6. **`Unknown`** (P2, C11, C12; amends 0086 item 8). §1.3's bullet reads:
   - `Unknown` is given when the information for a required string Property is not available to the record's author; it is not guessed;
   - the author fills in what the data's producers can supply before the record is published, so that `Unknown` remains only for what was not recorded;
   - a Property that a note asks for in a given case, e.g. "Give it when `type` is GW", counts as required in that case;
   - an optional Property whose information is missing is omitted, and a number has no such form.

   `Unknown` is a valid formula: `scripts/check_formula.py` accepts it as a whole formula, and `formula`'s note says so. A partly known value is written in prose; `Unknown` stands for the whole value.
7. **Container image** (A20): the definition gains "When only the tag was kept, give the image with its tag as its name, e.g. ghcr.io/org/image:2026-10-16, and omit the version."

**pim and ml**

8. **pim `settings › predicted-quantity`** (A18), optional, repeatable string after `model-type`: "A quantity the model gives for a configuration." Examples: Energy, Forces, Stress, Charges, Polarization, Born effective charges, Polarizability. Note: "Give one entry for each quantity, energy and forces included."
9. **pim `training`'s note** (C13): "Give it for a computation whose task is Training. The PIM computation that evaluates the trained model names this one in `input` with the role Parameters, and computations using its energies and forces name that evaluation as Interaction model; a model trained elsewhere is given as software." This follows 0046 item 8: an MD computation names a PIM evaluation, never a training computation.
10. **`training-data › source`'s note**, in ml and in pim's copy (C14): "For training data produced by a computation of the record, omit `source`: the training computation names that computation in minimal `computation › input` with the role Training data. The other members still describe the data as used."

**The JSON Schema**

11. The generated JSON Schema enforces the rules that the notes state (A15, P3):
    - a `structure` gives exactly one of `material-component` and `population`;
    - an `input` gives at least one of `computation-label` and `dataset` (both together name a computation in that dataset's record);
    - a `k-point-mesh` never gives both `number-of-points` and `rule` (neither is allowed: an Irregular mesh has no divisions);
    - an optional string Property never holds `Unknown`, unless a note asks for it in a given case (item 6). The generator finds these by a note beginning "Give it when" or "Give it for", and a test lists them;
    - within each condition, each listed qualifier occurs at most once, and an entry without a qualifier stands alone.

**Answers without a change to the standard**

12. **A17** is declined.
    - A stored field with a scientific meaning belongs in the computation it describes: a structure's source in the computation that took it, a training split in the training computation, explained by `training-data › dataset-split`.
    - Database keys, such as a row id or an insertion time, go in an `x-` member or in prose.
    - A split shipped for users, with no training computation in the record, is described in the dataset `description`.

## Consequences
- Pull requests:
  - minimal (items 1–7);
  - pim and ml (items 8–10);
  - the JSON Schema (item 11).
- Breaks 0.9.0 records that:
  - give `conditions` (now a list);
  - use `quantity` (renamed);
  - give `access › right` (new terms).

  Every other change is a new optional Property, a new term or a note. The release is 0.10.0.
- The reply to Matterstack gives one entry per point, with four findings on its records:
  - record 2's `label-extraction` stays a DP computation, since the cell dipole and the polarizability are new values;
  - record 5's "bulk reference" parameter repeats an input link;
  - record 6's frame sampling goes in `selection`;
  - record 1's 2π convention is `Unknown` (item 6).
- PROPOSED, NOT DECIDED: the same JSON Schema qualifier rules for the other qualified values (`fraction`, `population › number-of-elements`, `number-of-sites`).

## Amendment (2026-11-29, before the minimal pull request)
Matterstack accepted 0087 apart from two points, which are decided as follows:
1. **A `conditions` entry is a distinct set of imposed values, not a run** (item 2). Read literally, "one entry for each run" lists every run, so a computation over many structures repeats the same values once per structure, and the record grows with the dataset (§1.2). The entries exist to keep values that go together paired; identical runs add nothing to that. The note on `conditions` replaces item 2's first two sentences with: "Give one entry for each distinct set of imposed values used in the computation; runs with the same values, e.g. the same settings applied to many structures, share one entry. A computation groups runs with different imposed values only when they differ in nothing else, e.g. one molecular dynamics simulation at several temperatures; each run's values are then stored in the dataset and listed as `included-quantity` entries, so that each result can be matched to its entry." The rest of item 2 stands.
2. **A stored field belongs to the computation that produced its value** (item 12). Item 12's "a structure's source in the computation that took it" becomes "a structure's source in the computation that produced it": the address of a generated structure in a generator's output (file and position) is listed as an `included-quantity` of the generating computation. A computation that takes the structure reaches it through its `input` link and, in the dataset, through the row; a key repeated in another table to join on is a database key (item 12). No note of the standard names this case.
