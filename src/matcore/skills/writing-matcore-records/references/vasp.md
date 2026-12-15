# VASP

Source: https://www.vasp.at/wiki/index.php/The_VASP_Manual, read for version 6.6.1.

The wiki describes the current release, 6.6.1 by its Changelog when this table was read; a tag's page notes
where an older version differs.

Each row maps a VASP input to a MatCore Property. Each meaning and unit is taken from the tag's page on the VASP
Wiki, https://www.vasp.at/wiki/index.php/TAG, e.g. `.../ENCUT`. Where the page states no unit, the row says so:
take the unit from the run's output where it is printed, never assume it. A tag absent from the INCAR takes the
default its page gives; write the default only after reading it there.

A VASP run is one DFT computation. Its settings go in one `dft › settings` block naming it. An MD run
(IBRION = 0) is two computations: the DFT computation, task Single point, and a PS computation, task Dynamics,
naming it with the role Interaction model; the MD tags fill that PS computation's `ps › settings`.

## Task

| Input | Property | How |
|---|---|---|
| IBRION = -1, or NSW = 0 | `minimal › computation › task` | Single point. |
| IBRION = 1, 2 or 3 | `minimal › computation › task` | Optimization (relaxation). |
| IBRION = 0 | `minimal › computation › task` | Dynamics, on the PS computation. |
| IBRION = 5, 6, 7 or 8 | `minimal › computation › task` | Property calculation (phonons by finite differences or DFPT). |
| LCALCEPS = .TRUE. | `minimal › computation › task` | Property calculation: the ion-clamped static dielectric tensor, Born effective charges and piezoelectric tensor, computed as the self-consistent response to a finite electric field. Default .FALSE.. List each stored tensor as an included quantity. A single point of the same structures under the same settings, run beside it, is one computation with it, of task Property calculation. |
| LBERRY = .TRUE., LCALCPOL = .TRUE. | `minimal › computation › task` | Property calculation: the Berry-phase electronic polarization of an insulator. The wiki marks LBERRY deprecated in favour of LCALCPOL. Default .FALSE.. |
| ISIF | `minimal › computation › conditions › cell` | ISIF 0-2 keep the cell fixed: give it as a condition. ISIF 3 and above move the cell, which is then a result, not a condition. |

## Electrons

| Input | Property | How |
|---|---|---|
| POTCAR | `dft › settings › core-electron-treatment › type` | Frozen core. |
| POTCAR, each block | `dft › settings › core-electron-treatment › pseudopotential-or-paw` | One entry per block, in POSCAR's species order. `species` the element; `number-of-valence-electrons` the block's ZVAL; `type` as the block states it. |
| POTCAR file | `dft › settings › core-electron-treatment › pseudopotential-or-paw › file › checksum` | A checksum of each block's file, a list of `algorithm` and `value`, e.g. SHA256. Give the name and checksum, never the contents. |
| ENCUT | `dft › settings › wavefunction-representation › kinetic-energy-cutoff` | Unit eV. Default: the largest ENMAX of the POTCAR. `dft › settings › wavefunction-representation › type` is Plane waves. |
| PREC | `dft › settings › comment` | PREC sets defaults, e.g. for ENCUT and the FFT grids. Give the resulting values in their Properties, and PREC itself in a comment. |
| GGA | `dft › settings › xc-functional › name` | PE is PBE, PS is PBEsol, RP is RPBE, RE is revPBE, 91 is PW91; `type` GGA. CA, PZ and PW92 are LDA. Default: the functional of the POTCAR. |
| METAGGA | `dft › settings › xc-functional › name` | The tag's value, e.g. SCAN, R2SCAN; `type` Meta GGA. |
| LHFCALC = .TRUE. | `dft › settings › xc-functional › type` | Hybrid. With no other hybrid requested, VASP uses PBE0. |
| HFSCREEN | `dft › settings › xc-functional › xc-parameter` | Unit 1/angstrom. 0.2 with GGA = PE is HSE06; give `name` HSE06 and the screening as a parameter. |
| ISPIN = 2 | `dft › settings › calculation-physics` | Collinear spin polarization. |
| LNONCOLLINEAR = .TRUE. | `dft › settings › calculation-physics` | Noncollinear spin polarization. |
| LSORBIT = .TRUE. | `dft › settings › calculation-physics` | Spin-orbit coupling (it also sets LNONCOLLINEAR). |
| LDAU = .TRUE. | `dft › settings › calculation-physics` | On-site correlation. The U values (LDAUU, LDAUJ) go in `dft › settings › comment`. |
| IVDW | `dft › settings › dispersion-correction` | 1 or 10 is D2; 11 is D3; 12 is D3(BJ); 13 is D4; 2 or 20 is TS; 202 is MBD. Also give `dft › settings › calculation-physics` Van der Waals. Other values: the IVDW page's name, as a user-specified term. |
| MAGMOM | `dft › settings › initial-magnetic-moment` | One entry per species. The page states no unit. |
| NELECT | `minimal › computation › conditions › net-charge` | Only when set. The charge is the POTCAR's valence count (the sum of ZVAL over the atoms) minus NELECT, in unit e. |

## Brillouin zone

| Input | Property | How |
|---|---|---|
| KPOINTS, mode G | `dft › settings › k-point-mesh › type` | Regular gamma-centered; the three integers in `dft › settings › k-point-mesh › number-of-points`. |
| KPOINTS, mode M | `dft › settings › k-point-mesh › type` | Regular shifted (Monkhorst-Pack); the integers in `dft › settings › k-point-mesh › number-of-points`. |
| KPOINTS, explicit list | `dft › settings › k-point-mesh › type` | Irregular. |
| KPOINTS, mode Auto (length Rk) | `dft › settings › comment` | The page states no unit for Rk. Give the rule N = int(max(1, Rk·b + 0.5)) and Rk in a comment. |
| KSPACING | `dft › settings › k-point-mesh › rule` | `type` Spacing, unit 1/angstrom, `convention` 2pi included (N = ceiling of 2π·b over KSPACING, with b the reciprocal vector's length 1/a). Give it instead of `number-of-points`. |
| KGAMMA | `dft › settings › k-point-mesh › type` | With KSPACING: .TRUE. (the default) is Regular gamma-centered, .FALSE. is Regular shifted. |
| ISMEAR | `dft › settings › smearing › type` | 0 is Gaussian; -1 is Fermi-Dirac; N > 0 is Methfessel-Paxton, its order N in `dft › settings › smearing › parameter`; -4 is None - tetrahedron; -5 is None - Blöchl-corrected tetrahedron. Default 1. |
| SIGMA | `dft › settings › smearing › width` | Unit eV. Default 0.2. Not a temperature: never a condition. |

## Convergence

NCORE, how many MPI ranks work on one band, is left out: it sets how the work is shared, not what is computed.

| Input | Property | How |
|---|---|---|
| EDIFF | `dft › settings › self-consistent-field-convergence › tolerance` | An object `{"criterion": "Energy", "value": 1e-6, "unit": "eV"}`: `criterion` sits inside `tolerance`. Default 1e-4. |
| EDIFFG > 0 | `dft › settings › relaxation-tolerance-energy` | Task Optimization only. The page states no unit. |
| EDIFFG < 0 | `dft › settings › relaxation-tolerance-forces` | Its absolute value. Task Optimization only. The page states no unit. |
| ALGO | `dft › settings › self-consistent-field-convergence › method-diagonalization` | A list, e.g. `["Davidson method"]`. Normal (the default) is Davidson method; Fast is Davidson then RMM-DIIS, `["Davidson method", "RMM-DIIS"]`; VeryFast is RMM-DIIS; All or Conjugate is Conjugate gradient. Other values: in a comment. |
| LREAL | `dft › settings › comment` | Whether the projection operators are evaluated in real space (.TRUE., Auto, On) or reciprocal space (.FALSE., the default). Real-space evaluation adds a small error, so give its value. |
| IMIX = 4 | `dft › settings › self-consistent-field-convergence › method-density` | Broyden mixing when WC = 0, Pulay mixing when WC > 0. |

## Molecular dynamics (the PS computation)

| Input | Property | How |
|---|---|---|
| POTIM | `ps › settings › computation-parameter` | The time step, unit fs. |
| NSW | `ps › settings › computation-parameter` | The number of steps, unit dimensionless. |
| TEBEG, TEEND | `minimal › computation › conditions › temperature` | Unit K. Equal: one entry. Different: entries with qualifiers Initial and Final. |
| MDALGO, SMASS | `ps › settings › thermodynamic-constraint` | MDALGO 1 Andersen thermostat; 2 Nosé-Hoover; 3 Langevin; 4 Nosé-Hoover chain; 5 CSVR; 13 Multiple Andersen thermostats. With MDALGO 0, SMASS = -3 is NVE and SMASS ≥ 0 is Nosé-Hoover. |
| MDALGO | `ps › settings › algorithm` | The integrator, as the wiki's page on time-propagation algorithms tabulates it: MDALGO 0, 3 and 4 Velocity Verlet; 1, 2, 5 and 13 Leap frog. The table labels Multiple Andersen 5, which the MDALGO page numbers 13. |
| POSCAR velocities, or TEBEG | `ps › settings › initialization` | Without velocities in the POSCAR, VASP draws them from a Maxwell-Boltzmann distribution at TEBEG. |

## Software

`minimal › computation › software › name` VASP, `role` Simulation code, `version` as the run's output prints it.
