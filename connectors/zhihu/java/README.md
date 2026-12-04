# Zhihu daily API quotas for Java

The [Worker](examples/io/superdurable/dexconnectors/zhihu/QuotaListWorker.java) registers `JavaZhihuQuotaList`. Start its Flow with `{}`. The `listed` branch returns the enabled APIs in provider order. Each entry contains `apiId`, `apiName`, `totalQuota`, `totalUsed`, and `remainingQuota`. An empty list is a successful result.

For the standalone example, supply the Access Secret through the Worker environment variable `ZHIHU_ACCESS_SECRET`. An application with a loaded Dex project can use `QuotaList.fromProject(project, "zhihu")` to read connection settings and resolve its credential per request. The [connection guide](../README.md) identifies where to obtain the secret. The connector supplies the bearer prefix and Unix timestamp.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run these commands from this package directory. The test replays Go provider scenarios and runs a Worker against a local HTTP server that returns 503 before success.

```sh
./gradlew --include-build ../../../sdkjava test dexDevTest
./gradlew --include-build ../../../sdkjava quotaListWorker
```

Generate the example's FDG 2.0 with the following command.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/zhihu/QuotaListWorker.java --language java --schema-version 2.0 --lint app --json --out /tmp/zhihu-java-quota-list --open=false
```

The source visualizer reports the SDK Query Step as unresolved and its completion Step as unreachable. The Worker test exercises that transition.
