# LAMMPS

Source: https://docs.lammps.org/, read for version 13Nov2026.

Each row maps a LAMMPS input command to a MatCore Property. Each meaning and unit is taken from the command's page
of the LAMMPS manual, https://docs.lammps.org/COMMAND.html, e.g. `.../fix_nh.html`. A command's numbers are in the
units of the input's `units` style; read that style first.

A LAMMPS run is usually two computations: a PIM computation, task Single point, that evaluates the potential, and
a PS computation, e.g. task Dynamics or Optimization, that names it in `minimal › computation › input` with the
role Interaction model. Both list LAMMPS in their software; the PIM computation also lists the potential.

## Units

| units style | Time, length, energy, pressure |
|---|---|
| metal | ps, angstrom, eV, bar |
| real | fs, angstrom, kcal/mol, atm |
| si | s, m, J, Pa |
| lj | reduced, no Annex U unit |

atm is not in Annex U: convert pressures to bar or Pa (1 atm = 101325 Pa) and say so. With lj units, a
condition cannot take a reduced value, since its unit must have the condition's Kind: give the reduced values in
`minimal › computation › conditions › description` and as `ps › settings › computation-parameter` entries with
unit dimensionless.

## Potential (the PIM computation)

| Input | Property | How |
|---|---|---|
| pair_style | `pim › settings › model-type` | The functional form, e.g. EAM for eam/alloy, Lennard-Jones for lj/cut. |
| pair_coeff, potential file | `minimal › computation › software` | An entry with `role` Interaction model, its `file` a list with one entry per file, here the potential file: `name`, `description` (required, e.g. "EAM potential for Al") and a checksum, its algorithm named as SPDX writes it, e.g. SHA256. |
| pair_style, bonds | `pim › settings › bonding-type` | Required. Reactive when the input defines no bonds, e.g. eam, lj/cut, tersoff (no predetermined bonding topology); Bonded fixed with a bond_style and bonds that never change; Bonded mutable when fix bond/create, bond/break or bond/react changes them. |
| kim init MODEL | `minimal › computation › software` | `name` the KIM ID, `role` Interaction model. |
| kspace_style ewald | `pim › settings › charge-interaction › electrostatic-summation` | Ewald. |
| kspace_style pppm | `pim › settings › charge-interaction › electrostatic-summation` | PPPM. |

## Setup

| Input | Property | How |
|---|---|---|
| read_data, box | `minimal › computation › conditions › cell` | Rows a, b, c from the box bounds and tilts, in length units. Give it when the cell is fixed, not under a barostat. |
| boundary | `minimal › computation › conditions › cell-periodicity` | p is true; f, s and m are false. Default p p p. |
| velocity create T seed | `ps › settings › initialization` | E.g. "Velocities from a uniform distribution at 300 K, seed 4928459, zero total linear momentum"; dist gaussian for a Gaussian (default uniform). Keyword mom yes (the default) zeroes the linear momentum, and rot yes (default no) the angular momentum. Say which. T is in temperature units. |
| timestep | `ps › settings › computation-parameter` | The time step, in time units. Default 0.001 ps (metal), 1.0 fs (real). |
| run N | `ps › settings › computation-parameter` | The number of steps, unit dimensionless. |

## Dynamics (the PS computation)

| Input | Property | How |
|---|---|---|
| fix nve | `ps › settings › algorithm` | Velocity Verlet. `ps › settings › thermodynamic-constraint › type` NVE when no thermostat acts. |
| fix nvt | `ps › settings › thermodynamic-constraint` | `type` NVT, `method` Nosé-Hoover, or Nosé-Hoover chain when the run's tchain keyword gives a chain; Tdamp (time units) as a `td-parameter`. |
| fix npt | `ps › settings › thermodynamic-constraint` | `type` NPT with iso, NσT with aniso or tri; `method` Nosé-Hoover and Nosé-Hoover barostat; Tdamp and Pdamp as `td-parameter` entries. |
| fix nvt, npt, nph | `ps › settings › algorithm` | Velocity Verlet: these fixes integrate themselves, following the time-reversible, measure-preserving Verlet integrators of Tuckerman et al., so no fix nve is added. |
| fix nph | `ps › settings › thermodynamic-constraint` | `type` NPH, `method` Nosé-Hoover barostat. |
| Tstart Tstop | `minimal › computation › conditions › temperature` | Equal: one entry. Different: entries with qualifiers Initial and Final. |
| Pstart Pstop | `minimal › computation › conditions › stress` | A pressure p is the stress [-p, -p, -p, 0, 0, 0] (tension positive). In pressure units. |
| fix langevin | `ps › settings › thermodynamic-constraint › method` | Langevin. It does not integrate; the fix nve beside it gives the algorithm. |
| fix temp/csvr | `ps › settings › thermodynamic-constraint › method` | CSVR. |
| fix temp/berendsen | `ps › settings › thermodynamic-constraint › method` | Berendsen thermostat. |
| fix press/berendsen | `ps › settings › thermodynamic-constraint › method` | Berendsen barostat. |
| fix deform erate | `minimal › computation › conditions › strain-rate` | The rate, in 1/time units. |
| fix gcmc | `ps › settings › thermodynamic-constraint` | `type` μVT, `method` GCMC; mu (energy units) in `minimal › computation › conditions › chemical-potential`. |
| fix atom/swap, semi-grand yes | `ps › settings › thermodynamic-constraint` | `type` ΔμNPT, `method` SGCMC. Without semi-grand: `ps › settings › algorithm` Metropolis Monte Carlo. |

## Minimization

| Input | Property | How |
|---|---|---|
| minimize etol ftol | `ps › settings › computation-parameter` | Task Optimization. etol is dimensionless; ftol is in force units. |
| min_style | `ps › settings › algorithm` | cg (the default) is Conjugate gradients; sd is Steepest descent; fire is FIRE. Others as user-specified terms. |

## Constraints on groups of particles

| Input | Property | How |
|---|---|---|
| fix setforce 0 0 0 | `ps › settings › particle-constraint › type` | Fixed. |
| fix spring tether | `ps › settings › particle-constraint › type` | Tethered. |
| fix rigid | `ps › settings › particle-constraint › type` | Rigid body. |
| fix shake, fix rattle | `ps › settings › particle-constraint › type` | Holonomic. |
| fix wall/... | `ps › settings › particle-constraint › type` | Wall. |
| fix indent | `ps › settings › particle-constraint › type` | Indenter. |

Each constraint names its group in words in `ps › settings › particle-constraint › system`, not by atom indices.

## Output

| Input | Property | How |
|---|---|---|
| compute heat/flux | `minimal › computation › included-quantity` | A heat flux, stored by the PS computation. Its unit is energy times velocity; divided by the volume it is a flux. |
| compute msd | `minimal › computation › included-quantity` | A mean squared displacement from each atom's position when the compute was issued (keyword com yes subtracts the centre-of-mass drift; say so in `description`). A vector of four: the x, y and z parts and the total. Its unit is distance squared: angstrom^2 for metal and real, m^2 for si, nm^2 for nano, and `x-gnu:cm^2` for cgs, which Annex U lacks. |
| fix ave/time | `minimal › computation › included-quantity` | Time averages of the quantities it names, written to its file keyword's file. One entry for each stored average, with Nevery, Nrepeat and Nfreq in its `description`, e.g. "averaged over 100 samples every 10 steps, written every 1000 steps". An average over a run has `per` Structure: one value for each structure under each `conditions` entry. |

## Software

`minimal › computation › software › name` LAMMPS, `role` Simulation code, `version` the release date as LAMMPS
prints it in its log and on the manual's first page, e.g. 13 Nov 2026.
