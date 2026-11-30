# Honor connector for Rust

The Worker accepts an Android package name. Each attempt exchanges the connection credentials for a short-lived token and looks up the owned app. The `found` branch returns its package name and numeric app ID. An empty result selects `notFound`.

Configure the `honor` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Set `DEX_CONNECTOR_CONFIG_FILE` to the connection file saved by Dex Web, then run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example lookup_app_id`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/lookup_app_id.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/honor-rust
```

Dex CLI v1.48.1 reports an unresolved SDK `QueryStep` and an unreachable completion Step in this source graph. The Worker integration test exercises that transition. The [Go example](../go/examples/lookup-app-id/) also renders the connector binding in Dex Web.
