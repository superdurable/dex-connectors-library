# Jushuitan Java connector

The [shop listing Flow](examples/io/superdurable/dexconnectors/jushuitan/ListShopsFlow.java) calls `listShops` on the `jushuitan` connection. Supply a one-based `pageIndex` and a `pageSize` between 1 and 100. The result preserves provider order and includes the returned page size and `hasNext`.

Follow the [provider connection guide](../README.md) to obtain credentials. The connector signs form requests to `https://openapi.jushuitan.com/open/shops/query`. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The example Worker reads `JUSHUITAN_APP_KEY`, `JUSHUITAN_APP_SECRET`, `JUSHUITAN_ACCESS_TOKEN`. Applications with a loaded project can use `JushuitanClient.fromProject(project, "jushuitan")` to resolve credentials at call time.

```sh
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" jushuitanWorker
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
```

Start `JavaJushuitanListShops` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned shop page. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/jushuitan/ListShopsFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/jushuitan-java --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
