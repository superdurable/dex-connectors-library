# PostgreSQL for Rust

The Rust package provides three Steps. Each call opens a fresh connection
using the current password and binds positional `$1` parameters. The
connection closes at the end of the call.

| Operation | Step factory | Transaction |
| --- | --- | --- |
| `query` | `new_query_rows_step` | Read-only transaction with bounded rows |
| `execute` | `new_execute_statement_step` | Repeat-safe write that retries after an unknown COMMIT |
| `executeNonIdempotent` | `new_execute_statement_non_idempotent_step` | A write fenced by Dex heartbeats that selects `uncertain` after an unknown COMMIT |

Both writes roll back if `maxRowsAffected` or the RETURNING row limits
are exceeded. Set `idempotencyKeyPlaceholder` to the final position after
the supplied parameters to bind the stable Dex Call ID as a UUID. Use a
unique constraint or `ON CONFLICT` to make the write safe to repeat.
Use the non-idempotent Step for a relative update. If it reports
`uncertain`, reconcile the database before issuing another write.

The crate builds its own libpq and needs a C toolchain and OpenSSL development
headers. Set `sslMode` using the [PostgreSQL connection settings](../README.md#connection-setup).
For `verify-ca` or `verify-full`, the Worker uses its native root store, or the
PEM bundle named by `PGSSLROOTCERT`. The Worker uses a single connection with
no pool. For a Unix-domain socket, use `disable` and enter the absolute
socket directory as `host`.

Rows use the connector's [type mapping](../README.md#result-type-mapping).
For parameters, use JSON null for SQL NULL, JSON strings for exact numeric
text or PostgreSQL's textual bytea format, and JSON objects or arrays for
JSON columns. Result JSON is parsed into values with exact numeric precision.
JSON whitespace and object key order may change on re-encoding. Libpq
delivers one row at a time. The connector bounds encoded output and closes
the connection when it reaches a limit. Libpq can allocate a server message
before the connector applies that limit.

## Look up a refund

1. Create the ledger using [the example schema](../go/examples/record-refund/schema.sql).
   Grant the Worker role `SELECT` on `refund_ledger`.
2. In Dex Web **Connections**, create a PostgreSQL connection named
   `postgresql`. Set the host, database, login role, and password.
3. With the project's `DEX_PROJECT_*` environment and a running Dex Server,
   start the example Worker.

   ```bash
   cargo run --example lookup_refund
   ```

4. Start `RustPostgresqlLookupRefund` in Dex Web with an existing order ID
   such as `{"orderId":"order-88213"}`.

[The example](examples/lookup_refund.rs) owns the SQL as a constant and binds
the order ID as a parameter. It returns the refund ID and decimal amount for
the order, or an empty row set.

Generate its strict Flow Definition Graph 2.0 without opening a browser.

```bash
dexcli visualize examples/lookup_refund.rs --language rust --flow RustPostgresqlLookupRefund \
  --schema-version 2.0 --open=false --json --out -
```

## Write a refund or adjust the daily total

The [ledger insert](examples/record_refund.rs) records a refund at most
once per order. Grant its connection role `INSERT` and `SELECT` on
`refund_ledger`. Start `RustPostgresqlRecordRefund` with
`{"orderId":"order-88213","amountUsd":"17.30"}`. The result reports one or
zero affected rows.

The [daily total adjustment](examples/add_to_daily_total.rs) adds an amount
to one date's balance. Grant `INSERT`, `UPDATE`, and `SELECT` on
`refund_daily_totals`. Start `RustPostgresqlAddToDailyTotal` with
`{"refundDate":"2026-10-26","amountUsd":"17.30"}`. Starting a new Flow
authorizes a separate adjustment. Wire the optional `uncertain` branch in
your own Flow if you need it to initiate manual reconciliation.

Use the same Worker connection setup described above.

```bash
cargo run --example record_refund
cargo run --example add_to_daily_total
dexcli visualize examples/record_refund.rs --language rust --flow RustPostgresqlRecordRefund \
  --schema-version 2.0 --open=false --json --out -
dexcli visualize examples/add_to_daily_total.rs --language rust --flow RustPostgresqlAddToDailyTotal \
  --schema-version 2.0 --open=false --json --out -
```

## Tests

From this package directory, run the standalone tests.

```bash
cargo test --locked --test query_rows --test execute_statements
```

For the real PostgreSQL tests, point `POSTGRESQL_CONNECTOR_TEST_HOST`,
`_PORT`, `_DATABASE`, `_USER`, `_PASSWORD`, and `_SSL_MODE` at a disposable
password-authenticated database. The COMMIT acknowledgement test uses a
loopback relay and requires `HOST=127.0.0.1` with `SSL_MODE=disable` in
this fixture. Run the native tests separately, or use
`--include-ignored` to run both suites. For the Dex tests, also load the
ledger schema, insert a refund of `17.30` for order `dex-rust-fixture`, and
set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex Server.

```bash
cargo test --locked --test query_rows --test execute_statements -- --include-ignored
cargo test --locked --example lookup_refund --example record_refund \
  --example add_to_daily_total -- --include-ignored
```
