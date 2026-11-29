# Contentful connector for Rust

Each example registers an operation-specific Flow from `dex_connector_contentful`. Configure a [Contentful connection](../README.md#authorization-and-configuration) named `contentful`. The client resolves the delivery token per attempt. Requests default to 15 seconds and responses to 2 MiB.

| Query Flow | Input type | Output type |
| --- | --- | --- |
| [`getEntry`](examples/get_entry.rs) | `GetEntryInput` | `GetEntryOutput` |
| [`listEntries`](examples/list_entries.rs) | `ListEntriesInput` | `ListEntriesOutput` |
| [`getAsset`](examples/get_asset.rs) | `GetAssetInput` | `ContentfulReadOutput` |
| [`listAssets`](examples/list_assets.rs) | `ContentfulPageInput` | `ContentfulReadOutput` |
| [`getContentType`](examples/get_content_type.rs) | `GetContentTypeInput` | `ContentfulReadOutput` |
| [`listContentTypes`](examples/list_content_types.rs) | `ContentfulPageInput` | `ContentfulReadOutput` |
| [`getSpace`](examples/get_space.rs) | `GetSpaceInput` | `ContentfulReadOutput` |
| [`listLocales`](examples/list_locales.rs) | `ContentfulPageInput` | `ContentfulReadOutput` |

Resource IDs allow ASCII letters, digits, hyphens, and underscores. Single-resource reads return the document under `data` and select `notFound` on HTTP 404. Collection reads return the complete page under `data`. Set `limit` to 1–1000 or zero for the provider default. The `skip` offset is a nonnegative signed 64-bit integer. The examples wire the success branch. Temporary provider failures retry under the manifest policy.

## Local verification

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to the Dex service address. From this package directory, replay the Go scenarios and exercise all eight Flows against a local HTTP provider.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
```

With a configured Contentful connection, start the Worker.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_space
```

Generate the FDG 2.0 graphs and run application lint.

```sh
dexcli visualize examples/get_entry.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-rust-get_entry
dexcli visualize examples/list_entries.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-rust-list_entries
dexcli visualize examples/get_asset.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-rust-get_asset
dexcli visualize examples/list_assets.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-rust-list_assets
dexcli visualize examples/get_content_type.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-rust-get_content_type
dexcli visualize examples/list_content_types.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-rust-list_content_types
dexcli visualize examples/get_space.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-rust-get_space
dexcli visualize examples/list_locales.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/contentful-rust-list_locales
```
