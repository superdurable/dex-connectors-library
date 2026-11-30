# Sensors Data connector for Rust

`listCampaigns` reads one page from your Sensors Data Analytics project. Set `pageNum` to a zero-based index up to 100000. Set `pageSize` to a value from 1 through 1000, or zero for 20 campaigns. The `listed` branch returns the provider's pagination and campaign metadata. The example wires that branch. A validation error, provider rejection, or malformed response fails the example Flow. HTTP 408, 429, server errors, and interrupted reads retry.

Configure the named `sensorsdata` connection in [Dex Web](../README.md#java-and-rust). The [Worker](examples/list_campaigns.rs) loads the project's settings and resolves its credentials on each attempt. Set the local connection file in `DEX_CONNECTOR_CONFIG_FILE` and the address of your running Dex service in `DEX_FLOW_SERVICE_ADDRESS`.

From this directory, render the graph and start the Worker.

```sh
dexcli visualize examples/list_campaigns.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/sensorsdata-rust-flow
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --locked --example list_campaigns
```

Start `RustSensorsDataCampaignCatalog` with a page number and size. Run the Go-recorded provider cases and the Worker integration test against a running local Dex service.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```
