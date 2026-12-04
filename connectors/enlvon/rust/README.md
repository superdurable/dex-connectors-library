# Enlvon connector for Rust

The Query searches the electricity policy directory and returns titles, dates, sources and original links. Omitting `topK` requests the provider default. The client defaults to a 10-second timeout and a 2 MiB response limit. A search result containing the connection's API key selects the terminal `defect` branch.

The [runnable Flow](examples/search_policies.rs) binds `searchPolicies` to the static `enlvon` connection. Follow the [provider setup instructions](../README.md) to supply credentials through Dex Web Connections. The Worker reads the project's connection configuration.

## Run locally

Start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to its Flow service address, and run these commands from this package directory. The tests replay Go-recorded provider responses and exercise retry and persistence through a Dex Worker using a local HTTP fixture.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
dexcli visualize examples/search_policies.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/enlvon-rust
```

The static graph shows the SDK Query as an external Step. The Worker integration test exercises its transition to the result Step.

With the project connection configured, start the Worker from the same directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example search_policies
```
