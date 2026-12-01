# MySQL for Rust

The Rust crate supports `query`, `execute`, and `executeNonIdempotent` on
MySQL and MariaDB. The query runs in a read-only transaction.
Write the SQL in application code and pass values in order for its `?`
placeholders. JSON null binds SQL NULL. Integers use typed driver values,
while exact decimals can be sent as strings. The result retains column names
and wire types. A row or response-byte limit selects `truncated` with the rows
that fit.

`execute` commits a parameterized write the application has made repeat-safe.
An unconfirmed COMMIT returns Retry. `executeNonIdempotent` records a durable
claim before sending COMMIT and selects `uncertain` if the outcome is unknown.
Both operations roll back on affected-row or RETURNING limits. The output
includes affected rows, the last insert ID, warning count, and any MariaDB
RETURNING rows.

## Runnable refund Flows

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

The write examples use the same connection and schema.

- Run `cargo run --example record_refund` and start `RustMysqlRecordRefund`
  with `{"orderId":"order-123","amountUsd":"10.25"}` to record one refund for the order.
- Run `cargo run --example add_to_daily_total` and start `RustMysqlAddToDailyTotal`
  with `{"refundDate":"2026-12-01","amountUsd":"10.25"}`. Reconcile the balance
  before resubmitting if COMMIT is unconfirmed.

Generate the write graphs from their runnable examples.

```shell
dexcli visualize examples/record_refund.rs --language rust --flow RustMysqlRecordRefund --schema-version 2.0 --lint app --open=false --json --out /tmp/mysql-rust-record
dexcli visualize examples/add_to_daily_total.rs --language rust --flow RustMysqlAddToDailyTotal --schema-version 2.0 --lint app --open=false --json --out /tmp/mysql-rust-daily-total
```

Run the unit tests with `cargo test --locked --all-targets`. Run the native
database test with `cargo test --locked --test query_rows -- --include-ignored`.
Set `MYSQL_CONNECTOR_TEST_HOST`, `MYSQL_CONNECTOR_TEST_PORT`,
`MYSQL_CONNECTOR_TEST_DATABASE`, `MYSQL_CONNECTOR_TEST_USER`,
`MYSQL_CONNECTOR_TEST_PASSWORD`, and `MYSQL_CONNECTOR_TEST_SSL_MODE` for the
dedicated test database. For the example Worker test, use a loopback fixture
with `MYSQL_CONNECTOR_TEST_SSL_MODE=disabled`, start Dex, and run
`cargo test --locked --examples -- --ignored`. The write fixtures drop an
acknowledged COMMIT reply or prove a rollback and verify the resulting data.

Run `cargo test --locked --test execute_statements repeat_safe_upsert -- --ignored`
against MySQL, or `cargo test --locked --test execute_statements maria_db_returning -- --ignored`
against MariaDB.
