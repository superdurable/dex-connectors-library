# Microsoft SQL Server for Rust

The Rust crate provides `query`, `execute`, and `executeNonIdempotent`
using Microsoft's TDS driver. Use
`Client::from_project` to load the named connection and
`new_query_rows_step` to bind the operation. Each call resolves the current
password and opens a separate transaction. Queries close the connection
and roll back the transaction.

Write constant T-SQL and bind values through positional `@p1` through `@pN`
placeholders. Give every returned column a unique name. BIGINT, DECIMAL, and
money values use strings, and binary values use base64. Fractional timestamp
precision is preserved. A row or response-byte limit selects `truncated`
with the rows that fit. The Worker also limits the size of LOBs the server
returns so it can bound even legacy TEXT, NTEXT, and IMAGE values.

Use `new_execute_statement_step` for writes the application has made repeat-safe.
The connector retries an unconfirmed COMMIT and binds the stable Call ID when
`idempotency_key_placeholder` identifies the final parameter. Use
`new_execute_statement_non_idempotent_step` for relative writes that must
commit at most once. The synchronous Step checkpoints the dispatch claim
before COMMIT. When it selects `uncertain`, reconcile the value in SQL Server
before submitting another write. Set `max_rows_affected` to roll back a write
that exceeds its row limit. Set `returns_output_rows` to return and count
bounded OUTPUT rows. An OUTPUT result that exceeds the bound rolls back.

Use the [connection guide](../README.md#connection-setup) to create a SQL
authentication user with access to the tables the Flow reads or writes. The Rust
driver uses the Worker's platform trust store for `mandatory` and `strict`.
Install private roots there. On Linux, the Worker can use an OpenSSL
`SSL_CERT_FILE` bundle that includes the private roots.

## Run the refund Flows

Seed a disposable SQL Server database using the
[example ledger](../java/examples/test-ledger.sql). Create a Dex project
connection named `microsoft-sql-server`, configure the Worker's `DEX_PROJECT_*`
environment, and set `DEX_FLOW_SERVICE_ADDRESS` to the Dex gRPC address.

Start Dex with `dexcli dev -open=false`. Run `cargo run --example lookup_refund`
from this directory. Start `RustSqlServerLookupRefund` in Dex Web with
`{"orderId":"sql-server-java-fixture"}`.

Run `cargo run --example record_refund` and start `RustSqlServerRecordRefund`
with `{"orderId":"order-123","amountUsd":"81.50"}` to record one refund per order.
Run `cargo run --example add_to_daily_total` and start `RustSqlServerAddToDailyTotal`
with `{"refundDate":"2026-12-01","amountUsd":"17.00"}` to adjust the seeded daily total.

Generate the FDG 2.0 graphs for the [lookup](examples/lookup_refund.rs),
[refund insert](examples/record_refund.rs), and [adjustment](examples/add_to_daily_total.rs).

```shell
dexcli visualize examples/lookup_refund.rs --language rust --flow RustSqlServerLookupRefund --schema-version 2.0 --lint app --open=false --json --out /tmp/sqlserver-rust-lookup
dexcli visualize examples/record_refund.rs --language rust --flow RustSqlServerRecordRefund --schema-version 2.0 --lint app --open=false --json --out /tmp/sqlserver-rust-record
dexcli visualize examples/add_to_daily_total.rs --language rust --flow RustSqlServerAddToDailyTotal --schema-version 2.0 --lint app --open=false --json --out /tmp/sqlserver-rust-adjust
```

Use a disposable SQL Server database and the `SQLSERVER_CONNECTOR_TEST_HOST`,
`SQLSERVER_CONNECTOR_TEST_PORT`, `SQLSERVER_CONNECTOR_TEST_DATABASE`,
`SQLSERVER_CONNECTOR_TEST_USER`, `SQLSERVER_CONNECTOR_TEST_PASSWORD`, and
`SQLSERVER_CONNECTOR_TEST_ENCRYPT` variables to run the native integration
test. The example test also requires the fixture ledger and a running Dex
Flow service.

```shell
cargo test --test query_rows decodes_native_values_and_caps_plp_before_reading_the_entire_value -- --ignored
cargo test --test execute_statements native_affected_row_limit -- --ignored
cargo test --example lookup_refund -- --ignored
cargo test --examples commits_native -- --ignored
```

The [shared scripted TDS fixture](../go/internal/javaconnectorfixture/main.go)
exercises streaming limits, timeouts, server errors, rejected credentials,
and COMMIT failures across Dex retries. Use the fixture's loopback port
and synthetic credentials with `trust-server-certificate`.

```shell
cargo test --test query_rows runs_parameters_and_classifies_tds_responses -- --ignored
cargo test --test execute_statements enforces_write_limits -- --ignored
cargo test --example record_refund retries_lost_commit_reply -- --ignored
cargo test --example add_to_daily_total -- --ignored --skip commits_native_daily_total_once
```
