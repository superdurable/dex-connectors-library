# Microsoft SQL Server for Java

The Java package provides `query` using the Microsoft JDBC driver. Bind constant
T-SQL and its positional `@p1` through `@pN` values with `QueryRowsInput`. Use
`SqlServerClient.fromProject` to load the named connection and
`SqlServerSteps.newQueryRowsStep` to register the operation in an application.
The password is resolved on each call. Each query opens its own transaction,
returns bounded rows, and rolls back when the session closes. Give every result
column a unique alias. BIGINT, DECIMAL, and money values use strings to preserve
precision. Binary columns use base64.

Use the [connection guide](../README.md#connection-setup) to create a SQL
authentication user restricted to the tables the Flow queries. Java verifies
the server certificate in `mandatory` and `strict` modes. Set
`SQLSERVER_SSL_CA` on the Worker to use a private PEM certificate bundle.
Otherwise the JDBC driver uses the JVM trust store. Java supports
`trust-server-certificate` and loopback-only `disable`.

## Run the refund lookup

Use the [fixture ledger](examples/test-ledger.sql) in a disposable SQL Server
database. Set up a Dex project connection named `microsoft-sql-server` and
configure the Worker's `DEX_PROJECT_*` environment for its hosted project
snapshot. Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex gRPC address.

Start Dex with `dexcli dev -open=false`. Run `./gradlew lookupRefundWorker`
from this directory and start `JavaSqlServerLookupRefund` in Dex Web with
`{"orderId":"sql-server-java-fixture"}`.

Generate the [example Flow](examples/io/superdurable/dexconnectors/sqlserver/LookupRefundFlow.java)
definition with FDG 2.0 application linting.

```shell
dexcli visualize examples/io/superdurable/dexconnectors/sqlserver/LookupRefundFlow.java --language java --flow JavaSqlServerLookupRefund --schema-version 2.0 --lint app --open=false --json --out /tmp/sqlserver-java-lookup
```

Run `./gradlew test sqlServerTest dexDevTest` with a dedicated SQL Server
database and the `SQLSERVER_CONNECTOR_TEST_HOST`, `SQLSERVER_CONNECTOR_TEST_PORT`,
`SQLSERVER_CONNECTOR_TEST_DATABASE`, `SQLSERVER_CONNECTOR_TEST_USER`,
`SQLSERVER_CONNECTOR_TEST_PASSWORD`, and `SQLSERVER_CONNECTOR_TEST_ENCRYPT`
variables. `dexDevTest` also requires the fixture ledger and Dex Flow service.
The scripted TDS suite is available as `./gradlew tdsTest` against the fixture
served by `GOWORK=off go run ./internal/javaqueryfixture -directory <dir>` from
the connector's Go module. Use the fixture's port and PEM certificate and its
synthetic `fixture` user, `fixture-password` password, and `fixture` database
with mandatory encryption.
