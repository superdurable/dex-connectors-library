# Coda connector for Python

Install with `pip install dex-connector-coda==0.2.0`. The package requires `dex-connectors-sdk==0.1.0` and `dex-python-sdk>=1.28.0`.

The package provides seven read-only queries for documents, tables, columns, and rows. The row operations preserve provider JSON in `data`. Metadata operations return typed identities with `id` and `name`, and list operations return `items` and `next_page_token`. Configure a project connection named `coda`.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `listRows` | `new_list_rows_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getRow` | `new_get_row_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listDocs` | `new_list_docs_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getDoc` | `new_get_doc_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listTables` | `new_list_tables_step` | `listed` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `getTable` | `new_get_table_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listColumns` | `new_list_columns_step` | `listed` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |

Doc, table, and row IDs must be letters, digits, `_`, or `-`; `listRows` accepts `limit` up to 500 and an optional `page_token`. 408, 409, 429, 5xx, and transport failures retry. HTTP 404
selects `notFound` where the operation declares it; other non-200 responses
select `providerRejected` with authentication (401), authorization (403), or
validation (400, 422) failure kinds. A successful body without the expected
top-level shape is `invalidResponse`.

## Authorization

Create a Dex Web connection named `coda` as described in the
[connector README](../README.md#authorization-and-configuration). The API token travels only in the `Authorization: Bearer` header and is resolved for every attempt.

## Example

[`examples/sample_coda`](examples/sample_coda/flow.py) runs one
`listRows` read and records the result. Run the Worker with
`uv run python -m examples.sample_coda.worker` after `dexcli dev` has
loaded a project containing the `coda` connection.

## Tests

`codamock.Mock` scripts both Queries and defaults to the manifest answers.
Run `uv run pytest tests` for provider parity and manifest contract checks.


The same [Worker](examples/sample_coda/worker.py) registers the [schema discovery Flow](examples/sample_coda/table_schema.py) as `PythonCodaTableSchema`. Start it with a `ListDocsInput`. An omitted limit uses Coda's default, and `page_token` accepts an opaque token of up to 2048 UTF-8 bytes. The result is a `ColumnsPage`. A response that echoes the connection token selects `defect`.

With a headless Dex dev server running, set `DEX_FLOW_SERVICE_ADDRESS` to its service address. Run the integration test and graph check from this directory.

```sh
uv run pytest examples/sample_coda/integration_test.py
uv run dexcli visualize examples/sample_coda/table_schema.py --language python --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-python-schema
```
