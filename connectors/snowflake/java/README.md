# Snowflake Java connector

`SnowflakeClient.cancelStatement()` cancels a statement using the UUID-shaped handle returned by the Snowflake SQL API. Configure the connection named `snowflake` with an account identifier and either a programmatic access token or a key pair. Each key-pair request uses a fresh RS256 JWT. [Snowflake connection setup](../README.md)

The Worker registers `JavaSnowflakeCancelStatement`. Start it from this directory with the project environment configured, then supply the statement handle in the `statementHandle` field. The successful `canceled` branch returns the handle. Repeated attempts use the same Snowflake request ID. [Runnable Flow](examples/io/superdurable/dexconnectors/snowflake/CancelStatementFlow.java)

```sh
./gradlew --include-build ../../../sdkjava snowflakeWorker
```

Build and test against the repository's Java SDK. Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex development service for the Worker test, which sends two HTTP requests to a local Snowflake stand-in and verifies the stable request ID after a 503. The unit suite checks the cancellation recordings and verifies the JWT signature, issuer fingerprint and expiration using an ephemeral RSA key.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/snowflake/CancelStatementFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/snowflake-java-cancel
```

The current Java visualizer reports the SDK mutation Step as unresolved and its completion Step as unreachable. The Worker test exercises that transition.
