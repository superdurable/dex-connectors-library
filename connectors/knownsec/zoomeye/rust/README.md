# ZoomEye account quota for Rust

The [Worker](examples/get_account_quota.rs) registers `RustZoomEyeAccountQuota`. It reads the `zoomeye` connection from the project's environment and resolves its API key for each request. Configure that connection using the [connection guide](../README.md) and set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service. From the connector's Rust directory, run the following command.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' run --locked --example get_account_quota
```

Start the Flow with `{}`. Its result contains the subscription plan and both point balances as strings, preserving leading zeros and up to 30 decimal digits.

To replay the Go fixtures and exercise the Worker against a loopback HTTP provider, run the tests with the same local SDK. The provider returns 503 on the first request and a quota response on the second.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' test --locked --all-targets
dexcli visualize examples/get_account_quota.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/zoomeye-rust-account-quota --open=false
```

The source visualizer reports the SDK Query Step as unresolved. The Worker test verifies its transition to completion.
