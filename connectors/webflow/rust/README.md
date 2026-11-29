# Webflow connector for Rust

Read site collections, collection schemas, and staged or published CMS items in Dex Flows.
Bind the static `webflow` connection to a Webflow site token with CMS read permission. The client resolves the token before each HTTP attempt. [Connection setup](../README.md#authorization-and-configuration)

| Operation | Step factory | Runnable Flow |
| --- | --- | --- |
| `listCollections` | `new_list_collections_step` | [ListCollections](examples/list_collections.rs) |
| `getCollection` | `new_get_collection_step` | [GetCollection](examples/get_collection.rs) |
| `listCollectionItems` | `new_list_collection_items_step` | [ListCollectionItems](examples/list_collection_items.rs) |
| `getCollectionItem` | `new_get_collection_item_step` | [GetCollectionItem](examples/get_collection_item.rs) |
| `listLiveCollectionItems` | `new_list_live_collection_items_step` | [ListLiveCollectionItems](examples/list_live_collection_items.rs) |
| `getLiveCollectionItem` | `new_get_live_collection_item_step` | [GetLiveCollectionItem](examples/get_live_collection_item.rs) |

Each CMS ID is 24 hexadecimal characters. Both item lists accept a limit from 0 to 100 and a nonnegative offset. Zero omits the corresponding query parameter.

Lists select `listed`. Single-resource reads select `found`. HTTP 404 selects `providerRejected` for item lists and `notFound` for the other reads. The connector retries HTTP 408, 409, 429, 5xx and interrupted requests within the Step retry policy. Successful outputs contain the provider document in `data`.

## Run an example

Start Dex with `dexcli dev -open=false` and load the project environment for the Worker. If using a custom Dex address, set `DEX_FLOW_SERVICE_ADDRESS`.

Each example starts its own Worker. From this directory, run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_collections`. Start `RustWebflowListCollections` with a site ID. [Worker entrypoint](examples/list_collections.rs)

Run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked` to replay the Go scenarios and exercise each Flow against a local HTTP server that returns a 503 before succeeding.

Generate a strict FDG 2.0 graph with `dexcli visualize examples/list_collections.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/webflow-rust-collections`.

The CLI writes valid FDG 2.0 graphs for all six examples. It reports `step_type_unresolved` for the SDK Query Step and `unreachable_step` for its completion target. The Worker tests exercise both Steps in each Flow.
