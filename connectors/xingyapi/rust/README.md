# XingyAPI connector for Rust

The Worker accepts the instance GUID from the XingyAPI console. The `checked` branch returns the login status and the exact decimal account ID. An offline instance returns an empty account ID. Temporary upstream failures and rate limits retry under the Step policy.

Configure the `xingyapi` connection with an API key using the [connector guide](../README.md). The Worker resolves the key on each attempt.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

With the project connection configured, run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_instance_online_status`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/get_instance_online_status.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/xingyapi-rust
```
