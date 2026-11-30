# Easemob user lookup for Rust

The Worker opens the project connection named `easemob`. Pass the registered IM user ID in `userId` to retrieve the corresponding account. The output includes the UUID, signed 64-bit timestamps in Unix milliseconds, activation status, and push nickname. [Runnable Flow and Worker](examples/get_user_detail.rs)

Use the REST host and credentials for the same Easemob application. The Worker caches the App Token until shortly before expiry and refreshes it once if the user endpoint returns HTTP 401. [Connection setup](../README.md)

Run the provider scenarios and the example from this crate. The example test requires a running Dex server and uses a local HTTP provider.

```sh
cargo test --locked --tests
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --locked --example get_user_detail
cargo run --example get_user_detail
dexcli visualize examples/get_user_detail.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/easemob-rust --open=false
```

To build against the SDK in this checkout, add `--config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'` to the Cargo command.

The Rust graph analyzer reports the external Query Step as unresolved. The Worker test exercises the result transition after a retry.
