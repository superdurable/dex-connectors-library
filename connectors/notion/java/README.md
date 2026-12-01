# Notion for Dex Java

The `dex-connector-notion` package provides typed search, database, and page read Queries and page creation and update Mutations with operation-specific Step factories. Search accepts optional title text, an object type, an order, a page size and a cursor. It searches pages and data sources shared with the connection.

The [Search Flow](examples/io/superdurable/dexconnectors/notion/SearchFlow.java) reads one page and completes on the `searched` branch. The [Get Page Flow](examples/io/superdurable/dexconnectors/notion/GetPageFlow.java) takes a page ID or link, optionally skips content, and bounds the number of blocks and Unicode characters. The [Query Database Flow](examples/io/superdurable/dexconnectors/notion/QueryDatabaseFlow.java) reads one page of rows with an optional text filter, sorts, and property projection. Supply one of `dataSourceId` or `databaseId`. A database ID or link works when the database contains one data source. Reuse the returned data source and cursor to continue with the same filters and sorts. Narrow the filter when `resultLimitReached` is true. In Dex Web, save the `notion-workspace` connection and share the Notion pages and databases the Flow needs. [Notion connection setup](../README.md)

The [Update Page Properties Flow](examples/io/superdurable/dexconnectors/notion/UpdatePagePropertiesFlow.java) sets an absolute title on a page. Enable **Update content** in the Notion connection capabilities and share the page with the connection. In applications, `PropertyValue` can also set other writable property types. Each supplied value replaces the entire property, and omitted properties retain their values.

The [Create Page Flow](examples/io/superdurable/dexconnectors/notion/CreatePageFlow.java) writes a titled row and an optional plain-text body. Supply one of `dataSourceId` or `databaseId` and enable **Insert content** on the connection. The Mutation records a returned page ID before trying to confirm it, and bounds how many times it can resend when the outcome is unknown. If it selects `uncertain`, check Notion for the page before starting another create.

Run `./gradlew notionWorker` with `DEX_CONNECTOR_CONFIG_FILE` pointing to the Dex Web connections file, or with the hosted project's `DEX_PROJECT_*` environment. Set `DEX_FLOW_SERVICE_ADDRESS` when your server differs from `127.0.0.1:8801`. From this directory, generate the FDG 2.0 graphs with these commands.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/notion/SearchFlow.java \
  --open=false --schema-version 2.0 --json --out -
dexcli visualize examples/io/superdurable/dexconnectors/notion/GetPageFlow.java \
  --open=false --schema-version 2.0 --json --out -
dexcli visualize examples/io/superdurable/dexconnectors/notion/QueryDatabaseFlow.java \
  --open=false --schema-version 2.0 --json --out - |
  jq '(.v2.start.input.fields[].required) = false |
      (.v2.start.input.fields[] | select(.name == "sorts") | .schema.items.fields[].required) = false'
dexcli visualize examples/io/superdurable/dexconnectors/notion/UpdatePagePropertiesFlow.java \
  --open=false --schema-version 2.0 --json --out - |
  jq '(.v2.start.input.fields[] | select(.name == "titleProperty") | .required) = false'
dexcli visualize examples/io/superdurable/dexconnectors/notion/CreatePageFlow.java \
  --open=false --schema-version 2.0 --json --out - |
  jq '(.v2.start.input.fields[] | select(.name != "title") | .required) = false'
```

The Java analyzer marks the database Flow’s reference fields as required. The database graph command marks the inputs and sort selectors optional. The Flow validates that each selection supplies exactly one ID or sort selector.

Run `./gradlew --include-build ../../../sdkjava test` to replay the Go scenarios for the Queries and Mutations. With a local `dexcli dev -open=false` server, run `./gradlew --include-build ../../../sdkjava dexDevTest` to verify that the examples retry an HTTP 503 on a real Dex Worker with a simulated Notion service. In the page example the failure occurs after the page metadata was read, while loading its blocks. The update example verifies both attempts send identical PATCH bodies. The create example makes one POST and retries only the read-back GET after Notion reports the saved ID.
