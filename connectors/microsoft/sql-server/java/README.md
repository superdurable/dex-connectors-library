# Microsoft SQL Server for Java

The Java package provides `query`, `execute`, and `executeNonIdempotent` using
the Microsoft JDBC driver. Bind constant
T-SQL and its positional `@p1` through `@pN` values with `QueryRowsInput`. Use
`SqlServerClient.fromProject` to load the named connection and
`SqlServerSteps.newQueryRowsStep` to register the operation in an application.
The password is resolved on each call. Each query opens its own transaction,
returns bounded rows, and rolls back when the session closes. Give every result
column a unique alias. BIGINT, DECIMAL, and money values use strings to preserve
precision. Binary columns use base64.

Use `SqlServerSteps.newExecuteStatementStep` for statements that are safe to
repeat, such as an insert keyed by a stable order ID. Set
`idempotencyKeyPlaceholder` to bind the stable Call ID as the last value.
Use `SqlServerSteps.newExecuteStatementNonIdempotentStep` for relative
updates that must run at most once. An unconfirmed COMMIT in the fenced
operation selects `uncertain`. Reconcile the write in SQL Server before
resubmitting it. Use `maxRowsAffected` to roll back writes that affect too
many rows. Set `returnsOutputRows` to count and return bounded OUTPUT rows.

Use the [connection guide](../README.md#connection-setup) to create a SQL
authentication user restricted to the tables the Flow reads or writes. Java verifies
the server certificate in `mandatory` and `strict` modes. Set
`SQLSERVER_SSL_CA` on the Worker to use a private PEM certificate bundle.
Otherwise the JDBC driver uses the JVM trust store. Java supports
`trust-server-certificate` and loopback-only `disable`.

## Run the refund Flows

Use the [fixture ledger](examples/test-ledger.sql) in a disposable SQL Server
database. Set up a Dex project connection named `microsoft-sql-server` and
configure the Worker's `DEX_PROJECT_*` environment for its hosted project
snapshot. Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex gRPC address.

Start Dex with `dexcli dev -open=false`. Run `./gradlew lookupRefundWorker`
from this directory and start `JavaSqlServerLookupRefund` in Dex Web with
`{"orderId":"sql-server-java-fixture"}`.

Run `./gradlew refundWriteWorker` to serve both write Flows. Start them with
the following inputs from Dex Web.

- `JavaSqlServerRecordRefund` with `{"orderId":"order-123","amountUsd":"81.50"}`
  records one refund per order.
- `JavaSqlServerAddToDailyTotal` with `{"refundDate":"2026-12-01","amountUsd":"17.00"}`
  adds an adjustment to the seeded daily total. Reconcile an uncertain COMMIT
  before submitting another adjustment.

Generate the [example Flow](examples/io/superdurable/dexconnectors/sqlserver/LookupRefundFlow.java)
definitions with FDG 2.0 application linting.

```shell
dexcli visualize examples/io/superdurable/dexconnectors/sqlserver/LookupRefundFlow.java --language java --flow JavaSqlServerLookupRefund --schema-version 2.0 --lint app --open=false --json --out /tmp/sqlserver-java-lookup
dexcli visualize examples/io/superdurable/dexconnectors/sqlserver/RecordRefundFlow.java --language java --flow JavaSqlServerRecordRefund --schema-version 2.0 --lint app --open=false --json --out /tmp/sqlserver-java-record
dexcli visualize examples/io/superdurable/dexconnectors/sqlserver/AddToDailyTotalFlow.java --language java --flow JavaSqlServerAddToDailyTotal --schema-version 2.0 --lint app --open=false --json --out /tmp/sqlserver-java-adjust
```

Run `./gradlew test sqlServerTest dexDevTest` with a dedicated SQL Server
database and the `SQLSERVER_CONNECTOR_TEST_HOST`, `SQLSERVER_CONNECTOR_TEST_PORT`,
`SQLSERVER_CONNECTOR_TEST_DATABASE`, `SQLSERVER_CONNECTOR_TEST_USER`,
`SQLSERVER_CONNECTOR_TEST_PASSWORD`, and `SQLSERVER_CONNECTOR_TEST_ENCRYPT`
variables. `dexDevTest` also requires the fixture ledger and Dex Flow service.
Run `./gradlew tdsTest tdsDexDevTest` for protocol scenarios and Dex retries
against the fixture
served by `GOWORK=off go run ./internal/javaconnectorfixture -directory <dir>` from
the connector's Go module. Use the fixture's port and PEM certificate and its
synthetic `fixture` user, `fixture-password` password, and `fixture` database
with mandatory encryption.
