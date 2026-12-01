# Microsoft SQL Server for Rust

The Rust crate provides `query` using Microsoft's TDS driver. Use
`Client::from_project` to load the named connection and
`new_query_rows_step` to bind the operation. Each call resolves the current
password and opens a separate transaction. The connection closes without
committing the transaction.

Write constant T-SQL and bind values through positional `@p1` through `@pN`
placeholders. Give every returned column a unique name. BIGINT, DECIMAL, and
money values use strings, and binary values use base64. Fractional timestamp
precision is preserved. A row or response-byte limit selects `truncated`
with the rows that fit. The Worker also limits the size of LOBs the server
returns so it can bound even legacy TEXT, NTEXT, and IMAGE values.

Use the [connection guide](../README.md#connection-setup) to create a SQL
authentication user with access to the tables the Flow queries. The Rust
driver uses the Worker's platform trust store for `mandatory` and `strict`.
Install private roots there. On Linux, the Worker can use an OpenSSL
`SSL_CERT_FILE` bundle that includes the private roots.

## Run the refund lookup

Seed a disposable SQL Server database using the
[example ledger](../java/examples/test-ledger.sql). Create a Dex project
connection named `microsoft-sql-server`, configure the Worker's `DEX_PROJECT_*`
environment, and set `DEX_FLOW_SERVICE_ADDRESS` to the Dex gRPC address.

Start Dex with `dexcli dev -open=false`. Run `cargo run --example lookup_refund`
from this directory. Start `RustSqlServerLookupRefund` in Dex Web with
`{"orderId":"sql-server-java-fixture"}`.

Generate the [example's Flow graph](examples/lookup_refund.rs) with FDG 2.0
application linting.

```shell
dexcli visualize examples/lookup_refund.rs --language rust --flow RustSqlServerLookupRefund --schema-version 2.0 --lint app --open=false --json --out /tmp/sqlserver-rust-lookup
```

Use a disposable SQL Server database and the `SQLSERVER_CONNECTOR_TEST_HOST`,
`SQLSERVER_CONNECTOR_TEST_PORT`, `SQLSERVER_CONNECTOR_TEST_DATABASE`,
`SQLSERVER_CONNECTOR_TEST_USER`, `SQLSERVER_CONNECTOR_TEST_PASSWORD`, and
`SQLSERVER_CONNECTOR_TEST_ENCRYPT` variables to run the native integration
test. The example test also requires the fixture ledger and a running Dex
Flow service.

```shell
cargo test --test query_rows decodes_native_values_and_caps_plp_before_reading_the_entire_value -- --ignored
cargo test --example lookup_refund -- --ignored
```

The [shared scripted TDS fixture](../go/internal/javaconnectorfixture/main.go)
exercises bounded streaming reads, timeout handling, server errors, and
rejected credentials. To run `runs_parameters_and_classifies_tds_responses`,
use the fixture's loopback port and synthetic credentials with
`trust-server-certificate`.
