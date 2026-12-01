# MySQL for Java

The Java connector provides the `query` operation. Each call resolves the
configured password, opens one MySQL or MariaDB connection, and returns bounded
rows from a server-side prepared statement inside a read-only transaction.
SQL is application-owned. Pass values separately as `JsonNode` parameters.
Use strings for exact decimals and integers that do not fit a signed 64-bit
integer. Use Jackson binary nodes for binary values supplied directly by Java.

## Runnable refund lookup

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

Run `./gradlew test mysqlTest dexDevTest` using a dedicated MySQL test database
configured with `MYSQL_CONNECTOR_TEST_HOST`, `MYSQL_CONNECTOR_TEST_PORT`,
`MYSQL_CONNECTOR_TEST_DATABASE`, `MYSQL_CONNECTOR_TEST_USER`,
`MYSQL_CONNECTOR_TEST_PASSWORD`, and `MYSQL_CONNECTOR_TEST_SSL_MODE`. The
`dexDevTest` task also requires a running Dex server. It checks the example
Worker against the native database.
