# Vivo connector for Rust

The Worker accepts an Android package name. The `found` branch returns the package name, version name and version code. An app without a published version selects `noData`. Each attempt signs the package name and timestamp with the configured developer credentials.

Configure the `vivo` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

With the project connection configured, run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_online_version`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/get_online_version.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/vivo-rust
```
