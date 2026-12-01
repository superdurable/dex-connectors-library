# MySQL for Rust

The Rust crate runs `query` in a read-only transaction on MySQL or MariaDB.
Write the SQL in application code and pass values in order for its `?`
placeholders. JSON null binds SQL NULL. Integers use typed driver values,
while exact decimals can be sent as strings. The result retains column names
and wire types. A row or response-byte limit selects `truncated` with the rows
that fit.

## Runnable refund lookup

Install the [example ledger schema](../go/examples/record-refund/schema.sql)
and configure a connection named `mysql` using the
[MySQL connection guide](../README.md#connection-setup). For local development
set `DEX_CONNECTOR_CONFIG_FILE` to the file shown in Dex Web Connections.
For a hosted project, use the Rust SDK's `DEX_PROJECT_*` settings.
Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex gRPC address.

Start Dex with `dexcli dev -open=false`, run `cargo run --example lookup_refund`
from this directory, and start `RustMysqlLookupRefund` with `{"orderId":"order-123"}`.

Generate the Flow Definition Graph from the [example source](examples/lookup_refund.rs).

```shell
dexcli visualize examples/lookup_refund.rs --language rust --flow RustMysqlLookupRefund --schema-version 2.0 --lint app --open=false --json --out /tmp/mysql-rust-lookup
```

Run the unit tests with `cargo test --locked --all-targets`. Run the native
database test with `cargo test --locked --test query_rows -- --include-ignored`.
Set `MYSQL_CONNECTOR_TEST_HOST`, `MYSQL_CONNECTOR_TEST_PORT`,
`MYSQL_CONNECTOR_TEST_DATABASE`, `MYSQL_CONNECTOR_TEST_USER`,
`MYSQL_CONNECTOR_TEST_PASSWORD`, and `MYSQL_CONNECTOR_TEST_SSL_MODE` for the
dedicated test database. For the example Worker test, use a loopback fixture
with `MYSQL_CONNECTOR_TEST_SSL_MODE=disabled`, start Dex, and run
`cargo test --locked --example lookup_refund -- --ignored`.
