# 0089 — The validator, the viewer and the database of MatCore records

Date: 2026-11-29. Status: accepted. Decided by: Ellad Tadmor. Settles the contents of the `matcore` package that 0000 and 0006 left open (status step 9).

## Context
0000 decided that the tools are one Python package, run in the browser through Pyodide, on a static site; 0006 named the package `matcore`. What the package contains, and how a database of records fits, was left PROPOSED, NOT DECIDED.

The human asked for:
- a validator usable from the command line and from a viewer;
- a viewer and editor of a record, with:
  - upload of a file or of a bundled example (e.g. a DFT relaxation, a PS thermal conductivity, AIMD);
  - a left panel with a graph of the record's main parts, for navigation;
  - a right panel with the JSON, highlighted and editable;
  - validation on load and on an Evaluate button, with errors highlighted;
  - download of the edited file;
- a database of records with a Model Context Protocol (MCP) interface for agents, usable by an organization for its own data and as a national or international index of records.

Facts checked on 2026-11-29:
- the PyPI names `matcore` and `matcore-db` are free;
- Pyodide 0.27.7 ships jsonschema 4.21.1, rpds-py, referencing and pyyaml;
- the Python MCP SDK is the PyPI package `mcp`;
- MongoDB Community is licensed under the Server Side Public License v1 (its repository's LICENSE-Community.txt).

A record describes a dataset, not its rows (§1.2). An organization therefore holds thousands of records, and an index of all published ones perhaps hundreds of thousands.

## Decision
1. **Delivery.** One pure-Python package, `matcore`, published on PyPI. The same viewer is also a page of the MatCore site.
   - The site's viewer validates in the browser through Pyodide, in a Web Worker, so nothing leaves the user's machine.
   - `matcore view` serves the same page locally. It validates with the installed Python through a local HTTP endpoint, offline.
2. **Package contents:**
   - the validator;
   - the generated JSON Schema of every released version of the standard;
   - whole-record examples;
   - a command line (`matcore validate`, `matcore view`);
   - the viewer's built files.

   The package has its own semantic version. A tools release never changes the standard's version (0085).
3. **The validator.**
   - It validates a record against the JSON Schema of the `standard-version` the record names, and warns when a newer version exists.
   - It adds the checks a JSON Schema cannot make:
     - labels that name a structure or computation the record lacks;
     - formula grammar (0034);
     - open terms reported as user-specified, and near-misses as possible typos (0013);
     - Annex I check digits;
     - `x-gnu:` expressions;
     - the qualifier rules of `chemical-potential`, per species;
     - a count of `Unknown` values.
   - Each finding gives:
     - its JSON pointer;
     - a severity: error, warning or info;
     - the rule it applies, naming its decision record or Property;
     - a message.
   - The command line prints the findings, or emits them as JSON.
   - Checks shared with the repository's own scripts (formula grammar, units, identifiers) move into the package, and `scripts/` calls them, so each rule has one implementation.
4. **The viewer.**
   - **Left panel:** a graph drawn with Cytoscape.js and a dagre layout.
     - Nodes: the dataset, each structure, each computation, each method settings block, and each outside dataset named by `input › dataset`.
     - Edges: input links labelled by role, `structure-label` and `computation-label`.
     - Clicking a node shows its JSON; a node with findings carries a badge.
   - **Right panel:** CodeMirror 6 with JSON highlighting. Findings are shown in place, mapped from their JSON pointers, and listed below the editor.
   - **Actions:**
     - Upload, by file picker or drag and drop.
     - An examples menu.
     - Evaluate, which validates.
     - Download of the edited file.
   - Validation runs when a file is loaded and when Evaluate is clicked.
   - The JavaScript is built by esbuild from pinned npm dependencies into the package's data. The build runs in CI.
5. **One viewer on the site.** The site has one copy of the viewer, updated with each package release and kept outside the versioned standard pages. A record is validated against its own version (item 3), so one copy serves every version.
6. **Examples.**
   - About eight whole records, each drawn from a real published dataset where one exists:
     - DFT relaxation;
     - PS thermal conductivity;
     - AIMD;
     - MLIP training followed by MD;
     - GW;
     - phase field;
     - a Raman spectrum (DP);
     - a GC interface.
   - They ship in the package, appear in the viewer's menu, and are validated in CI.
   - The standard's per-section examples in `examples/` stay as they are.
7. **The database is a separate distribution, `matcore-db`**, depending on `matcore`.
   - It lives in this repository as a second package of a uv workspace (0000 allows a split later).
   - It is separate because `matcore` must stay light enough for Pyodide, while the database needs server dependencies and the MCP SDK.
8. **Storage.**
   - SQLite (JSON1, FTS5) for local use, needing no server.
   - PostgreSQL (JSONB, full-text search) for a shared server, added when a deployment needs it.
   - Each record is stored whole, keyed by `matcore › id` and `dataset-version`.
   - Index tables are derived at ingest:
     - elements parsed from formulas;
     - method-class, method and task;
     - conditions converted to SI with Annex U's factors;
     - software;
     - creators and their identifiers;
     - licenses and access;
     - links to other records and datasets.

   MongoDB is not adopted, for four reasons:
   - the records are few and small;
   - every useful query (ranges across units, elements, links between records) needs derived fields in any store;
   - it needs a server even for one user;
   - SSPL v1 is not an Open Source Initiative licence.

   A graph database is not adopted either: the links between records are few, and SQL queries them.
9. **The MCP server.**
   - Read-only by default. Its tools: search (full text with filters), get a record, get one computation of a record, find related records, list the facets, and validate a record.
   - Adding records is a separate tool, off by default.
   - It runs on the agent's machine (stdio) for local use, and over HTTP for a shared server.
10. **The index of published records** runs the same software as a registry. It:
    - waits for the decision on how MatCore ids are assigned (0084);
    - holds only records their owners publish to it;
    - respects `access` and `handling-restriction`.
11. **Order of work**, one or more pull requests per step:
    1. the validator and the package, published on PyPI;
    2. the whole-record examples;
    3. the viewer, locally, then on the site;
    4. the local database and the MCP server;
    5. the PostgreSQL profile;
    6. the index of published records.

    Parsers of code output (VASP, Quantum ESPRESSO, LAMMPS) remain PROPOSED, NOT DECIDED, after step 2.

## Consequences
- `pyproject.toml` gains a `[build-system]` and becomes a uv workspace with the packages `matcore` and `matcore-db`. The repository's own checks call the package.
- CI builds the viewer, tests both packages, validates the whole-record examples, and publishes the viewer page with each package release.
- No change to the standard; no version of the standard follows from this ruling.
- PROPOSED, NOT DECIDED:
  - whether the viewer also offers a form-based editor;
  - whether the database accepts other serializations once the standard has them;
  - the registry's protocol for publishing records (push or harvest).

## Amendment (2026-11-29, before the second pull request of step 1)
Two points came up in planning the checks a JSON Schema cannot make:
1. **Each release is bundled whole** (amends items 2 and 3).
   - The checks need more than the JSON Schema: open terms, terms that depend on a sibling, identifier schemes and the properties that hold labels.
   - They need these as of the version a record names. Only the standard's own files hold them for 0.8.0–0.10.0.
   - The package therefore holds, for each release from 0.8.0, that tag's `schema/` files and its JSON Schema, unchanged, in `src/matcore/releases/X.Y.Z/`. This replaces `src/matcore/schemas/X.Y.Z.json`.
   - A release commit copies them there, and a test fails otherwise.
   - The alternative, carrying the terms as annotations in future JSON Schemas, was declined: it gives no term checks for 0.8.0–0.10.0 records.
2. **`x-gnu:` units are checked by GNU Units where it is installed** (amends item 3).
   - Nothing from GNU Units is bundled. Its database, `definitions.units`, is licensed GPL-3.0-or-later, and bundling it, or a list drawn from it, was judged by the human to require the package to be distributed under the GPL.
   - The validator looks for the program as `gunits`, then `units`, and uses it only if its `--version` names GNU Units. macOS ships a different `units`.
   - When found, it checks each `x-gnu:` expression with it and reports an expression GNU Units rejects as an error. An installed version other than 2.23, the one Annex U Rule 4 pins, is noted.
   - Otherwise, and always in the browser, each `x-gnu:` unit is reported as unchecked (info).

## Second amendment (2026-11-29, before the viewer's pull request)
**The viewer's built JavaScript is committed** (amends item 4's "The build runs in CI").
- esbuild bundles `viewer/` into `src/matcore/viewer/static/`, and the bundle is committed, as the generated pages of the site are.
- CI rebuilds it from the pinned lock file and fails if the committed copy is stale.
- The Python package therefore builds and installs without Node.js, and a wheel never depends on what CI built.

## Third amendment (2026-11-29, before the site viewer's pull request)
Decided by the human after the alternatives were explained (amends items 1 and 5):
1. **Pyodide is loaded from the jsDelivr CDN**, at a pinned version (`cdn.jsdelivr.net/pyodide/vX/full/`), the distribution Pyodide's documentation gives.
   - The record never leaves the browser; the visitor's browser contacts jsDelivr for code only.
   - The viewer works only while jsDelivr is reachable.
   - Self-hosting Pyodide on gh-pages was declined: some 15–20 MB per viewer update, every copy kept in the branch's history.
2. **The matcore wheel is deployed beside the page.** The package release workflow (tag `matcore-vX.Y.Z`) builds the wheel it uploads to PyPI and deploys the same wheel with the page; the worker installs it from there with micropip.
   - The page and the validator therefore come from one tag, and the site does not wait for the PyPI upload.
   - jsonschema's format-checking packages that Pyodide does not ship come from PyPI through micropip.
   - Installing matcore from PyPI by version was declined.
3. **The viewer page has a top-level menu entry**: Home · About · Standard · Viewer · Contact (amends 0008's menu). Released versions' pages gain it with the next release of the standard (0085).

Consequence: the site's viewer first appears with the next package release (0.2.0); matcore 0.1.0 holds neither the examples nor the viewer.

## Fourth amendment (2026-11-30, from the human's review of the live viewer)
Decided by the human after a proposal (amends the third amendment, item 3):
1. **The site's viewer is a page of the site**, `docs/viewer.md`, so it shows the site's menu, header and footer. The menu entry Viewer names that page instead of the address of `viewer/`.
   - The page holds only an empty container and loads the script, style sheet, worker and wheel from the unversioned `viewer/` folder at the site's root, which the package release workflow still replaces. Each version's page therefore runs the viewer of the latest package release.
   - The script builds its whole interface inside the container, so the site's page and the package's own page (`matcore view`, which has no site around it) hold the same markup.
   - The script finds the wheel in `viewer/site.json`, written by the release workflow; without that file it calls the local server.
   - `viewer/index.html` stays, a page of its own without the site's menu.
2. **The interface** (decided with item 1): the graph runs top to bottom in a narrow column, the dataset linked to its structures, with a legend of node kinds, edge styles and finding borders; the JSON opens with every top-level section folded, a click opening one level, and a jump to a node or finding unfolding the path to it; a key the standard defines at its place is bold black, any other key (an `x-` member, its contents, or a name the JSON Schema reports as unexpected) bold purple; a finding marks the value itself when the value is a number, string, boolean or null, and the key of an object or array; an unexpected name is reported at its own key.

Consequence: until the next package release, the dev site's Viewer page loads the 0.2.0 script, which does not build its interface; the page is blank until then.

Changed in review 2026-11-30 (the human, on a local copy of the deployed site, before the 0.3.0 tag): keys are coloured, not bold (black for the standard's, purple for the record's own), bold hurting readability; the line "Click on graph elements to navigate JSON." stands above the graph; on the site's page the menu keeps the place it has on every other page, the viewer alone reaching right into the margin; a click on a node or a finding puts the cursor at its place without selecting text (a selection made the editor highlight every other `{`); the graph is drawn at 80–100% of full size, shrunk to fit the column's width but no further, in a column of 40% with the legend in two columns.

## Fifth amendment (2026-12-15, before the first pull request of step 4)
Decided by the human (amends item 7 and the Consequences' uv workspace):

**`matcore-db` lives in its own repository, `matcore-standard/matcore-db`.**
- 0090's second amendment made the database a server: authentication by static tokens or OAuth, SQLite and PostgreSQL, an ingest endpoint, deployment by each organization. That is application code with its own dependencies, security surface and release pace.
- It reads the standard only through `matcore`, which carries every release whole (first amendment, item 1). Nothing in it needs to change in the same commit as the standard or the validator.
- The standard, the `matcore` package and the site stay together in this repository, since each change to one is checked against the others in one pull request.

Consequences:
- This repository does not become a uv workspace; `pyproject.toml` keeps the one package `matcore`.
- `matcore-db` depends on `matcore` from PyPI, with a lower bound on the version whose API it uses. A feature it needs from `matcore` is added here first and released.
- Its code is licensed Apache-2.0, as this repository's code is.
- Rulings on what the database does (0090 and its amendments) stay in this repository's `docs/decisions/`, as do any later ones that touch the standard or `matcore`. Its own implementation choices are recorded in its repository.
- The human creates the repository.
