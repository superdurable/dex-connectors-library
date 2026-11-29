# Coda connector for Java

The [Coda Worker](examples/io/superdurable/dexconnectors/coda/CodaWorker.java) registers all seven Flows. Bind their operation-specific Step factories through `CodaSteps`. Configure a [Coda connection](../README.md#authorization-and-configuration) named `coda`. The client resolves the API token for every attempt. Defaults are 15 seconds per request and 2 MiB per response.

| Flow | Input | Result |
| --- | --- | --- |
| [`listDocs`](examples/io/superdurable/dexconnectors/coda/ListDocsFlow.java) | Optional limit and page token | `DocsPage` |
| [`getDoc`](examples/io/superdurable/dexconnectors/coda/GetDocFlow.java) | Document ID | `Doc` |
| [`listTables`](examples/io/superdurable/dexconnectors/coda/ListTablesFlow.java) | Document ID and optional pagination | `TablesPage` |
| [`getTable`](examples/io/superdurable/dexconnectors/coda/GetTableFlow.java) | Document and table IDs | `Table` |
| [`listColumns`](examples/io/superdurable/dexconnectors/coda/ListColumnsFlow.java) | Document and table IDs and optional pagination | `ColumnsPage` |
| [`listRows`](examples/io/superdurable/dexconnectors/coda/ListRowsFlow.java) | Document and table IDs and optional pagination | `ListRowsOutput` |
| [`getRow`](examples/io/superdurable/dexconnectors/coda/GetRowFlow.java) | Document, table, and row IDs | `GetRowOutput` |

Document, table, and row IDs use ASCII letters, digits, underscores, and hyphens. A list limit of zero requests the provider default. The maximum is 500. Metadata page tokens are opaque and may contain up to 2048 UTF-8 bytes. An empty next page token marks the final page. Metadata results contain IDs and display names. Row results retain the provider JSON under `data`.

The examples wire the success branch. A 404 on `listDocs` or `listRows` selects `providerRejected`. A 404 on the other queries selects `notFound`. Temporary failures retry under the manifest policy.

## Run locally

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. Run the Go fixture replay and the Worker tests from this directory. The tests supply a local HTTP provider.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the named Coda connection configured, start the Worker.

```sh
./gradlew --include-build ../../../sdkjava codaWorker
```

Generate and lint the FDG 2.0 graphs.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/coda/ListDocsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-java-list_docs
dexcli visualize examples/io/superdurable/dexconnectors/coda/GetDocFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-java-get_doc
dexcli visualize examples/io/superdurable/dexconnectors/coda/ListTablesFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-java-list_tables
dexcli visualize examples/io/superdurable/dexconnectors/coda/GetTableFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-java-get_table
dexcli visualize examples/io/superdurable/dexconnectors/coda/ListColumnsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-java-list_columns
dexcli visualize examples/io/superdurable/dexconnectors/coda/ListRowsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-java-list_rows
dexcli visualize examples/io/superdurable/dexconnectors/coda/GetRowFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-java-get_row
```
