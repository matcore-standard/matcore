# Judgments

Three questions decide most of a record: where one computation ends and the next begins, which computation a
stored field belongs to, and when to write `Unknown`. The standard's notes on `minimal › computation` state the
rules; this file applies them to the cases that come up.

## Computation boundaries

A computation is a set of calculations that a reader can understand under one description: one method, one task,
one set of settings or one rule that sets them. Give a computation for calculations whose results are in the
dataset, or whose method or settings a reader needs to understand the data.

Keep together as one computation:

- calculations whose settings follow one rule, e.g. a k-point mesh set by a spacing. Give the rule, here
  `dft › settings › k-point-mesh › rule`, not each mesh;
- runs that differ only in the output requested. Each output is an entry of
  `minimal › computation › included-quantity`. The task is Single point when the computation gives
  energies, forces or stress only, or a ground state another computation starts from, e.g. the DFT run before GW; it
  is Property calculation when it gives any other property of its configurations, e.g. a single point and a
  Born-charge run of the same frames. The evaluations another computation requests of an interaction model stay
  Single point, whatever the model returns, e.g. charges;
- runs that differ only in imposed values, e.g. one MD protocol at 300 K and at 600 K. Give one entry of
  `minimal › computation › conditions` for each distinct set of values: 100 structures at those two temperatures
  give two entries, not two hundred;
- post-processing steps that serve one purpose, e.g. phonon modes and then a Raman spectrum, as one computation
  of method DP.

Split into separate computations:

- different methods. An MD run whose forces come from DFT is two computations: a DFT computation of task Single
  point, and a PS computation of task Dynamics naming it in `minimal › computation › input` with the role
  Interaction model;
- stages of one simulation whose method, settings or conditions differ, e.g. heating, equilibration and a
  quench, and whose data the dataset contains or depends on. Each stage names the stage before it with the role
  Initial configuration;
- a model's training, its evaluation and its use. A machine-learned interatomic potential trained in the record
  is a PIM computation of task Training; the PIM computation that evaluates it names the training with the role
  Parameters; an MD run names that evaluation with the role Interaction model.

A step that only prepares another and adds nothing a reader needs, e.g. a relaxation that fixes the cell for later
single points, may be left out; mention it in the description of the computation it prepares. An equilibration run
under the same settings as the production run that follows it, its data not stored, is such a step: say in the
production computation's description how long it ran, e.g. "after 20,000 steps of NPT equilibration under the same
settings", and give only the production run's step count as a parameter.

Inputs name what a computation's data cannot be understood without. The role says what flows in:

| What the computation takes from the other | Role |
|---|---|
| Energies and forces of the configurations it evaluates | Interaction model |
| Configurations it starts from or evaluates, with any carried-over state | Initial configuration |
| An electronic ground state, e.g. for GW | Starting point |
| Data a model is fitted to | Training data |
| A trained model's parameters | Parameters |
| Results from which it obtains a property | Source data |

An input from outside the record gives the other dataset's address in `minimal › computation › input › dataset`.

The calculation that produced the configurations a computation evaluates is always named, e.g. the machine-learned
MD run whose frames a DFT computation labels:

- when its output is published elsewhere, give that dataset's address in `minimal › computation › input › dataset`,
  with the role Initial configuration;
- otherwise make it a computation of the record and name it with the role Initial configuration. Write `Unknown` in
  the required strings its producer cannot give, leave out its optional Properties, give how its frames were chosen
  in `selection`, and list the stored positions as its included quantities.

Such an upstream computation is a full computation of the record, so the required Properties of its method section
apply too: a potential named as its Interaction model needs a `pim › settings` block with `model-type`,
`bonding-type` and `particle-style`, `Unknown` where its producer did not state them. In interview mode ask the person
before writing each `Unknown`.

A mention in the dataset's description is not enough: a reader needs to know how the configurations were sampled.

## Where a stored field belongs

A stored field belongs to the computation that produced its value. A generated structure's source file and its
position in that file are included quantities of the computation that generated it, not of the DFT computation
that later took it as input. A stored setting, e.g. the number of k-points of each calculation, is an included
quantity of the computation that used it, and the setting is still described in that computation's settings
block.

A row id or a timestamp has no scientific meaning: it goes in an `x-` member, or nowhere.

A value used only in post-processing, e.g. a temperature for transport coefficients, is a parameter of that
procedure, here `derived › settings › derived-property › calculation-parameter`, not a condition. A quantity a
simulation measures, e.g. the temperature of a microcanonical run, is a result, not a condition.

How the results kept in the dataset were chosen from all those produced goes in `minimal › computation › selection`.

## When to write Unknown

Write `Unknown` only for a required string whose information is not available to you. Before writing it, ask
whether the producers of the data can supply it; in interview mode, ask the person. An `Unknown` should remain
only for what was never recorded. That the standard accepts `Unknown` in a field does not make the field
unknowable: a process that creates a dataset decides most of these values before it runs.

The table names the strings of `minimal` that every record gives and that accept `Unknown`, and says when a party
responsible for the dataset can legitimately not know each one. Pipeline mode is a producer describing its own
work; the third column is someone describing a dataset after the fact.

| Property | Pipeline | Describing an existing dataset |
|---|---|---|
| `minimal › matcore › id` | Never: the producer or its organization assigns it. | Only when none was ever assigned, e.g. a 2019 dataset on a lab server, and the person's organization has no rule for minting one. |
| `minimal › matcore › record-author › name` | Never: whoever writes the record knows who that is. | Never. |
| `minimal › title` | Never: the producer names its dataset. | Never: whoever writes the record can always give a descriptive title. |
| `minimal › description` | Never. | Never: whoever can write the record can say what the dataset holds. |
| `minimal › creator › name` | Never: the pipeline's owners are known before it runs. | When nothing names the makers, e.g. an archive left by a former group member, with no README. |
| `minimal › license › identifier` | Never: publishing without a licence is a failure of the process, not missing information. | When the data carry no licence statement; the person describing them does not hold the rights and cannot choose one. |
| `minimal › computation › method-class`, `minimal › computation › method` | Never for the producer's own computations; for a computation another party ran, e.g. the upstream MD whose frames the producer labels, when that party did not say. | When only results survive, e.g. formation energies downloaded with no input files and no paper. |
| `minimal › computation › task` | As for the method: never for its own computations, and for another party's only when that party did not say. | Rarely: output files almost always show what a run did. |
| `minimal › computation › software › name` | As for the method, e.g. frames published without the code that made them. | As for the method. |

These strings never accept `Unknown`, through their pattern or format: `minimal › matcore › standard-version`,
`minimal › matcore › creation-date`, `minimal › creation-date`, `minimal › structure › label` and
`minimal › computation › label`.

Nor does `minimal › matcore › dataset-version`, a number. You write three of these yourself:
`minimal › matcore › standard-version` (the release you follow), `minimal › matcore › creation-date` (the day you
write the record) and the labels (names you choose). Ask the producer for the other two: `minimal › creation-date`
and `minimal › matcore › dataset-version`.

- A required string, including a required vocabulary Property such as `minimal › computation › task`, may be
  `Unknown`. So may `minimal › structure › material-component › formula`, when the composition is not available.
- A note that asks for a Property in a given case ("Give it when `type` is GW") makes it required there.
- An optional Property is left out, never `Unknown`.
- Numbers have no `Unknown` form, so a record missing a required number cannot be completed until someone supplies
  it; say so to whoever asked for the record.
- A value known only in part is written in prose, e.g. in a description or comment. `Unknown` stands for the
  whole value.

Never guess. A default, e.g. a code's default cutoff, is written only when the input leaves the variable unset and
the documentation of the version run states its value.
