# MySQL for Java

The Java connector provides `query`, `execute`, and `executeNonIdempotent`.
Each call resolves the stored password, opens a MySQL or MariaDB connection,
and binds application-owned SQL through a server-side prepared statement.
Pass values separately as `JsonNode` parameters.
Use strings for exact decimals and integers that do not fit a signed 64-bit
integer. Use Jackson binary nodes for binary values supplied directly by Java.

`query` runs in a read-only transaction and returns bounded rows. `execute`
commits a write the application has made repeat-safe and retries if MySQL
does not confirm COMMIT. `executeNonIdempotent` commits behind a durable
single-dispatch fence in a sync Step. An unconfirmed COMMIT selects
`uncertain` and requires application reconciliation. Both write operations
roll back on affected-row or RETURNING limits. Results include the affected-row
count, last insert ID, warning count, and any MariaDB RETURNING rows.

## Runnable refund Flows

Set up the [example ledger schema](../go/examples/record-refund/schema.sql).
Configure a connection named `mysql` with the [MySQL connection guide](../README.md#connection-setup).
The Worker loads the connection from a versioned hosted project snapshot using
the Java SDK's `DEX_PROJECT_*` environment. Set `DEX_FLOW_SERVICE_ADDRESS`
to the Dex gRPC address.

Start Dex with `dexcli dev -open=false`, run `./gradlew lookupRefundWorker` from
this directory, and start `JavaMysqlLookupRefund` with `{"orderId":"order-123"}`.

Generate the strict Flow Definition Graph from the [example source](examples/io/superdurable/dexconnectors/mysql/LookupRefundFlow.java).

```shell
dexcli visualize examples/io/superdurable/dexconnectors/mysql/LookupRefundFlow.java --language java --flow JavaMysqlLookupRefund --schema-version 2.0 --lint app --open=false --json --out /tmp/mysql-java-lookup
```

Run `./gradlew refundWriteWorker` to serve the two write Flows.

- Start `JavaMysqlRecordRefund` with `{"orderId":"order-123","amountUsd":"10.25"}`
  to record one ledger entry per order.
- Start `JavaMysqlAddToDailyTotal` with `{"refundDate":"2026-12-01","amountUsd":"10.25"}`
  to add a relative adjustment. Reconcile the daily total before resubmitting
  if the Flow reports an uncertain COMMIT.

Generate their strict FDG 2.0 definitions using the same options as the lookup.

```shell
dexcli visualize examples/io/superdurable/dexconnectors/mysql/RecordRefundFlow.java --language java --flow JavaMysqlRecordRefund --schema-version 2.0 --lint app --open=false --json --out /tmp/mysql-java-record
dexcli visualize examples/io/superdurable/dexconnectors/mysql/AddToDailyTotalFlow.java --language java --flow JavaMysqlAddToDailyTotal --schema-version 2.0 --lint app --open=false --json --out /tmp/mysql-java-adjust
```

Run `./gradlew test mysqlTest dexDevTest` using a dedicated MySQL test database
configured with `MYSQL_CONNECTOR_TEST_HOST`, `MYSQL_CONNECTOR_TEST_PORT`,
`MYSQL_CONNECTOR_TEST_DATABASE`, `MYSQL_CONNECTOR_TEST_USER`,
`MYSQL_CONNECTOR_TEST_PASSWORD`, and `MYSQL_CONNECTOR_TEST_SSL_MODE`. The
`dexDevTest` task also requires a running Dex server. It checks the example
Workers against the native database, including lost COMMIT replies and a
definite rollback. Run `./gradlew mariaDbTest` against a MariaDB fixture using
the same variables to verify RETURNING output and rollback on overflow.
