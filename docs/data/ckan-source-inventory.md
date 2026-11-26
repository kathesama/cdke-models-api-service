# DEI-7: authorized CKAN metadata inventory

## Boundary

The only authorized source for this local corpus is the public Portal Nacional
de Datos Publicos at `https://datos.gob.ar`. Its
[CKAN API guide](https://www.datos.gob.ar/acerca/ckan) documents `package_show`
as the dataset metadata endpoint. Read catalog metadata over HTTPS
with CKAN `GET` requests. Do not write to CKAN, follow a link to another host,
download a dataset resource, or infer a missing fact from an outage. This
inventory covers catalog metadata, not the content of downloadable resources.

| Source | Purpose | Snapshot or rule |
|---|---|---|
| `https://datos.gob.ar/about` | Portal identity | Portal Nacional de Datos Publicos, Argentina |
| `GET https://datos.gob.ar/api/3/action/package_search?rows=1000&start={0,1000}&sort=name+asc` | Complete paginated catalog inventory | DEI-36 sealed 1,293 unique `id`/`name`/`title` rows in `evaluation/datasets/catalog.json`; the two original page response hashes and snapshot time are in `evaluation/datasets/seal.json` |
| `GET https://datos.gob.ar/api/3/action/package_show?id={name}` | Exact source metadata for ingestion and gap enrichment | Resolve a `name` present in the frozen catalog only; record the response digest and retrieval time for every consulted package |

The sealed catalog is a stable list of candidate source identifiers. It does
not contain license or modification time per row. An ingestion record is
eligible only after `package_show` confirms a public, active package with an
accepted open license. The first local baseline accepts Creative Commons
Attribution 4.0 metadata. Unknown, missing or different licenses are recorded
as excluded, not silently treated as open. The exact CKAN source snapshot must
be retained locally with a versioned manifest before indexing; the sealed
catalog page hashes alone cannot replay the full original `package_search`
responses because those raw page bodies were not retained.

The completed local source snapshot `ckan-20261126-local-v0` contains 1,293
retained `package_show` metadata records, 664 eligible public/active CC BY 4.0
records and 629 excluded records, with zero source failures. Its repository
manifest is `corpus/manifests/ckan-20261126-local-v0.json` (SHA-256
`119c04506168c07db4e39e5d72e007da3b06ca4e45247a9e9d086ad7caa1b293`).
The corresponding source files are under
`${PERSISTENCE_ROOT}/cdke/corpus/ckan-20261126-local-v0/sources`.
This snapshot was selected from the complete catalog, without consulting the
sealed final questions or evaluation-selected source list.

## Provenance carried into every corpus record

| Field | Meaning |
|---|---|
| `source_id`, `source_name`, `source_url` | CKAN package identity and its exact `package_show` URL |
| `license_id`, `license_title` | License as returned by the source, with acceptance decision |
| `metadata_modified`, `retrieved_at_utc` | Source update time and local observation time, kept distinct |
| `source_sha256` | SHA-256 of the canonical retained source metadata snapshot |
| `content_sha256`, `chunk_id` | SHA-256 of normalized indexed content and deterministic chunk identity |
| `corpus_version` | Explicit v0 or v1 manifest identity, never inferred from a mutable row |

Read failures, HTTP errors, incomplete pages and source drift are recorded as
source failures. They do not prove that a package or answer is absent. Rebuilds
use the retained source snapshot and exact normalization/chunking version,
without an implicit live CKAN refresh. New live observations require a new
manifest/version and preserve the prior version.

The 24 development questions may reveal missing evidence and guide a bounded
v1 enrichment policy. The 25 final questions and their truth are sealed and
must not be read or used to select records, fields, chunks or thresholds before
the frozen final evaluation. `evaluation/datasets/sources.json` contains the
evaluation's selected source records and is not a corpus selection input.
