# ABINIT

Source: https://docs.abinit.org/variables/, read for version 10.8.3.

Each row maps an ABINIT input variable to a MatCore Property, read from the variable's entry, e.g.
`https://docs.abinit.org/variables/basic/#ecut`. A variable whose entry lists the ENERGY characteristic is in
hartree unless a unit is appended in the input (Ry, eV or Kelvin; toldfe also meV); give the unit the input used,
`hartree` when none. Other variables state their unit in their entry, or the row says they do not. A variable
absent from the input takes the default its entry gives.

An ABINIT run of driver 0 (ground state) is one DFT computation, its settings in one `dft › settings` block. An
MD run is two computations: the DFT computation, task Single point, and a PS computation, task Dynamics, naming
it with the role Interaction model. Drivers 3, 4 and 99 (screening, self-energy, Bethe-Salpeter) are MBPT, which
this table does not cover; see new-code.md.

## Task

| Input | Property | How |
|---|---|---|
| optdriver = 0 (the default), ionmov = 0 (the default) | `minimal › computation › task` | Single point. |
| optdriver = 1 | `minimal › computation › task` | Property calculation (response function, e.g. phonons). |
| ionmov = 2 or 22 | `minimal › computation › task` | Optimization (BFGS, L-BFGS). Name the minimizer in `dft › settings › comment`. |
| ionmov = 6, 8, 12, 13 or 24 | `minimal › computation › task` | Dynamics, on the PS computation. |
| optcell = 0 (the default) | `minimal › computation › conditions › cell` | Positions only: the cell is fixed, so give it as a condition. optcell 1 and 2 optimize the volume or the whole cell, which is then a result. |

## Electrons

| Input | Property | How |
|---|---|---|
| pseudos | `dft › settings › core-electron-treatment › pseudopotential-or-paw` | One entry per file, in the order of the atom types: `name` the file name, `species` the type's element, `type` as the file states it. Checksums of the files in `dft › settings › core-electron-treatment › pseudopotential-or-paw › file › checksum`. |
| (none) | `dft › settings › core-electron-treatment › type` | Frozen core. |
| ecut | `dft › settings › wavefunction-representation › kinetic-energy-cutoff` | ENERGY, unit hartree unless appended. No default. `dft › settings › wavefunction-representation › type` Plane waves. |
| pawecutdg | `dft › settings › comment` | PAW's double-grid cutoff, ENERGY. It is not the cutoff of the density's expansion, so it goes in a comment. |
| ixc | `dft › settings › xc-functional › name` | 1 is LDA (Teter Padé), 7 is LDA (Perdew-Wang 92), 11 is PBE (GGA). A negative ixc is a LibXC functional, -XXXCCC its exchange and correlation ids: give `dft › settings › xc-functional › normalization › source` LibXC and the components by LibXC's names for those ids. Default: the pseudopotentials' common functional, else 1. |
| nsppol = 2 | `dft › settings › calculation-physics` | Collinear spin polarization. |
| nspden = 4 | `dft › settings › calculation-physics` | Noncollinear spin polarization (vector magnetization, with nspinor = 2). |
| pawspnorb = 1, or so_psp with nspinor = 2 | `dft › settings › calculation-physics` | Spin-orbit coupling. pawspnorb is for PAW, so_psp for norm-conserving pseudopotentials. |
| usepawu ≠ 0 | `dft › settings › calculation-physics` | On-site correlation. upawu and jpawu (ENERGY, per species) and the double counting go in `dft › settings › comment`. |
| vdw_xc | `dft › settings › dispersion-correction` | 5 is D2; 6 is D3; 7 is D3(BJ). 1 and 2 (vdW-DF1, vdW-DF2) and the vdW-WF values as user-specified terms. Also give `dft › settings › calculation-physics` Van der Waals. |
| spinat | `dft › settings › comment` | The initial spin per atom, in units of ℏ/2, which Annex U lacks. |
| cellcharge (charge in older inputs) | `minimal › computation › conditions › net-charge` | Only when set. Unit e: +1 means one electron missing per cell. |
| iscf = 7 or 17 | `dft › settings › self-consistent-field-convergence › method-density` | Pulay mixing (7 of the potential, 17 of the density). The default is 17 with PAW, 7 otherwise. |
| wfoptalg | `dft › settings › self-consistent-field-convergence › method-diagonalization` | 0 and 10 are Conjugate gradient; 4, 14 and 114 are LOBPCG; 1 and 111 are Chebyshev filtering. |

## Brillouin zone

| Input | Property | How |
|---|---|---|
| ngkpt | `dft › settings › k-point-mesh › number-of-points` | The three integers. |
| shiftk, nshiftk = 1 | `dft › settings › k-point-mesh › shift` | The three numbers, already fractions of the grid step. 0.5 0.5 0.5 (the default) is type Regular shifted; 0.0 0.0 0.0 is Regular gamma-centered. |
| nshiftk > 1 | `dft › settings › comment` | Several shifted grids, e.g. the four shifts of a face-centred lattice; give ngkpt and every shift in a comment. |
| kptopt = 0 | `dft › settings › k-point-mesh › type` | Irregular (a list read from the input). |
| kptrlen | `dft › settings › comment` | A real-space length from which ABINIT chooses the grid; its entry states no unit. |
| occopt = 0, 1 (the default) or 2 | `dft › settings › smearing › type` | None. |
| occopt = 3 | `dft › settings › smearing › type` | Fermi-Dirac. |
| occopt = 4 or 5 | `dft › settings › smearing › type` | Marzari-Vanderbilt, with a = -0.5634 (4) or -0.8165 (5) as a `dft › settings › smearing › parameter`. |
| occopt = 6 | `dft › settings › smearing › type` | Methfessel-Paxton; its entry gives Hermite polynomial degree 2, a `dft › settings › smearing › parameter`. |
| occopt = 7 | `dft › settings › smearing › type` | Gaussian. |
| tsmear | `dft › settings › smearing › width` | ENERGY, unit hartree unless appended. Default 0.01. Even with occopt 3, where it is the electronic temperature, it is a width, never a condition. |

## Convergence

| Input | Property | How |
|---|---|---|
| toldfe | `dft › settings › self-consistent-field-convergence › tolerance` | `criterion` Energy; ENERGY, unit hartree unless appended. Only one of toldfe, toldff, tolvrs may be set. |
| toldff | `dft › settings › self-consistent-field-convergence › tolerance` | `criterion` a user-specified term, Force difference; unit hartree/bohr. |
| tolvrs | `dft › settings › self-consistent-field-convergence › tolerance` | `criterion` Potential (the residual). Its entry states no unit. |
| tolwfr | `dft › settings › self-consistent-field-convergence › tolerance` | `criterion` a user-specified term, Wavefunction residual; the squared residual in hartree squared, unit `x-gnu:hartree^2`. |
| tolmxf | `dft › settings › relaxation-tolerance-forces` | Unit hartree/bohr. Default 5e-5. Task Optimization only. |
| strtarget | `minimal › computation › conditions › stress` | In hartree/bohr³, which Annex U lacks: convert to GPa with the entry's factor, 1 hartree/bohr³ = 29421.033 GPa, and say so. Same order (11, 22, 33, 23, 31, 12) and sign (a pressure P is -P, -P, -P) as MatCore's; the basis is ABINIT's Cartesian frame. |

## Molecular dynamics (the PS computation)

| Input | Property | How |
|---|---|---|
| ionmov = 6 | `ps › settings › algorithm` | Verlet. |
| ionmov = 24 | `ps › settings › algorithm` | Velocity Verlet; `ps › settings › thermodynamic-constraint › type` NVE. |
| ionmov = 8 | `ps › settings › thermodynamic-constraint › method` | Nosé-Hoover, `type` NVT; the integrator is Verlet. |
| ionmov = 12 or 13 | `ps › settings › thermodynamic-constraint › method` | User-specified terms under the entry's names: isokinetic (12); Martyna 1996 thermostat and barostat (13). |
| dtion | `ps › settings › computation-parameter` | The time step in atomic time units, 1 a.u. = 2.418884e-17 s as the entry states: convert to fs and say so. Default 100. |
| ntime | `ps › settings › computation-parameter` | The number of steps, unit dimensionless. |
| mdtemp | `minimal › computation › conditions › temperature` | Unit K, default 300 and 300: equal, one entry; different, entries with qualifiers Initial and Final (the temperature changes linearly). |

## Software

`minimal › computation › software › name` ABINIT, `role` Simulation code, `version` as the output's header prints
it.
