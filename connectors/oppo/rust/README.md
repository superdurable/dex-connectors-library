# Oppo connector for Rust

The Worker reads the daily push quota for the configured app. Each attempt exchanges a signed timestamp for a fresh auth token, then queries the feedback endpoint. The `found` branch returns the total, consumed and remaining quota.

Configure the `oppo` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

With the project connection configured, run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_push_quota`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/get_push_quota.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/oppo-rust
```
