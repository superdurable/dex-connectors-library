# Snowflake Rust connector

Configure a Dex connection named `snowflake` with an account identifier and either a programmatic access token or a key pair. The client resolves credentials for each request and signs a fresh RS256 JWT when using a key pair. [Snowflake connection setup](../README.md)

The submission Step sends one parameterized SQL statement with `async=true`, `retry=true`, and a stable request ID. It returns the Snowflake statement handle and creation time when available. Use SQL placeholders for runtime values. Bind text, booleans, numbers and NULL directly, or use typed bindings for exact decimals, binary, JSON and timestamps. [Runnable submission Flow](examples/submit_statement.rs)

The result Step reads one zero-based partition without waiting for the statement to finish. Pass the partition-zero columns to subsequent partition reads. It returns `running`, `completed`, or `truncated` according to the provider status and configured row and byte limits. Large fixed numbers and decimals are returned as exact text. Semi-structured JSON preserves large integers and fractional precision. [Runnable result Flow](examples/get_statement_result.rs)

The cancellation Step takes a UUID-shaped Snowflake statement handle. A successful attempt returns that handle on `canceled`. A retry reuses the same request ID. After a previous attempt, a complete 422 response can confirm that the statement stopped unless Snowflake explicitly reports an unknown handle. [Runnable cancellation Flow](examples/cancel_statement.rs)

From this directory, run an example with the project environment configured.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --locked --example submit_statement
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex development service for the Worker test. These tests use a loopback Snowflake stand-in. The mutation Flows reuse their request IDs after a 503. The result Flow retries the same partition read. The submission Flow returns the accepted handle and the cancellation Flow completes when the provider confirms the statement stopped.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
dexcli visualize examples/submit_statement.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/snowflake-rust-submit
```

Submission and result reads buffer at most 256 MiB of response bytes and apply the same cap after gzip decompression. Submission skips result rows. The result decoder retains rows within the configured limits. The Rust visualizer reports unresolved SDK Step and completion target diagnostics. The examples exercise those transitions in the Worker tests.
