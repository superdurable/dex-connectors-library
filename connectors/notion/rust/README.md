# Notion for Dex Rust

`dex-connector-notion` provides typed Notion Queries and Mutations with operation-specific Dex Step factories. The examples use the `notion-workspace` connection. In Dex Web, follow the Notion authorization guide and share the pages or databases the Flow needs with the connection. [Notion connection setup](../README.md)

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

Run `cargo test --locked --tests` to replay the Go provider scenarios. With a local `dexcli dev -open=false` server, run `cargo test --locked --examples -- --ignored` to exercise the five Flows on a real Dex Worker with a simulated 503 followed by recorded Notion responses. For builds using the SDK from this checkout, append `--config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'` before any `--` separator. Live provider authorization and API calls remain unverified.
