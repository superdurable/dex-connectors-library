# Lingxing ERP for Dex Java

The [store listing Worker](examples/io/superdurable/dexconnectors/lingxing/LingxingWorker.java) registers `JavaLingxingListStores` on the static `lingxing` connection. Configure the AppID, AppSecret and outbound IP allowlist with the [connector guide](../README.md).

Start the Flow with an empty JSON object. It returns up to 200 authorized stores in provider order, with the store ID, name, region, country and synchronization status. When the provider returns more, `truncated` is true. Lingxing supplies this list in one request. The client resolves project credentials per attempt and shares an in-memory token until 30 seconds before expiry or a credential change.

With the project connection configured and Dex running, start the Worker from this directory.

```sh
./gradlew lingxingWorker
```

Set `DEX_FLOW_SERVICE_ADDRESS` to the local Dex server to run the Worker retry test.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/lingxing/ListStoresFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/lingxing-java-flow
```
