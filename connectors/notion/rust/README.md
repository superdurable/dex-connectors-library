# Notion for Dex Rust

`dex-connector-notion` provides typed Notion Queries and operation-specific Dex Step factories. Both examples use the `notion-workspace` connection. In Dex Web, follow the Notion authorization guide and share the pages or databases the Flow needs with the connection. [Notion connection setup](../README.md)

| Query | Runnable Flow | Start input |
| --- | --- | --- |
| `search` | [search](examples/search.rs) | Optional `query`, `objectType`, `sortDirection`, `pageSize`, and `startCursor` |
| `getPage` | [get_page](examples/get_page.rs) | `pageId` as a Notion ID or URL, and optional `skipContent`, `maxBlocks`, and `maxTextCharacters` |

Run `cargo run --example search` or `cargo run --example get_page`. Set `DEX_CONNECTOR_CONFIG_FILE` to the local Dex Web connections file or use the hosted project's `DEX_PROJECT_*` environment. Set `DEX_FLOW_SERVICE_ADDRESS` when the server differs from `127.0.0.1:8801`. Generate the FDG 2.0 artifact with `dexcli visualize examples/get_page.rs --open=false --schema-version 2.0 --json --out -`.

Run `cargo test --locked --tests` to replay the Go provider scenarios. With a local `dexcli dev -open=false` server, run `cargo test --locked --examples -- --ignored` to exercise the two Flows on a real Dex Worker with a simulated 503 followed by recorded Notion responses. For builds using the SDK from this checkout, append `--config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'` before any `--` separator. Live provider authorization and API calls remain unverified.
