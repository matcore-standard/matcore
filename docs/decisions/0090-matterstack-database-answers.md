# 0090 — A dataset version's revision, the storage of matcore-db, and a skill for writing records

Date: 2026-12-02. Status: accepted. Decided by: Ellad Tadmor. Amends 0089 items 8, 10 and 11. Changes the standard (item 1).

## Context
Before building `matcore-db` (0089 step 4), Matterstack was asked how it would use the package (questions D1–D10). Its answer, received 2026-12-01, describes the system around it:
- rows and files in S3 as Iceberg tables, a dataset version being an Iceberg snapshot with a tag;
- one ingest service that validates each version and writes its MatCore record;
- a row index of its own, for questions about rows; MatCore records answer questions about datasets;
- no dependence on services found only in AWS, so the archive can move;
- restricted data, if any, in a separate enclave with its own catalog.

It asked three things:
1. how a record points at one table of a catalog at one tag, since `dataset-location` gives only `repository`, `doi` and `link`;
2. whether `matcore-db` can read and write its records and index by URL through a library for several storage backends, depend on no AWS service, and build its index from a directory or bucket of records;
3. two Agent Skills shipped with `matcore`: one for writing a pipeline's record emitter, one for helping a person describe a dataset, sharing one reference file of judgments.

It also asked that ingest be idempotent per `(id, dataset-version)`, that a record with an error be refused, that every version be kept, that `x-` members be stored and searched but not indexed, and that a public index never ingest a restricted record or one with a `handling-restriction`.

## Decision
1. **`dataset-location` gains an optional `revision`**, after `link`: "The tag, snapshot or commit under which the repository holds this version of the dataset." It is a string, as `software › revision` is.
   - `link` names the repository or table; `revision` names the version within it, e.g. an Iceberg tag, a git tag or commit, a Hugging Face revision.
   - It changes the standard without breaking a record, and is released with the next minor version.
   - No other change is needed for links between records: an input from another record's dataset gives that record's address in `input › dataset`, which its description already allows (0086 item 3). `matcore-db` keeps every record at a known address, so such links resolve without waiting for the decision on how ids are assigned (0084).
2. **Storage of `matcore-db`** (amends 0089 item 8).
   - SQLite only. PostgreSQL is deferred until a deployment needs it; 0089 step 5 waits until then.
   - Records and the index are read and written by URL through fsspec. Backends such as S3 (s3fs) are optional extras; the package depends on no service of one cloud provider.
   - The records are the source; the index is derived from them and can be rebuilt from a directory or bucket of record files.
   - One process writes: it updates a local copy of the index and uploads the whole file.
   - `x-` members are stored with the record and found by full-text search; they are not indexed.
3. **Ingest** (amends 0089 item 8).
   - A record with a validation error is refused; its warnings and notes are stored with it.
   - Every `dataset-version` is kept.
   - Ingesting the same record again under the same `(id, dataset-version)` changes nothing. A different record under a pair already stored is refused, since a published version does not change (0087 item 1, C1).
4. **The index of published records** (amends 0089 item 10) never ingests a record whose `access › right` is `restricted` or which has a `handling-restriction`. Filtering such records at query time is not enough.
5. **One Agent Skill for writing records**, shipped in the `matcore` package (amends 0089 items 2 and 11).
   - It has two modes, as Matterstack's two requests: writing the code that emits a pipeline's record; and helping a person describe a dataset from its files.
   - Both modes load the same reference files, so the judgments they share cannot drift: where one computation ends and the next begins, which computation a stored field belongs to (0087 item 12, amended), and when to write `Unknown` (§1.3).
   - Tables of which input file sets which Property are given per code (VASP, Quantum ESPRESSO, LAMMPS first), each entry traced to the code's own documentation.
   - A test ties it to the current release, as for the examples (0086 item 15).
   - It is written after the first version of `matcore-db`: 0089 item 11 gains it as a step after step 4.

## Consequences
- schema/minimal.yaml gains `dataset-location › revision`; the JSON Schema and the minimal page are regenerated; the examples are reviewed (0012). The next release's entry lists it.
- `matcore-db` is built to items 2–4; its pull requests test each rule.
- The skill follows the Open Agent Skills specification.
- PROPOSED, NOT DECIDED:
  - the MCP tools Matterstack asks for (D7): list a dataset's versions, compare two versions, follow `input` links across records in both directions, return a computation's `included-quantity` entries;
  - the validator rule that a method section's settings block names only computations of that method (Matterstack agrees to it);
  - how the skill is installed from the package, and its name;
  - Matterstack's request (D9) that the rule for MatCore ids allow an organization's own prefix, for the decision on how ids are assigned (0084).

## Amendment (2026-12-02, from Matterstack's message of the same day)
Decided by the human after a proposal (amends item 3).

Matterstack raised a case item 3 blocks: the data of a version are final, but its record is wrong or incomplete, e.g. a 2π convention given as `Unknown` and answered later by the producer. A new dataset version would show two versions with identical data; leaving the record uncorrected keeps `Unknown` for a known fact.

The standard already covers the case. `provenance › event-type` has the term Metadata update, a change to the metadata and not to the dataset, which keeps `dataset-version` (its note). No change to the standard follows.

1. **A corrected record is a new revision of the record** under the same `(id, dataset-version)`. `matcore-db` accepts a different record under a stored pair when:
   - its provenance holds one more Metadata update or Admin update event than the stored record's, and no more Version update events; and
   - its `matcore › creation-date` is later than the stored record's.

   Otherwise the record is refused, as before. Ingesting a record identical to a stored revision still changes nothing.
2. **Revisions are kept.** `matcore-db` numbers each pair's revisions from 1 in the order it stores them, serves the latest by default, and reports which revision it served. An earlier revision can be asked for by number.
3. **Only the key is closed to correction.** A correction cannot change `id` or `dataset-version`. Whether the data changed cannot be checked from the record; the record's author answers for choosing Metadata update over Version update.
4. **Links name the version, not the revision.** An address that `input › dataset` gives for another record names its dataset version, and `matcore-db` resolves it to the latest revision. A correction therefore breaks no link.
5. **Interim name for `revision`.** Until the release that adds `dataset-location › revision` (item 1), a record gives the tag in an `x-revision` member of each `dataset-location` entry (0079), so that moving to the release renames the member.

## Second amendment (2026-12-06, from Matterstack's message of the same day)
Decided by the human after explanations of the options (amends item 2 and the first amendment's item 4; amends 0089 items 8 and 9).

Matterstack will run one central `matcore-db` server that answers queries over HTTP, its agents connecting through MCP over HTTP; nobody downloads the index. It withdraws its earlier answers that SQLite alone was enough (D3), that the index be one file kept in object storage, and that the server need no authentication (D4). The server still serves one organization; restricted data still get their own server. Its ingest service stays the only writer, and the record files stay in object storage as the source from which the index is rebuilt.

A national MatCore repository, the intent if MatCore succeeds, needs a shared server as well, larger than any one organization's.

1. **Two engines** (replaces item 2's first bullet). `matcore-db` supports SQLite, for repositories run locally, and PostgreSQL, for larger deployments. Both sit behind one interface and pass the same tests. SQLite is built first; PostgreSQL follows, no longer waiting for a deployment to need it (0089 step 5). A SQLite index on a server lives on the server's own disk, never on a network file system.
2. **The index belongs to the server** (replaces item 2's fourth bullet). The server holds the index and writes it; no whole index file is uploaded or downloaded. Records are still read and written by URL through fsspec, the index is still derived from them and can be rebuilt from them, and `x-` members are still stored with the record.
3. **Record files.** Under a configured root, `matcore-db` writes each record at `<root>/<id>/<dataset-version>/<revision>.json`, `<revision>` being the number it assigns from 1 (first amendment, item 2).
4. **Names resolved by the index** (amends the first amendment's item 4). A deployment configures a list of name prefixes, e.g. `tag:matterstack.ai,2026:matcore/`. An `input › dataset` value that begins with one of them and continues `<id>/<dataset-version>` names that pair in the index, resolved to its latest revision. Records give such names, not storage addresses, so moving the store changes no record. A value with no configured prefix is an address outside the index.
5. **Search by any field.** A search filter names any path into the stored record, `*` standing for any entry of a list. It reaches Properties added by later releases and `x-` members without a change to the server or a re-ingest. The fixed parts are the operators (equal, not equal, less, greater, at most, at least, contains text, exists) and their combination by and, or, not. A group of conditions can be required to hold within one entry of a list, e.g. one `dft › settings` entry both naming PBE and giving a cutoff above 500 eV.
   - Where a path ends at a `value` beside a `unit`, a limit given with a unit is compared after both sides are converted to SI by Annex U's factors. An entry whose unit is of another Kind, or an `x-gnu:` expression, is not compared, and the answer says how many were left out.
   - A path with no derived table is searched by reading the stored records: always possible, slower at scale.
   - The same filters are accepted by the HTTP interface and by the MCP search tool.
6. **Authentication: two modes, one authorization layer.**
   - Both modes yield the same caller record: an identity, the mode that authenticated it, and its permissions. Each operation checks `db:read` or `db:ingest` against that record, whatever the mode.
   - Static tokens, for local and self-hosted deployments without an identity service: issued per person or workload, stored as hashes, each with an expiry and revocable on its own.
   - OAuth: tokens issued by a configurable external authorization server are validated through the MCP SDK's support, with MCP's discovery metadata and authentication challenges. Login and token issuance stay outside `matcore-db`, which depends on no particular identity provider.
   - The mode is chosen per deployment; both are accepted at once only when configured so. An invalid credential is refused, never retried in the other mode. Missing configuration never opens the server to anonymous network access.
   - Use in the same process, and stdio launched locally, rely on the operating system's process and file permissions. HTTP on the local machine is a deployment like any other and needs a configured mode.
   - Storage credentials belong to the storage backend's configuration, not to authentication, and the core package requires nothing specific to one cloud provider.
   - Built in this order: the caller record and permission checks, static tokens, then OAuth through the same interface. Both modes stay supported.
7. **Ingest over HTTP.** An ingest service adds a record through an HTTP endpoint that requires `db:ingest`, called by a `matcore-db ingest` command; the rules of item 3 and of the first amendment apply unchanged. MCP gives no write tool (D8).

Consequences:
- `matcore-db` is built to these items; its pull requests test each rule, the authorization checks for both modes.
- PROPOSED, NOT DECIDED: the written form of a filter (its path syntax and how a group is scoped to one list entry), settled in the first search pull request with a worked example for each of Matterstack's questions (D6).

## Third amendment (2026-12-12)
Decided by the human, after an explanation of the installation (amends item 5 and 0089 item 11).

1. **Order.** The skill is written before `matcore-db`, so that the `matcore` package is complete first. Item 5's "after the first version of `matcore-db`" no longer holds.
2. **Name.** The skill is named `writing-matcore-records`, its folder of the same name, as the Agent Skills specification requires.
3. **Installation.** The package carries the skill's folder. `matcore skill install DIR` copies it to `DIR/writing-matcore-records/` and prints that path. An existing folder is left unchanged and reported, unless `--force` is given, which replaces it. DIR has no default, since each agent reads skills from its own folder; the package README names the folders of Claude Code and Codex. After an upgrade of the package, the user installs again with `--force`.

## Fourth amendment (2026-12-12)
Decided by the human, after a review of the skill's first draft (amends item 5, the third amendment, and 0089 item 4).

1. **The skill follows the standard.** The skill, its reference files and its table of examples are kept current as the standard changes, as the examples are (0012). A change to `schema/` reviews them in the same pull request. A release updates the version the skill names (0086 item 15). A test fails when the skill cites a Property the current release does not define, or when its table of examples differs from the examples the package carries.
2. **The examples come first.** SKILL.md lists the bundled examples with the method, the codes and the judgment each one shows. Before writing, the agent lists them (`matcore examples`) and reads the one to three closest in full. It copies their structure and their judgments, never their values. For a code without a table, an example that uses the code is the first pattern.
3. **Code tables.** The skill carries a table for each of VASP, Quantum ESPRESSO, LAMMPS and ABINIT. Every table has one form, checked by a test: a header naming the documentation's address and the version of the code read, then rows of input, Property and how. Each row is traced to that documentation. A unit the documentation does not state is marked as such.
4. **Codes without a table.** A reference file, `references/new-code.md`, gives the rules for mapping a code the skill does not cover:
   - read only the code's own documentation, for the version that was run;
   - match the standard's terms by their definitions, not their names; a code's concept with no matching term is a user-specified term, a setting with no matching Property a comment or an `x-` member;
   - keep the code's unit where Annex U has it; convert only where it does not, with an exact factor, and say so; never assume a unit the documentation does not state;
   - write a default as its documented value for that version;
   - check every convention: 2π in reciprocal lengths, the sign of stress and pressure, a smearing width as an energy, shifts as fractions of the grid step, a magnetization as a moment or a fraction, the sign of a charge, the order of tensor components;
   - give the values a preset sets, the preset itself in a comment;
   - map each run mode of the code to a computation and a task, by `references/judgments.md`;
   - tell conditions from settings, results and post-processing parameters;
   - leave out what does not change the data, such as parallelization and input and output;
   - leave out a row the documentation leaves unclear;
   - test the mappings on a real input, writing the record and validating it.
   As it works, the agent writes its mappings in the tables' form, and at the end offers the draft to the person to propose to the repository. The agent files nothing itself.
5. **New and refreshed tables.** A table is added or refreshed by pull request, each row traced to the code's documentation, and reviewed by the committee member of the section concerned (0083 item 4). It reaches users with the next release of the package, through `matcore skill install --force`. A table names the version of the code read, so a later version is a refresh.
6. **The record in the viewer.** In interview mode, the agent shows the finished record to the person with `matcore view FILE`, run in the background. The person edits it and saves it. The agent then reads the file again, validates it, reports what changed and stops the viewer.
7. **Save in the viewer** (amends 0089 item 4). Save replaces Download.
   - With `matcore view FILE`, Save writes the edited text back to FILE through the local server, in any browser. The server writes FILE and no other path. It accepts a save only from its own page: the request carries a token the server gave the page, and the server refuses a request from another origin, which the Host check alone does not prevent.
   - For a file the person uploads, Save writes back to that file where the browser allows it. A page opened with the File System Access API's picker holds a handle to the file and can write to it once the person grants permission. MDN marks the picker experimental, supported in Chrome and Edge, not in Firefox or Safari, and available only in secure contexts (read 2026-12-12). Elsewhere, and for an example or a new record, Save offers a copy through the browser's download, under the file's name, and says so.
   - Save writes the record whatever its findings. The findings stay shown.

Consequences:
- The skill's pull request (branch `writing-matcore-records`) carries items 1 to 6, with the ABINIT table. The viewer's Save is a separate pull request, with tests of the server's write and its refusals. Both go into the next package release, since item 6 relies on Save.
- PROPOSED, NOT DECIDED: whether the local server's address, 127.0.0.1, counts as a secure context for the picker; checked in the Save pull request.

## Fifth amendment (2026-12-12)
Decided by the human after explanations of the options. Settles the open points of item 5's consequences (D7, the settings-block rule, D9).

1. **The MCP tools of `matcore-db`** (D7; amends 0089 item 9). The MCP server gives nine tools, all read-only, each checking `db:read` (second amendment, item 6); adding records stays with the ingest endpoint (D8). A record is named by `<id>/<dataset-version>` or by a configured name prefix (second amendment, item 4).
   - `search(filter, limit)`: the matching records, by id, version and title, with the count of entries left out for a unit of another Kind.
   - `get_record(name, revision)`: a whole record, the latest revision unless one is asked for, saying which it served.
   - `get_computation(name, label)`: one computation with the settings blocks that name it.
   - `list_versions(id)`: each version of a dataset with its revisions, their creation dates and their provenance events.
   - `compare_versions(id, a, b)`: every difference between the records of two versions, as path (a JSON pointer), value before and value after, with the provenance events between them. It compares records, not the data's rows.
   - `lineage(name, direction, depth)`: the records and computations reached by following `input` links upstream or downstream, `input › dataset` names across records and `computation-label` within one, to the depth given. It replaces the tool for related records in 0089.
   - `included_quantities(name, label)`: the `included-quantity` entries of one computation, or of all.
   - `facets(filter)`: counts of the values of the main fields (method, task, code and version, element, functional) across the matching records.
   - `validate(text)`: the findings of `matcore validate` for a record that is not stored.
2. **Settings blocks name computations of their method.** `matcore validate` reports an error when a `settings` block of dft, mbpt, pim, ps, gc, pf or ml names, in `computation-label`, a computation of the record whose `method` is not that section's term (DFT, MBPT, PIM, PS, GC, PF, ML). The standard already states the rule: those sections' introductions say a block names that method's computations, and `method` names the section that describes its settings. A derived block is exempt, since it may name a computation of any method that obtains a property (0076). No change to the standard.
3. **An organization's own id prefix** (D9; constrains 0084's open point). Whatever rule is adopted for MatCore ids must let an organization mint ids under a prefix of its own, e.g. `ms-`, unique within that organization, and must accept ids already published in records. `matcore › id` is unchanged: a string with no pattern.

Consequences:
- The validator rule of item 2 is a pull request to the `matcore` package, with a test of each section and of derived's exemption; it reaches users with the next package release.
- The tools of item 1 are built with `matcore-db`'s MCP server.
- The written form of a filter remains for the first search pull request (second amendment). That pull request must also give D6's first question, datasets with Hf and O, a test for chemical elements: "contains text" on a formula cannot serve, since H would match the H in Hf. It proposes either an operator for elements or a path into the elements the index derives from formulas (0089 item 8).

## Sixth amendment (2026-12-15)
Decided by the human, on points found while writing the starting brief of `matcore-db` (amends item 3, the second amendment's item 3, and 0089 item 11's steps 4 and 5).

1. **An id that is not safe as one folder name is refused at ingest.** The second amendment puts the id in the path of the record's file, and `matcore › id` is a string with no pattern.
   - Refused are at least an id that contains `/` or `\`, and the ids `.` and `..`. Such an id could place a file outside its folder. The full list is settled in the first pull request, with a test for each case.
   - The refusal names the id and says why. `matcore-db` never rewrites or encodes an id.
   - A DOI used as an id contains a slash, so a record with such an id cannot be stored. The standard still allows it: `matcore › id` is unchanged, and `matcore validate` reports nothing.
2. **A rebuild keeps every stored record.** A later `matcore` may find an error in a record that had none when it was ingested.
   - The rebuild indexes the record all the same and replaces its stored findings with the new ones.
   - Refusal for an error applies to ingest only. A new revision of such a record is an ingest, so it must have no error.
3. **Order of work**, one pull request per step:
   1. the package and its CI; the record store; ingest and rebuild with SQLite; the commands `matcore-db ingest` and `matcore-db rebuild`;
   2. search, in Python and on the command line;
   3. the other queries: get, versions, compare, lineage, included quantities, facets;
   4. the MCP server over stdio, with the nine tools;
   5. HTTP: the caller record and permission checks, static tokens, the ingest endpoint;
   6. OAuth;
   7. PostgreSQL, running the tests SQLite passes.

Consequences:
- The index of published records still waits for the decision on how ids are assigned (0084).
- PROPOSED, NOT DECIDED: whether the rule of item 4, which keeps restricted records out of the public index, is switched on by one configuration flag; when `matcore-db` 0.1.0 is published on PyPI (proposed: after step 4).
