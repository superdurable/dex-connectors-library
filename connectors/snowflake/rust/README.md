# Snowflake Rust connector

Configure a Dex connection named `snowflake` with an account identifier and either a programmatic access token or a key pair. The client resolves credentials for each request and signs a fresh RS256 JWT when using a key pair. [Snowflake connection setup](../README.md)

The submission Step sends one parameterized SQL statement with `async=true`, `retry=true`, and a stable request ID. It returns the Snowflake statement handle and creation time when available. Use SQL placeholders for runtime values. Bind text, booleans, numbers and NULL directly, or use typed bindings for exact decimals, binary, JSON and timestamps. [Runnable submission Flow](examples/submit_statement.rs)

The cancellation Step takes a UUID-shaped Snowflake statement handle. A successful attempt returns that handle on `canceled`. A retry reuses the same request ID. After a previous attempt, a complete 422 response can confirm that the statement stopped unless Snowflake explicitly reports an unknown handle. [Runnable cancellation Flow](examples/cancel_statement.rs)

From this directory, run either example with the project environment configured.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --locked --example submit_statement
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex development service for the Worker test. These tests use a loopback Snowflake stand-in. Both Flows reuse their request ID after a 503. The submission Flow returns the accepted handle and the cancellation Flow completes when the provider confirms the statement stopped.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
dexcli visualize examples/submit_statement.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/snowflake-rust-submit
```

Submission buffers at most 256 MiB of response bytes, applies the same cap after gzip decompression, and skips result rows while decoding the acknowledgment. The Rust visualizer reports unresolved SDK Step and completion target diagnostics. Both flows exercise those transitions in the Worker tests.
