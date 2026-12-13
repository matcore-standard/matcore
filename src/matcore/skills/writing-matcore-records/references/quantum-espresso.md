# Quantum ESPRESSO (pw.x)

Source: https://www.quantum-espresso.org/Doc/INPUT_PW.html, read for version 7.5.

Each row maps a pw.x input to a MatCore Property. Each meaning and unit is taken from the pw.x input description,
https://www.quantum-espresso.org/Doc/INPUT_PW.html (version 7.5). A quantity whose unit the page does not state
is in Rydberg atomic units, as its introduction says: energies in Ry, lengths in bohr. A variable absent from the input takes the default the page gives.

A pw.x run is one DFT computation, its settings in one `dft › settings` block naming it. An MD run
(calculation md or vc-md) is two computations: the DFT computation, task Single point, and a PS computation, task
Dynamics, naming it with the role Interaction model.

## Task

| Input | Property | How |
|---|---|---|
| calculation = 'scf' (the default) | `minimal › computation › task` | Single point. |
| calculation = 'nscf' or 'bands' | `minimal › computation › task` | Property calculation, e.g. a band structure. Often one stage of the computation that ran the scf; see judgments.md. |
| calculation = 'relax' or 'vc-relax' | `minimal › computation › task` | Optimization. With 'relax' the cell is fixed: give it in `minimal › computation › conditions › cell`. |
| calculation = 'md' or 'vc-md' | `minimal › computation › task` | Dynamics, on the PS computation. |
| ion_dynamics, cell_dynamics | `dft › settings › comment` | The minimizer of a relaxation (e.g. bfgs) has no DFT Property; give it in a comment. |

## Electrons

| Input | Property | How |
|---|---|---|
| ATOMIC_SPECIES | `dft › settings › core-electron-treatment › pseudopotential-or-paw` | One entry per species: `name` the file name, `species` the element, `type` as the file states it. |
| pseudopotential file | `dft › settings › core-electron-treatment › pseudopotential-or-paw › file › checksum` | A checksum of each file, a list of `algorithm` and `value`, e.g. MD5 or SHA256. |
| (none) | `dft › settings › core-electron-treatment › type` | Frozen core. |
| ecutwfc | `dft › settings › wavefunction-representation › kinetic-energy-cutoff` | Unit Ry. Required by pw.x. `dft › settings › wavefunction-representation › type` is Plane waves. |
| ecutrho | `dft › settings › wavefunction-representation › charge-density-cutoff` | Unit Ry. Default 4 × ecutwfc. |
| input_dft | `dft › settings › xc-functional › name` | E.g. PBE. Default: the functional of the pseudopotential files. Give the functional alone, without a dispersion or Hubbard correction. |
| nspin = 2 | `dft › settings › calculation-physics` | Collinear spin polarization. |
| noncolin = .true. | `dft › settings › calculation-physics` | Noncollinear spin polarization. |
| lspinorb = .true. | `dft › settings › calculation-physics` | Spin-orbit coupling. |
| HUBBARD card | `dft › settings › calculation-physics` | On-site correlation. The U values (eV) and projector go in `dft › settings › comment`. |
| vdw_corr | `dft › settings › dispersion-correction` | grimme-d2 is D2; grimme-d3 is D3; ts is TS; mbd is MBD; xdm as a user-specified term. Also give `dft › settings › calculation-physics` Van der Waals. |
| starting_magnetization | `dft › settings › initial-magnetic-moment` | Only for a value whose absolute value is at least 1, which pw.x reads as a moment. A value between -1 and 1 is a fraction of the valence electrons: give it in `dft › settings › comment`. |
| tot_charge | `minimal › computation › conditions › net-charge` | Only when set. Unit e: +1 means one electron missing. |
| mixing_mode = 'plain' | `dft › settings › self-consistent-field-convergence › method-density` | Broyden mixing. |
| diagonalization | `dft › settings › self-consistent-field-convergence › method-diagonalization` | david (the default) is Davidson method; cg is Conjugate gradient. Other values as user-specified terms. |

## Brillouin zone

| Input | Property | How |
|---|---|---|
| K_POINTS automatic | `dft › settings › k-point-mesh › number-of-points` | nk1 nk2 nk3. |
| K_POINTS automatic, sk1 sk2 sk3 | `dft › settings › k-point-mesh › shift` | Each 1 (a shift of half a grid step) is 0.5; each 0 is 0. All 0: `dft › settings › k-point-mesh › type` Regular gamma-centered, as the bundled example dft-relaxation-in2ses4 gives it; otherwise Regular shifted. |
| K_POINTS gamma | `dft › settings › k-point-mesh › number-of-points` | [1, 1, 1], type Regular gamma-centered. |
| K_POINTS tpiba or crystal | `dft › settings › k-point-mesh › type` | Irregular (a list). |
| occupations = 'fixed' | `dft › settings › smearing › type` | None. |
| occupations = 'tetrahedra' | `dft › settings › smearing › type` | None - Blöchl-corrected tetrahedron. |
| occupations = 'smearing', smearing | `dft › settings › smearing › type` | gaussian is Gaussian; methfessel-paxton (m-p, mp) is Methfessel-Paxton; marzari-vanderbilt (cold, m-v, mv) is Marzari-Vanderbilt; fermi-dirac (f-d, fd) is Fermi-Dirac. Default gaussian. |
| degauss | `dft › settings › smearing › width` | Unit Ry. Not a temperature: never a condition. |

## Convergence

| Input | Property | How |
|---|---|---|
| conv_thr | `dft › settings › self-consistent-field-convergence › tolerance` | `criterion` Energy, unit Ry. Default 1e-6. |
| etot_conv_thr | `dft › settings › relaxation-tolerance-energy` | Unit Ry. Default 1e-4. Task Optimization only. |
| forc_conv_thr | `dft › settings › relaxation-tolerance-forces` | Ry/bohr, which Annex U lacks: give half the value in hartree/bohr (1 Ry = 0.5 hartree), and say so in a comment. Default 1e-3 Ry/bohr. |
| press_conv_thr | `dft › settings › relaxation-tolerance-stress` | Unit kbar. Default 0.5. vc-relax only. |
| press | `minimal › computation › conditions › stress` | Target pressure p in kbar, written as the stress [-p, -p, -p, 0, 0, 0] (tension positive). |

## Molecular dynamics (the PS computation)

| Input | Property | How |
|---|---|---|
| dt | `ps › settings › computation-parameter` | The time step in Rydberg atomic units, 1 a.u. = 4.8378e-17 s as the page states. Convert to fs and say so in the parameter's description. Default 20. |
| nstep | `ps › settings › computation-parameter` | The number of steps, unit dimensionless. Default 50 for md. |
| ion_dynamics | `ps › settings › algorithm` | verlet (the default for md) is Verlet; velocity-verlet is Velocity Verlet. |
| ion_temperature | `ps › settings › thermodynamic-constraint › method` | nose is Nosé-Hoover; berendsen is Berendsen thermostat; andersen is Andersen thermostat; svr is CSVR; rescaling, rescale-v and rescale-T are Velocity rescaling. not_controlled (the default) is `ps › settings › thermodynamic-constraint › type` NVE. |
| tempw | `minimal › computation › conditions › temperature` | Unit K. Default 300. |

## Software

`minimal › computation › software › name` Quantum ESPRESSO, `role` Simulation code, `version` as the output's
header prints it.
