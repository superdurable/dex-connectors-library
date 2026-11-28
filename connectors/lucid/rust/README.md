# Lucid Rust connector

The three Queries run with the caller's `lucid` connection. List and search return document IDs, titles, and an opaque `nextPageToken`. Supply that token to read the next page. A document lookup returns its product, version, page count, and edit permission.

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [RustLucidListDocuments](examples/list_documents.rs) | Optional `pageToken` | `DocumentsPage` |
| [RustLucidGetDocument](examples/get_document.rs) | Document UUID in `id` | `DocumentDetails` |
| [RustLucidSearchDocuments](examples/search_documents.rs) | `keywords` and optional `pageToken` | `DocumentsPage` |

Configure a personal API key with the `DocumentReadonly` grant in the [Lucid connector authorization guide](../README.md). The Worker resolves the key for each call. Set `DEX_FLOW_SERVICE_ADDRESS` to your Dex service and load the project connection into the Worker environment. Run these commands from this package directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_documents
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
dexcli visualize examples/list_documents.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/lucid-list-rust --open=false
```

The Worker tests return a local 503 on the first request and a recorded provider response on retry. They check both requests and the completed Flow result.

The current source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker tests exercise that transition for each Flow.
