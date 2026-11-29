# 0088 — Sections in method-class order; the words for a dataset's parts

Date: 2026-11-29. Status: accepted. Decided by: Ellad Tadmor.

## Context
The method sections were numbered as they were added: 2.2 DFT, 2.3 PIM, 2.4 PS, 2.5 MBPT, 2.6 ML, 2.7 PF, 2.8 DP, 2.9 GC (0046, 0061, 0076, 0086). Related methods are apart: MBPT, which starts from DFT, comes after the particle sections, and GC, which builds the structures particle methods use, comes last. About › Scope still lists the methods migrated from matcore.org in 2026 (molecular dynamics; no PIM, PS or GC).

The order considered first was DFT, MBPT, PIM, PS, ML, GC, PF, DP. The order adopted is that of minimal `method-class` (Electronic, Atomistic, Mesoscopic, Continuum, Data-driven, Post-processing), which minimal `method`'s note already follows in its definitions. GC sits beside PS, and ML beside DP: a machine-learned interatomic potential is recorded in PIM (0073), and ML and DP both work on the results of other computations.

The Preamble uses words it does not define. §1.2 defines a computation as a group of calculations; the notes of minimal also say *run* (0087), *configuration* (`included-quantity`, `per`) and *population* (0086). How one computation covers a population of structures under several sets of imposed values is stated in four notes (`structure › population`, `computation › structure-label`, `conditions`, `included-quantity`), none of which gives the whole.

## Decision
1. **Section order.** The method sections are numbered in method-class order:
   - 2.2 Density Functional Theory (DFT);
   - 2.3 Many-Body Perturbation Theory (MBPT);
   - 2.4 Particle Interaction Model (PIM);
   - 2.5 Particle Simulation (PS);
   - 2.6 Geometric Construction (GC);
   - 2.7 Phase Field (PF);
   - 2.8 Machine Learning (ML);
   - 2.9 Derived Property (DP).

   The same order is used in the section titles, the menu, §1.2's list of methods, §1.4's list of section keys, About › Scope (which lists the same methods as §1.2) and the Leadership page's method committees. Page files and property addresses keep their names, as in 0046; the Revision History entries of past releases are left as written.
2. **The words for a dataset's parts.** §1.2 gains a paragraph after the one on the parts of a record:

   > The words used for the parts of a dataset have these meanings. The *dataset* is the data the record describes, e.g. files of structures and their energies; the *record* is the MatCore metadata that describes it. A *structure* is a modeled system, given in `structure` either as one material, by its material components, or as a population of many structures described together. A *configuration* is one arrangement of a structure's particles and cell, e.g. one frame of a trajectory. A *calculation*, also called a *run*, applies a method to one structure or configuration under one set of imposed values; a *computation* is a group of calculations that share a method and its settings. For example, molecular dynamics of a population of 100 alloy structures, each at 300 K and at 600 K, is one computation: its `structure-label` names the population, its `conditions` has one entry for 300 K and one for 600 K, and each of the 200 calculations stores its temperature in the dataset, listed as an `included-quantity`, so that each result can be matched to its entry.

   The notes keep their wording; "run" and "calculation" are the same thing.

## Consequences
- Two changes:
  - the section order, in a pull request of its own;
  - the §1.2 paragraph, added to the minimal pull request of 0087, since its example relies on `conditions` as a list.
- No record breaks: section keys and property names are unchanged. Both changes are in release 0.10.0.
