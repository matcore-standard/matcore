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
