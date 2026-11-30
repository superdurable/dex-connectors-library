# Suxin connector for Rust

The Worker lists the organizations accessible to the connected application. Each attempt obtains a short-lived token and a user ID. The `listed` branch returns each organization’s ID, name, entity type and certification status. The Flow starts with `{}`.

Configure the `suxin` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Set `DEX_CONNECTOR_CONFIG_FILE` to the connection file saved by Dex Web, then run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_organizations`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/list_organizations.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/suxin-rust
```

Dex CLI v1.48.1 reports an unresolved SDK `QueryStep` and an unreachable completion Step in this source graph. The Worker integration test exercises that transition. The [Go example](../go/examples/organization-directory/) also renders the connector binding in Dex Web.
