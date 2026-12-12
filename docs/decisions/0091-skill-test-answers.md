# 0091 — Matterstack's test of the record-writing skill

Date: 2026-12-12. Status: accepted. Decided by: Ellad Tadmor. Answers Matterstack's test of `writing-matcore-records` in matcore 0.4.0 (0090, third and fourth amendments). No change to the standard.

## Context
Matterstack gave each mode of the skill to an agent that had not seen its records, with inputs written for the test: in interview mode, a VASP calculation of monoclinic HfO2 with `LCALCEPS` and a note on a dataset of polarization labels; in pipeline mode, LAMMPS NPT molecular dynamics of fcc Al with an EAM potential at four temperatures, storing the lattice parameter and the mean squared displacement. Both records were left with errors only for values the producer alone can give (`minimal › creation-date`; `matcore › dataset-version`). Matterstack asked for seven changes to the skill and two rulings.

Each claim was checked against the 0.10.0 schema, Annex U and the skill as installed:
- `minimal › creation-date` and `dataset-location › link` refuse `Unknown` through their pattern and format, and `dataset-location › repository`, an optional string, refuses it by 0087 item 11.
- Annex U has no Kind for an area or a diffusivity.
- `software › file › description` and `pim › settings › bonding-type` are required, and the LAMMPS table names neither.
- The skill's `judgments.md` gives the stages of a simulation as separate computations when their method, settings or conditions differ, without the condition of minimal's note on staged simulations: "and whose data the dataset contains or depends on".

## Decision
1. **A preparatory stage is left out.** A stage whose data the dataset neither holds nor depends on, e.g. an equilibration run under the same settings before the production run, is left out of the record and mentioned, with its length, in the description of the computation it prepares (minimal's note on staged simulations; 0077). Its step count is not given as a parameter of the computation it prepares. It is a computation of its own, with task Equilibration, only when the dataset holds or depends on its data; the next stage then names it in `input` with the role Initial configuration.
2. **The computation that produced stored configurations is named.** When the configurations a computation evaluates were produced by another calculation, e.g. frames taken from a machine-learned MD run and evaluated by DFT:
   - if that calculation's output is published elsewhere, the evaluating computation names it in `input › dataset` by its address, with the role Initial configuration (0086 A5);
   - otherwise it is a computation of the record, named by the evaluating computation with the role Initial configuration. Its required strings are `Unknown` where the producer cannot give them, its optional Properties are left out, its choice of frames is given in `selection`, and the stored positions are its `included-quantity` entries (0087 item 12, amended).

   A mention in the dataset's description alone is not enough: a reader needs to know how the configurations were sampled (0077), and the stored positions must belong to the computation that produced them.
3. **Changes to the skill**, in one pull request with item 4:
   - the steps and the interview mode's list of questions name the dataset's `minimal › creation-date` and `matcore › dataset-version`;
   - the skill says which values cannot be `Unknown`: strings with a pattern or a format (dates, links, versions, labels, checksums), closed lists, and optional strings. Such a value is asked of the producer. In interview mode the record may keep those errors until the person answers, and the agent lists them for the person;
   - for a unit Annex U lacks, the skill names Annex U Rule 4's `x-gnu:` form, e.g. `x-gnu:angstrom^2`, where the schema does not fix the Kind;
   - `judgments.md` gives minimal's condition on stages and items 1 and 2;
   - the LAMMPS table maps `pim › settings › bonding-type`, the potential file's `description`, the integrator of `fix npt`, `compute msd`, `fix ave/time`, and `velocity`'s `mom` and `rot` keywords;
   - the VASP table maps `LCALCEPS` and `LBERRY` (task Property calculation), `LREAL` (a comment) and `NCORE` (left out, as parallelization), and shows that `criterion` sits inside `tolerance` and that `method-diagonalization` is a list.

   Each new row is traced to the code's documentation (0090, fourth amendment, item 3).
4. **The validator adds no note on `Unknown` where an error is reported at the same path.** A value the schema refuses as `Unknown` is reported once, as the error.
5. **An example of molecular dynamics storing diffusion** is added to the bundled examples when a published dataset is found to draw it from (0089 step 2).

## Consequences
- The skill and validator pull request carries items 3 and 4 and reaches users with the next release of `matcore`.
- PROPOSED, NOT DECIDED: Annex U Kinds Area and Diffusivity, with units for a mean squared displacement (e.g. `angstrom^2`) and a diffusion coefficient (e.g. `m^2/s`, `cm^2/s`), each unit traced to QUDT, GNU Units and CODATA as 0086's were; a change to the standard, drafted as a proposal for the human. (Superseded in part: Area decided by the amendment below.)
- PROPOSED, NOT DECIDED: whether Annex U Rule 4 covers `minimal › computation › included-quantity › unit`, which has no Kind; the JSON Schema accepts an `x-gnu:` unit there. (Superseded: Area added instead, by the amendment below.)

## Amendment (2026-12-12)
Decided by Ellad Tadmor, in place of a reading of Rule 4 for `included-quantity › unit`:
1. **Annex U gains the Kind Area** (QUDT quantity kind Area, dimension A0E0L2I0M0H0T0D0, SI unit m²) with the units `m^2` (QUDT M2, factor 1), `angstrom^2` (no QUDT unit, factor 1e-20) and `nm^2` (QUDT NanoM2, factor 1e-18), each field traced to QUDT v3.3.0 and GNU Units 2.23 (`definitions.units` 3.19). A mean squared displacement is then given in an Annex U unit. The Kind reaches records with the next release of the standard; until then a record naming 0.10.0 gives such a unit as `x-gnu:angstrom^2`, which its JSON Schema accepts.
2. **The Annex U change and the changes to the skill and validator (items 3 and 4) go in one pull request.**
3. Diffusivity stays PROPOSED, NOT DECIDED. Whether Rule 4 covers `included-quantity › unit` is not decided; the skill states what the 0.10.0 JSON Schema accepts.
