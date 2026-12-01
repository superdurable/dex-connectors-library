# Notion for Dex Java

The `dex-connector-notion` package provides a typed Search Query and an operation-specific Step factory. Search accepts optional title text, an object type, an order, a page size and a cursor. It searches pages and data sources shared with the connection.

The [Search Flow](examples/io/superdurable/dexconnectors/notion/SearchFlow.java) reads one page and completes on the `searched` branch. In Dex Web, save the `notion-workspace` connection and share the Notion pages and databases the Flow needs. [Notion connection setup](../README.md)

Run `./gradlew notionWorker` with `DEX_CONNECTOR_CONFIG_FILE` pointing to the Dex Web connections file, or with the hosted project's `DEX_PROJECT_*` environment. Set `DEX_FLOW_SERVICE_ADDRESS` when your server differs from `127.0.0.1:8801`. From this directory, generate the FDG 2.0 graph with:

```sh
dexcli visualize examples/io/superdurable/dexconnectors/notion/SearchFlow.java \
  --open=false --schema-version 2.0 --json --out -
```

Run `./gradlew --include-build ../../../sdkjava test` to replay the Go search scenarios. With a local `dexcli dev -open=false` server, run `./gradlew --include-build ../../../sdkjava dexDevTest` to verify that the Search Flow retries an HTTP 503 on a real Dex Worker with a simulated Notion service.
