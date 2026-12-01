# Snowflake Rust connector

Configure a Dex connection named `snowflake` with an account identifier and either a programmatic access token or a key pair. The client resolves credentials for each request and signs a fresh RS256 JWT when using a key pair. [Snowflake connection setup](../README.md)

The cancellation Step takes a UUID-shaped Snowflake statement handle. A successful attempt returns that handle on `canceled`. A retry reuses the same request ID. After a previous attempt, a complete 422 response can confirm that the statement stopped unless Snowflake explicitly reports an unknown handle. [Runnable cancellation Flow](examples/cancel_statement.rs)

From this directory, run the example with the project environment configured.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --locked --example cancel_statement
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex development service for the Worker test. The test uses a loopback Snowflake stand-in to verify that a 503 triggers a retry with the same request ID and that a subsequent response confirming the statement stopped completes the Flow.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
dexcli visualize examples/cancel_statement.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/snowflake-rust-cancel
```
