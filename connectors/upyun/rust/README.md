# Upyun connector for Rust

The Worker signs a storage usage request with the operator password. The `read` branch returns the configured bucket’s storage usage in bytes.

Configure the `upyun` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

With the project connection configured, run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_service_usage`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/get_service_usage.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/upyun-rust
```
