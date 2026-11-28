# Wangdian Java connector

The [shop listing Flow](examples/io/superdurable/dexconnectors/wangdian/ListShopsFlow.java) calls `listShops` on the `wangdian` connection. Supply a zero-based `page` and a `pageSize` between 1 and 100, or zero to request 30. The result includes the total shop count and next page. Shop IDs are decimal strings and retain leading zeros.

Follow the [provider connection guide](../README.md) to obtain credentials. The connector signs form requests to `https://openapi.huice.com/openapi/shop.php`. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The example Worker reads `WANGDIAN_SID`, `WANGDIAN_APP_KEY`, `WANGDIAN_APP_SECRET`. Applications with a loaded project can use `WangdianClient.fromProject(project, "wangdian")` to resolve credentials at call time.

```sh
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" wangdianWorker
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
```

Start `JavaWangdianListShops` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned shop page. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/wangdian/ListShopsFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/wangdian-java --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
