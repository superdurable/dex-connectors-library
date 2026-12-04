# Aqara device list for Rust

The example Worker opens the project connection named `aqara` and registers the device list Flow. A request selects a one-based page and up to one hundred devices. Zero selects page one or fifty devices, respectively. Results preserve signed 64-bit counts and the state of each device. [Runnable example](examples/list_devices.rs)

Configure the AppID, KeyID, AppKey and authorized access token in Dex Web. Each attempt resolves the credentials and signs a fresh nonce and timestamp. Replace the access token in the connection when it expires. [Connection setup](../README.md)

From this crate, run the provider scenarios or start the Worker with your configured Dex project. The example test requires a Dex server and uses a local HTTP provider.

```sh
cargo test --locked --tests
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --locked --example list_devices
cargo run --example list_devices
dexcli visualize examples/list_devices.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/aqara-rust --open=false
```

To use the matching SDK in this checkout, add `--config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'` to the Cargo command. The Rust static analyzer reports the external Query Step as unresolved. The Worker test exercises its result transition after HTTP 503.
