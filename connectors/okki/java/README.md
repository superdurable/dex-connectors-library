# OKKI connector for Java

The [customer field Flow](examples/io/superdurable/dexconnectors/okki/ListCustomerFieldsFlow.java) registers the `listCustomerFields` Query on the project's `okki` connection. Start `JavaOkkiListCustomerFields` with `{}`. The `listed` branch returns at most 500 field definitions in provider order. Each definition contains the ID as text, the label, and the numeric type code.

Follow the [connection guide](../README.md#connection) to register the company client ID and secret in Dex Web. The project provider exchanges them for a company-scoped token and persists its expiry. An expired token can be renewed after HTTP 401. The Query repeats the read at most once per attempt with the replacement. HTTP 429, 408, server errors, and provider codes of 500 or higher use the Step retry policy.

From this directory, start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to the service address and run the build and integration test. To start the Java Worker, configure its [hosted project storage environment](../../../sdkjava/README.md). The Worker loads the named connection from that project.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
./gradlew --include-build ../../../sdkjava okkiWorker
```

Generate the FDG 2.0 graph with

```sh
dexcli visualize examples/io/superdurable/dexconnectors/okki/ListCustomerFieldsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/okki-java-fields
```

The static graph analyzer reports an unresolved connector Step and can mark the completion Step unreachable. In Dex Web, use the JSON input editor with `{}` if the imported empty input schema is unresolved. The real-Dex test exercises the company token grant, expiry, 401 renewal and a 503 retry using a local provider fixture. Live OKKI authorization and tenant metadata remain unverified.
