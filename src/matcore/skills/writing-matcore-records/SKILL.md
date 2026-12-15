---
name: writing-matcore-records
description: Write or check a MatCore metadata record for a computational materials science dataset (DFT, MBPT, interatomic models, MD and other particle simulations, phase field, ML). Use when emitting a record from a pipeline, or when helping a person describe a dataset from its input files, e.g. VASP, Quantum ESPRESSO or LAMMPS inputs.
license: Apache-2.0
metadata:
  standard-version: "0.13.0"
---

# Writing MatCore records

A MatCore record is one JSON document that describes a whole dataset: who made it, which structures it holds,
which computations produced its data, and the settings of each. It describes the data; it does not retrace the
workflow. This skill follows MatCore 0.13.0. The standard itself, at https://matcore.org, defines every Property;
this skill tells you how to fill them in and points to the standard instead of restating it.

The `matcore` package that installed this skill also checks records. Run it after every change:

```bash
matcore validate record.json
```

Fix every error. A warning usually flags a near miss of a listed term, e.g. `Fermi-dirac` for `Fermi-Dirac`,
while a note (info) only reports a user-specified term or an `Unknown`, and either may well be correct.

## Choose the mode

- In pipeline mode you write code that emits a record for each version of a dataset that a pipeline
  produces. Values that change between versions or runs are read from the pipeline's own input files, through the
  code tables below. The input files govern every method choice. What no input file gives (the dataset's id, title,
  description, record authors, creators and licence, and which computations are upstream, i.e. run by another
  party) is decided before the pipeline runs: ask the person for it before writing the emitter, never fill it with
  `Unknown`. The emitter reads it from a configuration file and refuses to run, naming what is missing, when any of
  it is missing, empty or `Unknown`. It writes one record per dataset version, never one per row or per
  calculation, runs `matcore validate --json` on it before it is published, and fails the run on any `Unknown`
  finding outside an upstream computation. While the person's answers are awaited, the emitter may run in a draft
  mode that writes a separate file, e.g. `record.draft.json`, leaving their values out so that the validator's
  errors list them; a draft is never ingested or published.
- In interview mode a person hands you files and wants a record. Read the files first, fill in everything they
  state, and only then ask the person, in one short list, for what the files cannot give: the dataset's title and
  description, its id, the date it was created, its version, its people, its licence and where it is stored. Never
  invent a value to fill a gap, and write `Unknown` only after the person says the information is not available;
  say why in the dataset's description, e.g. "Inherited from a former group member; no licence statement was found."
  In this mode every `Unknown` waits for the person, an upstream computation's included: ask once.

## Steps

1. Read the closest bundled examples first. `matcore examples` lists them, and the table below says what each
   shows; read the one to three closest in full with `matcore example NAME`. Copy their structure and their
   judgments, never their values.
2. Fill `minimal › matcore`: the standard version 0.13.0, the dataset's id, its version
   (`minimal › matcore › dataset-version`), the record's author and the date the record was written
   (`minimal › matcore › creation-date`). The id is the one the producer or its organization gives the dataset,
   the same for every version, e.g. `ms-vulcan-dft-inorganic`. Never mint one.
   In interview mode the record's author is the person, who reviews and saves the record; in pipeline mode it is
   the person or team that runs the emitter.
3. Fill the dataset's description: `minimal › title`, `minimal › description`, the date the dataset was created
   (`minimal › creation-date`, not the record's date), `minimal › creator`, `minimal › license`,
   `minimal › dataset-location` and, where there are papers, `minimal › publication`. The dataset's date is that of
   its first version, the same in every version's record. Each later version adds a `minimal › provenance` entry
   with `event-type` "Version update", its `date` when that version was fixed, e.g. its snapshot, never a run's date
   or a file's time, and its `agent` whoever fixed it: in pipeline mode, the emitter's owner. The validator warns
   when `minimal › matcore › dataset-version` is not 1 plus the number of these events.
4. Describe the structures in `minimal › structure`: one entry per material system, with a `label`, each
   material component with its `formula` and `form`. For many structures of varied composition described
   together, give a `population` instead of material components.
5. Decide the computations. Read [judgments.md](references/judgments.md) before this step; it is the step where
   records most often go wrong. Each computation gets a label, a method, a task, the labels of its structures and
   its inputs from other computations.
6. Fill a settings block for every computation whose method has a section (e.g. `dft › settings`,
   `ps › settings`), naming the computation in `computation-label`; the validator reports a computation no block
   names. Give each computation its `software`, one entry per layer, a file's checksum named as SPDX writes it,
   e.g. SHA256. Read the values from the code's input files
   with the code's table: [VASP](references/vasp.md), [Quantum ESPRESSO](references/quantum-espresso.md),
   [LAMMPS](references/lammps.md), [ABINIT](references/abinit.md). For any other code, follow
   [new-code.md](references/new-code.md): it says how to map a code's inputs, and has you write your mappings as
   a draft table that the person can propose for the next version of this skill.
7. List what the dataset stores for each computation in `minimal › computation › included-quantity`, one entry
   per stored quantity, e.g. per column of a table.
8. Validate, fix, and validate again until no error or warning remains that you cannot explain. In interview
   mode, an error for a value only the person can give, e.g. the dataset's date, stays until they answer. List
   those errors for them. Such errors are expected in a draft; the rule that leaving a required string out is an
   error describes the finished record.
9. In interview mode, show the record to the person. Start `matcore view record.json` in the background (it
   serves until stopped) and give them the address it prints. They read the graph and the findings, edit, and
   press Save, which writes the record back to `record.json`. Then read the file again, validate it, tell them
   what changed, and stop the viewer.

## Examples

| Example | Methods and codes | What it shows |
|---|---|---|
| `aimd-molten-na-nacl` | DFT and PS with CP2K; DP | Ab initio MD as a DFT computation named as Interaction model by a PS computation; two functionals as two pairs; one DP computation for fluxes and distribution functions. |
| `dft-relaxation-in2ses4` | DFT with Quantum ESPRESSO | A single relaxation: pseudopotentials with checksums, cutoffs, smearing, tolerances, a unit converted to Annex U. |
| `gc-cu-nb-interface` | GC | An interface built by rules: each side's plane and direction, the orientation relationship. Illustrative, from no published dataset. |
| `gw-hydrogen-boride` | DFT with Quantum ESPRESSO; MBPT with Yambo | A GW computation naming its DFT ground state with the role Starting point. |
| `md-thermal-conductivity-cu` | PIM and PS with LAMMPS; DP | An EAM potential as a PIM computation, MD runs at many temperatures as one computation, a Green-Kubo conductivity; `Unknown` where the source is silent. |
| `ml-wyformer-generation` | ML, PIM and PS with CHGNet, DFT with VASP, DP | A generative pipeline: generation, relaxation, DFT, energy above the hull; a `population` of structures; `selection`; an outside dataset as input. |
| `pf-nucleation` | PF with FiPy | A phase-field model in reduced units; a formula `Unknown` for a model of no material. |
| `pim-training-si-gap` | DFT with CASTEP; PIM training with GAP | Training data from DFT single points, and a potential's fit as a PIM computation of task Training. |
| `raman-database` | DFT with VASP; DP with Phonopy and Atomate | A database built on another (input datasets by address); post-processing steps grouped into DP computations. |

## Values and units

- Every dimensioned value is an object with `value` and `unit`, and the unit is a symbol of the standard's
  Annex U, e.g. `eV`, `Ry`, `angstrom`, `fs`, `kbar`. Write a setting in the unit the code used, when Annex U has
  that unit; convert it only when Annex U does not, and say so in a comment. Stored data cannot be converted by the
  record: `minimal › computation › included-quantity › unit` is the unit it is stored in, through `x-gnu:` where
  Annex U lacks it, e.g. `x-gnu:rydberg/bohrradius`.
- Read Annex U before writing `x-gnu:`: on the standard's site
  (https://matcore-standard.github.io/matcore/latest/standard/annex-u-units/), or in the installed package's
  `matcore/releases/X.Y.Z/schema/units.yaml`, where each unit's `gnu` field gives its GNU Units form. The
  validator warns when an `x-gnu:` unit is one Annex U has.
- When Annex U has no unit for a quantity, e.g. a diffusion coefficient, write the unit in GNU Units syntax with
  the prefix `x-gnu:`, e.g. `x-gnu:cm^2/s`, where the schema does not fix the Kind (Annex U
  Rule 4): the `unit` of a generic parameter, or `minimal › computation › included-quantity › unit`, but never
  beside a value of fixed Kind.
- A dimensionless Property of the standard is a bare number, with no unit,
  but a generic parameter's number always carries a unit (`dimensionless` when it has none), e.g. a number of steps.
- A repeatable Property is always a JSON array, even with one entry.
- An optional Property you have no value for is left out. Never write `null` or an empty string.
- A Property of your own, which the standard does not define, is named with the prefix `x-`, e.g.
  `x-pipeline-run`. Keep database keys there, not in the standard's Properties.

## When information is missing

A required string whose information is not available to you is written `Unknown`; leaving it out is an error. An
optional Property is left out instead, and a number has no `Unknown` form. Neither has a string with
a pattern or a format (dates, links, versions, labels, checksums), nor a term from a closed list, e.g.
`minimal › access › right`; ask the producer. A licence identifier is free text, an SPDX expression, not a closed list. The two most often
missed are the dataset's date, `minimal › creation-date`, and its version, `minimal › matcore › dataset-version`.
Location unknown? Leave out `minimal › dataset-location`. [judgments.md](references/judgments.md) has a table of the
strings of `minimal` that accept `Unknown`, with when a party responsible for the dataset can legitimately not know
each; in pipeline mode, nothing about the producer's own computations is unknown.
