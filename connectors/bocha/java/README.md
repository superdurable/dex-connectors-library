# Bocha connector for Java

The Query sends a public web search and returns the first five titles, HTTPS URLs and snippets in provider order. A request defaults to a 15-second timeout and a 1 MiB response limit. A search result containing the connection's API key selects the terminal `defect` branch.

The [runnable Flow](examples/io/superdurable/dexconnectors/bocha/SearchWebFlow.java) binds `searchWeb` to the static `bocha` connection. Follow the [provider setup instructions](../README.md) to supply credentials through Dex Web Connections. The Worker reads the project's connection configuration.

## Run locally

Start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to its Flow service address, and run these commands from this package directory. The tests replay Go-recorded provider responses and exercise retry and persistence through a Dex Worker using a local HTTP fixture.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/bocha/SearchWebFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/bocha-java
```

The static graph shows the SDK Query as an external Step. The Worker integration test exercises its transition to the result Step.

With the project connection configured, start the Worker from the same directory.

```sh
./gradlew --include-build ../../../sdkjava bochaWorker
```
