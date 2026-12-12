---
name: writing-matcore-records
description: Write or check a MatCore metadata record for a computational materials science dataset (DFT, MBPT, interatomic models, MD and other particle simulations, phase field, ML). Use when emitting a record from a pipeline, or when helping a person describe a dataset from its input files, e.g. VASP, Quantum ESPRESSO or LAMMPS inputs.
license: Apache-2.0
metadata:
  standard-version: "0.10.0"
---

# Writing MatCore records

A MatCore record is one JSON document that describes a whole dataset: who made it, which structures it holds,
which computations produced its data, and the settings of each. It describes the data; it does not retrace the
workflow. This skill follows MatCore 0.10.0. The standard itself, at https://matcore.org, defines every Property;
this skill tells you how to fill them in and points to the standard instead of restating it.

The `matcore` package that installed this skill also checks records. Run it after every change:

```bash
matcore validate record.json
```

Fix every error. A warning usually flags a near miss of a listed term, e.g. `Fermi-dirac` for `Fermi-Dirac`,
while a note (info) only reports a user-specified term or an `Unknown`, and either may well be correct.

## Choose the mode

- In pipeline mode you write code that emits a record for each version of a dataset that a pipeline
  produces. Values that never change (people, licence, method choices) are constants in the emitter; values that
  change between versions or runs are read from the pipeline's own input files, through the code tables below. The
  emitter writes one record per dataset version, never one per row or per calculation, and runs
  `matcore validate` on its output before the record is published.
- In interview mode a person hands you files and wants a record. Read the files first, fill in everything they
  state, and only then ask the person, in one short list, for what the files cannot give: the dataset's title and
  description, the date it was created, its version, its people, its licence and where it is stored. Never invent a
  value to fill a gap.

## Steps

1. Read the closest bundled examples first. `matcore examples` lists them, and the table below says what each
   shows; read the one to three closest in full with `matcore example NAME`. Copy their structure and their
   judgments, never their values.
2. Fill `minimal › matcore`: the standard version 0.10.0, the dataset's id, its version
   (`minimal › matcore › dataset-version`), the record's author and the date the record was written
   (`minimal › matcore › creation-date`).
3. Fill the dataset's description: `minimal › title`, `minimal › description`, the date the dataset was created
   (`minimal › creation-date`, not the record's date), `minimal › creator`, `minimal › license`,
   `minimal › dataset-location` and, where there are papers, `minimal › publication`.
4. Describe the structures in `minimal › structure`: one entry per material system, with a `label`, each
   material component with its `formula` and `form`. For many structures of varied composition described
   together, give a `population` instead of material components.
5. Decide the computations. Read [judgments.md](references/judgments.md) before this step; it is the step where
   records most often go wrong. Each computation gets a label, a method, a task, the labels of its structures and
   its inputs from other computations.
6. For each computation, fill the settings block of its method section (e.g. `dft › settings`,
   `ps › settings`), naming the computation in `computation-label`. Read the values from the code's input files
   with the code's table: [VASP](references/vasp.md), [Quantum ESPRESSO](references/quantum-espresso.md),
   [LAMMPS](references/lammps.md), [ABINIT](references/abinit.md). For any other code, follow
   [new-code.md](references/new-code.md): it says how to map a code's inputs, and has you write your mappings as
   a draft table that the person can propose for the next version of this skill.
7. List what the dataset stores for each computation in `minimal › computation › included-quantity`, one entry
   per stored quantity, e.g. per column of a table.
8. Validate, fix, and validate again until no error or warning remains that you cannot explain. In interview
   mode, an error for a value only the person can give, e.g. the dataset's date, stays until they answer. List
   those errors for them.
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
  Annex U, e.g. `eV`, `Ry`, `angstrom`, `fs`, `kbar`. Write the value in the unit the code used, when Annex U has
  that unit; convert only when it does not, and say so in a comment.
- When Annex U has no unit for a quantity, e.g. an area for a mean squared displacement, write the unit in GNU
  Units syntax with the prefix `x-gnu:`, e.g. `x-gnu:angstrom^2`, where the schema does not fix the Kind (Annex U
  Rule 4): the `unit` of a generic parameter, or `minimal › computation › included-quantity › unit`, but never
  beside a value of fixed Kind.
- A dimensionless value is a bare number, with no unit.
- A repeatable Property is always a JSON array, even with one entry.
- An optional Property you have no value for is left out. Never write `null` or an empty string.
- A Property of your own, which the standard does not define, is named with the prefix `x-`, e.g.
  `x-pipeline-run`. Keep database keys there, not in the standard's Properties.

## When information is missing

A required string whose information is not available to you is written `Unknown`. An optional Property is left
out instead, and a number has no `Unknown` form. Neither has a string with a pattern or a format (dates, links,
versions, labels, checksums), nor a term from a closed list; ask the producer. The two most often missed are the
dataset's date, `minimal › creation-date`, and its version, `minimal › matcore › dataset-version`. Location unknown?
Leave out `minimal › dataset-location`. [judgments.md](references/judgments.md) says when `Unknown` is
right and when it hides a value you should ask for.
