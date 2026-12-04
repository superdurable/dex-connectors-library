# RongCloud connector for Rust

The Worker accepts an IM user ID of 1–64 ASCII letters or digits. The `checked` branch returns `isOnline`. RongCloud throttling and temporary outages retry under the Step policy. Each attempt resolves the current App Key and App Secret and signs a new nonce and timestamp.

Configure the `rongcloud` connection using the [connector guide](../README.md). The optional base URL selects the domestic API or a trusted backup. The response size limit is in bytes.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

With the project connection configured, run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example check_user_online`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/check_user_online.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/rongcloud-rust
```
