# 0092 — Matterstack's second test of the record-writing skill

Date: 2026-12-13. Status: accepted. Decided by: Ellad Tadmor. Answers Matterstack's test of `writing-matcore-records` in matcore 0.6.0 (0091). Changes the standard in items 4 and 5.

## Context
Matterstack repeated its test of both modes of the skill with the inputs of 0091. Every change 0091 made showed in the new records, but the errors rose (interview mode from 2 to 6, pipeline mode from 1 to 2). The agents left out required fields of `minimal` instead of writing `Unknown`: `matcore › id`, `matcore › record-author`, `creator` and `license` in interview mode; `license` in pipeline mode. Matterstack asked for five changes.

Each claim was checked against the 0.11.0 schema, the validator and the skill as installed:
- `Unknown` in `matcore › id`, `record-author › name`, `creator › name` and `license › identifier` gives notes only, no errors. A licence identifier is an SPDX expression, free text, not a closed list, but the skill's sentence on "a term from a closed list" can be read as covering it.
- The required strings of `minimal` that every record must give, and that accept `Unknown`, are ten: `matcore › id`, `matcore › record-author › name`, `title`, `description`, `creator › name`, `license › identifier`, and `computation › method-class`, `method`, `task` and `software › name`. Five never accept it: `matcore › standard-version`, `matcore › creation-date`, `creation-date`, and the structure and computation labels. `matcore › dataset-version`, a number, has no `Unknown` form.
- The skill gives no form or source for the dataset's id, and does not say who the record's author is.
- `lammps.md` writes the LAMMPS version `22Jul2025`; the bundled example `md-thermal-conductivity-cu` writes `12 Jun 2025`.
- `computation › task` defines "Single point" as "Energies, forces or other quantities evaluated for given configurations", while its note (0086 C3) sends a computation whose goal is a property, e.g. Born effective charges, to "Property calculation". A computation giving energies and forces together with Born charges fits both.
- `minimal › creation-date`, "The calendar date and time when the dataset was created.", does not say whether a later version's record gives the date of the first version or of its own.

A field the schema allows to be `Unknown` is not therefore unknowable. A process that creates a dataset decides most of these values before it runs, and an `Unknown` written in their place hides a decision nobody made.

## Decision
1. **`Unknown` is a last resort, and the skill says where it can be legitimate.** The skill holds a table of the required strings of `minimal` that accept `Unknown`, saying for each, in pipeline mode and when describing an existing dataset, whether a party responsible for the dataset can legitimately not know it, with an example where it can:
   - `matcore › record-author › name`, `title` and `description` are never `Unknown`: whoever writes the record supplies them;
   - in pipeline mode nothing about the producer's own computations is `Unknown`; the one legitimate case is a computation the producer did not run, e.g. an upstream molecular dynamics run by another party (0091 item 2);
   - otherwise `Unknown` belongs to describing a dataset after the fact, when the information is lost, e.g. an archive left by a former group member with no README and no licence statement.

   The table also names the strings that never accept `Unknown`. A test computes both lists from the current release's schema and fails when the table does not match, so the table follows the standard as it changes (0090, fourth amendment, item 1).
2. **The process prevents a silent `Unknown`.**
   - In pipeline mode the emitter reads the dataset's id, title, description, record authors, creators and licence from a configuration file, and refuses to run, naming what is missing, when any is missing, empty or `Unknown`. The agent writing the emitter asks the person for these values before writing it, and never fills them with `Unknown`. After `matcore validate --json`, the emitter fails the run on any `Unknown` finding outside a computation the configuration marks as upstream.
   - In interview mode the agent never writes `Unknown` on its own. It asks, and writes `Unknown` only after the person says the information is not available; the record's description then says why.
3. **The dataset's id and the record's author.**
   - The id is the identifier the producer or its organization gives the dataset, the same for every version, e.g. `ms-vulcan-dft-inorganic`. The agent never mints one. How MatCore ids are assigned stays undecided (0084; 0090, fifth amendment, item 3). The interview mode's list of questions asks for it.
   - In interview mode the record's author is the person, who reviews and saves the record. In pipeline mode it is the person or team that runs the emitter. The definition allows a software agent; the skill names a person or organization who answers for the record.
4. **Single point gives energies, forces and stress.** "Single point" is redefined: "Energies, forces or stress evaluated for given configurations, without moving them, including every quantity an interaction model returns when another computation requests its evaluations". A computation that gives any other property of its configurations, e.g. Born effective charges, a dielectric tensor or a band gap, has the task "Property calculation", whether or not energies and forces come with it (0086 C3). Runs that differ only in the output requested stay one computation (0086 C4): Matterstack's single point and `LCALCEPS` run of each frame are one computation, task Property calculation. The evaluation of an interaction model on another computation's request stays Single point whatever the model returns, e.g. charges (0086 A3). A change to the standard, in its next release; records giving Single point stay valid, `task` being an open vocabulary.
5. **The dataset's date is its first version's.** `minimal › creation-date` gives the date the dataset's first version was created, the same in the record of every version, as `matcore › id` is. Each later version's date is given in a `provenance` entry with event type "Version update". In pipeline mode the emitter keeps the first version's date as a constant and adds one such event, dated at the version's snapshot, for each later version; a run's date and a file's time are never used. A note on `creation-date` says so, in the next release of the standard; the skill says so now.
6. **A run average is per Structure.** A quantity stored as one average over a run, e.g. a lattice parameter averaged by `fix ave/time`, has `per` Structure: one value for each structure under each `conditions` entry. No new term (0087 A19).
7. **The LAMMPS version** is written as LAMMPS prints it in its log, e.g. `12 Jun 2025`, the form checked in the LAMMPS manual when `lammps.md` is corrected.

## Consequences
- One pull request changes the skill (items 1, 2, 3, 6 and 7, and the skill's statements of items 4 and 5) with its tests, released with the next version of `matcore`.
- One pull request changes the standard (items 4 and 5: the Single point definition, the note on `creation-date`), reaching records with the next release of the standard; the skill names that release once it is out.

## Amendment (2026-12-13)
Decided by Ellad Tadmor, after the review of the examples against item 4. The DFT computation of the bundled example `gw-hydrogen-boride`, a self-consistent and a non-self-consistent run giving the Kohn-Sham ground state that the GW computation names with the role Starting point, gives neither energies, forces or stress nor a property, so it fitted neither task under item 4's wording. Item 4's definition is replaced by:

> "Single point" – Energies, forces or stress, or an electronic ground state that another computation starts from, evaluated for given configurations, without modifying them, including every quantity an interaction model returns when another computation requests its evaluations

1. **An electronic ground state that another computation starts from is a Single point**, as the input role Starting point names it. A property of the configurations, e.g. a band gap, Born effective charges or a dielectric tensor, stays Property calculation.
2. **"Without moving them" becomes "without modifying them"**: a Single point leaves the given configurations unchanged, their particles, positions and cell alike.

The rest of item 4 stands. The skill's statement of item 4, in `judgments.md`, gains the ground state in the same pull request as the standard's change.
