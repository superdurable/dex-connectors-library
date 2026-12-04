# Snowflake Java connector

`SnowflakeClient.cancelStatement()` cancels a statement using the UUID-shaped handle returned by the Snowflake SQL API. Configure the connection named `snowflake` with an account identifier and either a programmatic access token or a key pair. Each key-pair request uses a fresh RS256 JWT. [Snowflake connection setup](../README.md)

The Worker registers `JavaSnowflakeSubmitStatement`, `JavaSnowflakeGetStatementResult`, and `JavaSnowflakeCancelStatement`. The submission example takes an account ID, binds it to a question-mark placeholder, and returns the statement handle and the creation time when supplied. Each attempt sends the same request ID with `async=true` and `retry=true`. [Submission example](examples/io/superdurable/dexconnectors/snowflake/SubmitStatementFlow.java)

`SubmitStatementInput` accepts SQL NULL, text, booleans, integer and finite floating-point values. Use `BigDecimal` for exact decimal text, `byte[]` for BINARY, `OffsetDateTime` for TIMESTAMP_TZ, or a Jackson `JsonNode` for JSON text. Binary, temporal, JSON and decimal bindings retain their types when serialized as Step input.

The result example takes a statement handle and reads partition zero once. In application code, pass the returned columns when requesting a later partition. Results honor the connection's row and byte limits and distinguish `running`, `completed`, and `truncated`. Fixed values with large precision or a nonzero scale are returned as exact text. [Result example](examples/io/superdurable/dexconnectors/snowflake/GetStatementResultFlow.java)

For cancellation, use `JavaSnowflakeCancelStatement`. Start it from this directory with the project environment configured, then supply the statement handle in the `statementHandle` field. The successful `canceled` branch returns the handle. Repeated attempts use the same Snowflake request ID. [Runnable Flow](examples/io/superdurable/dexconnectors/snowflake/CancelStatementFlow.java)

```sh
./gradlew --include-build ../../../sdkjava snowflakeWorker
```

Build and test against the repository's Java SDK. Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex development service for the Worker test, which sends two HTTP requests to a local Snowflake stand-in and verifies the stable request ID after a 503. The unit suite replays the submission, result, and cancellation recordings and verifies the JWT signature, issuer fingerprint and expiration using an ephemeral RSA key.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/snowflake/CancelStatementFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/snowflake-java-cancel
```

The Java client buffers up to 256 MiB of response bytes before parsing a submission acknowledgment or result partition. It enforces the same limit on decompressed gzip data and retains only the configured rows while parsing a partition.

The current Java visualizer reports the SDK mutation Step as unresolved and its completion Step as unreachable. The Worker test exercises that transition.
