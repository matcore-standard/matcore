# 0094 — Matterstack's fourth test: a block for every computation, and x-gnu: units Annex U has

Date: 2026-12-15. Status: accepted. Decided by: Ellad Tadmor. Answers Matterstack's test of `writing-matcore-records` in matcore 0.8.0 (0093). Changes the standard (a note on minimal `computation › method`, released in 0.13.0), the validator and the skill.

## Context
Matterstack repeated its test of both modes on the inputs of 0091-0093. Every remaining error was a `required` error for a value only the producer can give. From now on Matterstack counts a gap only when it lets an agent write a wrong record that the validator passes. It reported two such gaps and three small points the validator already catches. It also withdrew one claim of its previous message: a generic parameter without `unit` is an error, under 0.7.0 as under 0.8.0.

Each claim was checked against main, matcore 0.8.0 and the bundled examples:
- The validator reports a settings block that names a computation of another method (0090, fifth amendment), but not the converse. Remove the `ps` block naming a PS computation, and its missing `algorithm` goes unreported; the same holds for any section. The section introductions say that a section's Properties are given in blocks naming its computations; nowhere does the standard say that every such computation is named by one.
- Two computations of the bundled example `ml-wyformer-generation` are named by no block: `dft-relax` (DFT), whose block was left out because the source states no settings, and `diffcsp` (ML). Every other computation of the nine examples whose method has a section is named by a block of it.
- `units.yaml` lists `eV/angstrom^3` (Pressure) and `e*angstrom` (ElectricDipoleMoment), each with that `gnu` form. The validator accepts `x-gnu:eV/angstrom^3` and, without GNU Units installed, does not check it. Of the 74 units, 8 have a `gnu` form that differs from their symbol, e.g. `rydberg` for `Ry` and `debye` for `D`.
- SKILL.md and `lammps.md` name no checksum algorithm; step 6 of SKILL.md does not name `software`, which every computation requires.
- The VASP Wiki's MDALGO page gives MDALGO 13 as Multiple Andersen thermostats; its page on time-propagation algorithms gives Multiple Andersen the Leap-Frog integrator, in a row labelled 5 (read 2026-12-15). `vasp.md` lists 0-5 only.

## Decision
1. **Every computation whose method has a section is named by a block of it.** A note on minimal `computation › method` says: a computation whose method is DFT, MBPT, PIM, PS, GC, PF, ML or DP is named by a settings block of that method's section (dft, mbpt, pim, ps, gc, pf, ml, derived), whose required Properties then apply, written `Unknown` where the information is not available to the record's author (§1.3). A change to the standard, in 0.13.0; a record whose computation has no such block breaks.
2. **The validator reports a computation no block names.** An error for a record naming 0.13.0 or later; a warning for 0.8.0 to 0.12.0, whose introductions imply the rule without stating it.
3. **The WyFormer example gains its two blocks**: a `dft` block for `dft-relax`, from the documented input set of atomate2's `MPGGADoubleRelaxStaticMaker`, and an `ml` block for `diffcsp`, from the DiffCSP++ paper; `Unknown` where neither states a value.
4. **`x-gnu:` for a unit Annex U has.** The validator warns when the text after `x-gnu:` equals the symbol or the `gnu` form of a unit in the Annex U of the release the record names, and suggests the symbol. A string comparison; GNU Units is not needed.
5. **Where to read Annex U.** The skill names the Annex U page of the standard's site and the `units.yaml` bundled in the package under `releases/X.Y.Z/schema/`.
6. **Small fixes to the skill.** SKILL.md and `lammps.md` name the checksum algorithm in SPDX's form, e.g. `SHA256`; step 6 names `software` with each computation; `vasp.md`'s MDALGO row adds 13, Leap frog, citing both wiki pages.

## Consequences
- One pull request carries items 1-6: the note on `method` with its test, the validator's two checks with theirs, the example, and the skill with its tests. The standard's 0.13.0 follows, then a release of `matcore` bundling it.
- Every bundled example is reviewed against item 1 and item 4.
