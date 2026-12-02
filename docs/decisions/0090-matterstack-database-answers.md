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
