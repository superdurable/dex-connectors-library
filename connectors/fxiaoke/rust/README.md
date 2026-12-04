# FXiaoke CRM object metadata for Rust

The Worker uses the project connection named `fxiaoke`. Start the Flow with an empty JSON object to list the object definitions visible to the configured employee. Each result contains the API name, localized display name, and active flag in provider order. [Flow and Worker](examples/list_object_metadata.rs)

Select the OpenAPI cloud host for your organization and configure its employee ID, app ID, app secret and permanent code in Dex Web. The Worker acquires a short-lived access token and renews it after expiry or a credential change. [Connection setup](../README.md)

Run these commands from this package. The Worker integration test requires a running Dex server and serves provider responses locally.

```sh
cargo test --locked --tests
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --locked --example list_object_metadata
cargo run --example list_object_metadata
dexcli visualize examples/list_object_metadata.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/fxiaoke-rust --open=false
```

To build against the SDK in this checkout, add `--config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'` to the Cargo command.

The Rust graph analyzer reports the external Query Step as unresolved. The Worker test executes the result transition after retry.
