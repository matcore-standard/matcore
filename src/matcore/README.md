# matcore

Tools for MatCore metadata records. MatCore (Material Core Metadata) is a reporting standard for the metadata of
computational materials science datasets.

The package validates a record and opens it in a viewer where you can edit and save it. It carries example records,
all but one drawn from published datasets, and a skill that teaches coding agents to write records.

## Validate

The validator checks a record against the version of the standard the record names, from 0.8.0 on:

- the record's JSON Schema: structure, types, shapes, values and units;
- the checks a JSON Schema cannot make:
  - labels that name no structure or computation of the record;
  - a method section's settings block naming a computation of another method, e.g. a `dft` block naming an ML
    computation;
  - a computation whose method has a section but which no block of that section names;
  - chemical formulas;
  - identifier check digits;
  - terms outside a vocabulary, as user-specified values or possible typos;
  - a `dataset-version` that is not 1 plus the number of Version update events;
  - a chemical potential's qualifiers;
  - each `Unknown` value;
  - `x-gnu:` units, when GNU Units is installed, and an `x-gnu:` unit that Annex U already has.

```bash
pip install matcore
matcore validate record.json
matcore validate --json record.json
```

Each finding gives its JSON pointer, a severity (error, warning or info), the rule it applies and a message. The
command exits with status 1 when any finding is an error.

In Python:

```python
import json
from matcore import validate

for finding in validate(json.load(open('record.json'))):
    print(finding.pointer, finding.severity, finding.message)
```

## View

```bash
matcore view record.json
```

This opens the viewer in your browser, served from your own machine. On the left, a graph shows the record's
structures, computations and settings blocks, and how they link, with a legend below it; click one to jump to its
JSON. On the right, you can edit the record, which opens with only its sections showing and unfolds one level per
click. Keys are black where the standard defines them and purple where they are the record's own. Findings are
marked in place and listed below the editor. You can also load an example or upload a file and re-check with Evaluate;
without a file, the viewer opens empty.

Save writes the record back to `record.json`, whatever its findings. A file you upload is written back too in
Chrome and Edge, which let a page write to a file you opened (the browser asks you first). In other browsers, and
for an example, Save downloads a copy under the file's name.

The same viewer runs on the MatCore site, under Viewer in its menu, and on a page of its own at
https://matcore-standard.github.io/matcore/viewer/. There it validates in your browser, and the record never leaves
your machine.

## Examples

Nine whole records come with the package, among them a DFT relaxation, a thermal conductivity from molecular
dynamics, GW and a phase-field benchmark:

```bash
matcore examples
matcore example dft-relaxation-in2ses4 > record.json
```

In Python, after `from matcore import examples`, `examples.names()` lists them and `examples.load(name)` returns one,
parsed.

## Skill for agents

The package carries an Agent Skill, writing-matcore-records, that teaches a coding agent to write a record: from
a pipeline's code, or with a person from a dataset's input files. It covers VASP, Quantum ESPRESSO, LAMMPS and ABINIT
inputs. Copy it to the folder your agent reads skills from:

```bash
matcore skill install ~/.claude/skills    # Claude Code, for all your projects
matcore skill install .claude/skills      # Claude Code, for this project
matcore skill install ~/.agents/skills    # Codex
```

An existing copy is left alone; after upgrading the package, install again with `--force`.

## Licences

All code in this package is licensed under Apache-2.0. The bundled releases of the standard (matcore/releases/) are
data licensed under CC BY 4.0. See https://matcore.org for the standard. The viewer's viewer.js bundles JavaScript
libraries under the MIT licence; their notices are in matcore/viewer/static/THIRD-PARTY-LICENSES.txt.
