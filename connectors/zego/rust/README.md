# Zego connector for Rust

The Worker reads the current member count of a ZIM room. Each attempt signs a fresh nonce with the project ServerSecret. The `found` branch returns only the member count.

Configure the `zego` connection using the [connector guide](../README.md). The response limit is in bytes.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

With the project connection configured, run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_room_user_count`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/get_room_user_count.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/zego-rust
```
