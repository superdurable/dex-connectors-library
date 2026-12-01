# PostgreSQL for Rust

The Rust package provides the `query` operation through `Client::query_rows`
and `new_query_rows_step`. Each call opens a fresh connection using the
current password, binds positional `$1` parameters, and reads the result in
a read-only transaction. The connection closes at the end of the call.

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

## Tests

From this package directory, run the standalone tests.

```bash
cargo test --locked --test query_rows
```

For the real PostgreSQL test, point `POSTGRESQL_CONNECTOR_TEST_HOST`,
`_PORT`, `_DATABASE`, `_USER`, `_PASSWORD`, and `_SSL_MODE` at a disposable
password-authenticated database. Run the native test separately, or use
`--include-ignored` to run both suites. For the Dex test, also load the
ledger schema, insert a refund of `17.30` for order `dex-rust-fixture`, and
set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex Server.

```bash
cargo test --locked --test query_rows -- --include-ignored
cargo test --locked --example lookup_refund -- --include-ignored
```
