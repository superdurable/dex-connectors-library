# Polyv connector for Java

The read-only Query signs each channel-list request with the account’s AppId, AppSecret and the current Unix time in milliseconds. Channel IDs remain decimal strings in provider order, even when Polyv sends a JSON integer. The request timeout defaults to 10 seconds and the response limit to 2 MiB.

The [runnable Flow](examples/io/superdurable/dexconnectors/polyv/ListChannelsFlow.java) binds `listChannels` to the static `polyv` connection. Follow the [provider setup instructions](../README.md) to supply credentials through Dex Web Connections. The Worker reads the project's connection configuration.

## Run locally

Start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to its Flow service address, and run these commands from this package directory. The tests replay Go-recorded provider responses and exercise retry and persistence through a Dex Worker using a local HTTP fixture.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/polyv/ListChannelsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/polyv-java
```

The static graph shows the SDK Query as an external Step. The Worker integration test exercises its transition to the result Step.

With the project connection configured, start the Worker from the same directory.

```sh
./gradlew --include-build ../../../sdkjava polyvWorker
```
