# Coda connector for Rust

Each example registers a Flow using the matching operation-specific Step factory in `dex_connector_coda`. Configure a [Coda connection](../README.md#authorization-and-configuration) named `coda`. The client resolves the API token for every attempt. Defaults are 15 seconds per request and 2 MiB per response.

| Flow | Input | Result |
| --- | --- | --- |
| [`listDocs`](examples/list_docs.rs) | Optional limit and page token | `DocsPage` |
| [`getDoc`](examples/get_doc.rs) | Document ID | `Doc` |
| [`listTables`](examples/list_tables.rs) | Document ID and optional pagination | `TablesPage` |
| [`getTable`](examples/get_table.rs) | Document and table IDs | `Table` |
| [`listColumns`](examples/list_columns.rs) | Document and table IDs and optional pagination | `ColumnsPage` |
| [`listRows`](examples/list_rows.rs) | Document and table IDs and optional pagination | `ListRowsOutput` |
| [`getRow`](examples/get_row.rs) | Document, table, and row IDs | `GetRowOutput` |

Document, table, and row IDs use ASCII letters, digits, underscores, and hyphens. A list limit of zero requests the provider default. The maximum is 500. Metadata page tokens are opaque and may contain up to 2048 UTF-8 bytes. An empty next page token marks the final page. Metadata results contain IDs and display names. Row results retain the provider JSON under `data`.

The examples wire the success branch. A 404 on `listDocs` or `listRows` selects `providerRejected`. A 404 on the other queries selects `notFound`. Temporary failures retry under the manifest policy.

## Run locally

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. Run the Go fixture replay and the Worker tests from this directory. The tests supply a local HTTP provider.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
```

With the named Coda connection configured, start the example Worker for the selected operation.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_docs
```

Generate and lint the FDG 2.0 graphs.

```sh
dexcli visualize examples/list_docs.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-rust-list_docs
dexcli visualize examples/get_doc.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-rust-get_doc
dexcli visualize examples/list_tables.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-rust-list_tables
dexcli visualize examples/get_table.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-rust-get_table
dexcli visualize examples/list_columns.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-rust-list_columns
dexcli visualize examples/list_rows.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-rust-list_rows
dexcli visualize examples/get_row.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-rust-get_row
```
