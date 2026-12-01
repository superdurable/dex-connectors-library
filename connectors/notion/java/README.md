# Notion for Dex Java

The `dex-connector-notion` package provides typed search and page read Queries with operation-specific Step factories. Search accepts optional title text, an object type, an order, a page size and a cursor. It searches pages and data sources shared with the connection.

The [Search Flow](examples/io/superdurable/dexconnectors/notion/SearchFlow.java) reads one page and completes on the `searched` branch. The [Get Page Flow](examples/io/superdurable/dexconnectors/notion/GetPageFlow.java) takes a page ID or link, optionally skips content, and bounds the number of blocks and Unicode characters. In Dex Web, save the `notion-workspace` connection and share the Notion pages and databases the Flow needs. [Notion connection setup](../README.md)

Run `./gradlew notionWorker` with `DEX_CONNECTOR_CONFIG_FILE` pointing to the Dex Web connections file, or with the hosted project's `DEX_PROJECT_*` environment. Set `DEX_FLOW_SERVICE_ADDRESS` when your server differs from `127.0.0.1:8801`. From this directory, generate the FDG 2.0 graphs with these commands.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/notion/SearchFlow.java \
  --open=false --schema-version 2.0 --json --out -
dexcli visualize examples/io/superdurable/dexconnectors/notion/GetPageFlow.java \
  --open=false --schema-version 2.0 --json --out -
```

Run `./gradlew --include-build ../../../sdkjava test` to replay the Go search and page read scenarios. With a local `dexcli dev -open=false` server, run `./gradlew --include-build ../../../sdkjava dexDevTest` to verify that both Flows retry an HTTP 503 on a real Dex Worker with a simulated Notion service. In the page example the failure occurs after the page metadata was read, while loading its blocks.
