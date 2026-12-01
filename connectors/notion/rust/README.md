# Notion for Dex Rust

`dex-connector-notion` provides typed Notion Queries, Mutations, and a polling Trigger. The Query and Mutation examples use the `notion-workspace` connection. In Dex Web, follow the Notion authorization guide and share the pages or databases the Flow needs with the connection. [Notion connection setup](../README.md)

| Operation | Runnable Flow | Start input |
| --- | --- | --- |
| `search` | [search](examples/search.rs) | Optional `query`, `objectType`, `sortDirection`, `pageSize`, and `startCursor` |
| `queryDatabase` | [query_database](examples/query_database.rs) | Exactly one of `dataSourceId` or `databaseId`, with optional text `filter`, `sorts`, `properties`, `pageSize`, and `startCursor` |
| `getPage` | [get_page](examples/get_page.rs) | `pageId` as a Notion ID or URL, and optional `skipContent`, `maxBlocks`, and `maxTextCharacters` |
| `createPage` | [create_page](examples/create_page.rs) | Exactly one of `dataSourceId` or `databaseId`, plus `title` and optional `titleProperty` and `bodyText` |
| `updatePageProperties` | [update_page_properties](examples/update_page_properties.rs) | `pageId` and `title`, with optional `titleProperty` defaulting to Notion's stable title property ID |

The database Query accepts a database ID or link when the database has one data source. For a database with several data sources, open **Manage data sources** in Notion and copy the ID of the source you want to query. The Rust library's `QueryFilter` also supports numeric, checkbox, ID, date, timestamp, and compound conditions. Reuse the returned data source ID and next cursor to continue with the same filter, sorts, and properties. If `resultLimitReached` is true, narrow the filter to continue reading beyond Notion's 10,000-row query limit.

The create example writes a titled row and optional plain-text body. Share the data source with the connection and enable **Insert content** in the Notion connection capabilities. When Notion returns a saved page ID, the Mutation records it and reads the page back. The send cap bounds retries when the outcome is unknown. If the operation selects `uncertain`, check Notion for the page before initiating another create.

The update example sets one title. The library accepts a map of typed property values and replaces each listed property's complete value, so retries send the same update. Omitted properties retain their values. Share the page with the connection and enable **Update content** in the Notion connection capabilities.

Run `cargo run --example search`, `cargo run --example query_database`, `cargo run --example get_page`, `cargo run --example create_page`, or `cargo run --example update_page_properties`. Set `DEX_CONNECTOR_CONFIG_FILE` to the local Dex Web connections file or use the hosted project's `DEX_PROJECT_*` environment. Set `DEX_FLOW_SERVICE_ADDRESS` when the server differs from `127.0.0.1:8801`. Generate the FDG 2.0 artifact with `dexcli visualize examples/get_page.rs --open=false --schema-version 2.0 --json --out -`.

## Watch a data source

The [database_row_changed](examples/database_row_changed.rs) Flow starts once per row version that Notion reports. Its first poll baselines existing rows. The example uses the `notion-row-watcher` connection and the `database-row-changes` binding. Share the database with the connection and save its data source in the binding's **Watched database** picker. Restart the Worker after changing sources so it can record a fresh baseline.

Generate the example's full FDG 2.0 artifact with the Notion Go release tag that supplies the picker. The Rust analyzer generates the Flow graph, and the example adds the binding metadata from its static declaration.

```sh
dexcli visualize examples/database_row_changed.rs --open=false --schema-version 2.0 --json --out - |
  cargo run --example database_row_changed -- --with-trigger-binding connectors/notion/go/v0.25.1   > database_row_changed.json
```

Configure Dex Web to load the generated graph from its Flow Rendering directory. Then start the Worker with `cargo run --example database_row_changed`. The project runner restores the saved cursor and replays pending deliveries. New and edited versions use a stable event ID. The two-minute lookback can catch late indexing, and rows in the trash are skipped.

Run `cargo test --locked --tests` to replay the Go provider scenarios. With a local `dexcli dev -open=false` server, run `cargo test --locked --examples -- --ignored` to exercise the examples on a real Dex Worker, including 503 retries and Trigger delivery after a worker restart with a stale provider cursor. For builds using the SDK from this checkout, append `--config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'` before any `--` separator. Live provider authorization and API calls remain unverified.
