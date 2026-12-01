# PostgreSQL for Java

`PostgreSqlClient.queryRows` and `PostgreSqlSteps.newQueryRowsStep` run a
bound SQL statement in a read-only transaction. Each call resolves the
current password and opens a fresh connection.

Use an application-authored SQL constant with positional PostgreSQL
placeholders such as `$1`. Text and JSON scalar parameters travel as
PostgreSQL text; JSON objects and arrays can bind to JSON columns. Use JSON
null for SQL NULL. Numeric and bigint results use decimal strings. JSON
results retain numeric precision, though whitespace and object key order
can change after decoding. See the [result type mapping](../README.md#result-type-mapping).

The Java package uses PgJDBC and fetches result rows through a PostgreSQL
portal. The driver applies an additional wire-byte bound before allocating
row values. The connector applies `maxRows` and `maxResponseBytes` to its
decoded results. For TLS verification, use the JVM trust store or set
`PGSSLROOTCERT` to a PEM bundle. For a Unix-domain socket, enter the absolute
socket directory as `host` and select `disable` for `sslMode`.

## Run the refund lookup

1. Apply the [ledger schema](../go/examples/record-refund/schema.sql) and
   grant `SELECT` on `refund_ledger` to the Worker role.
2. In Dex Web **Connections**, create a PostgreSQL connection named
   `postgresql`. Enter its host, database, role, and password using the
   [connection guide](../README.md#connection-setup).
3. With the hosted project's `DEX_PROJECT_*` environment and a running Dex Server,
   start the Worker from this package directory.

   ```bash
   ./gradlew --include-build ../../../sdkjava lookupRefundWorker
   ```

4. In Dex Web, start `JavaPostgresqlLookupRefund` with an existing order
   ID such as `{"orderId":"order-88213"}`.

The [example](examples/io/superdurable/dexconnectors/postgresql/LookupRefundFlow.java)
returns the refund ID and exact amount, or an empty result if the order
has no ledger entry.

Generate its Flow Definition Graph 2.0 without opening a browser.

```bash
dexcli visualize examples/io/superdurable/dexconnectors/postgresql/LookupRefundFlow.java \
  --language java --flow JavaPostgresqlLookupRefund --schema-version 2.0 --open=false --json --out -
```

## Tests

```bash
./gradlew --include-build ../../../sdkjava test
```

For the native PostgreSQL suite, set `POSTGRESQL_CONNECTOR_TEST_HOST`,
`_PORT`, `_DATABASE`, `_USER`, `_PASSWORD`, and `_SSL_MODE` for a disposable
password-authenticated database. For the Dex example test, apply the
ledger schema, insert an order `dex-java-fixture` with amount `17.30`, and
set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex server.

```bash
./gradlew --include-build ../../../sdkjava postgresqlTest dexDevTest
```
