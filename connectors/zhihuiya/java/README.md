# Zhihuiya connector for Java

The Worker accepts a patent publication number such as `JP6012277B2`. The `found` branch returns the patent ID, USD valuation, and legal, market, economy, strategic and technology scores. An empty result or HTTP 404 selects `noData`. Temporary outages and rate limits retry under the Step policy.

Configure the `zhihuiya` connection with a patent valuation API key using the [connector guide](../README.md). The Worker resolves credentials on each attempt.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the project connection configured, run `./gradlew --include-build ../../../sdkjava zhihuiyaWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/zhihuiya/GetPatentValuationFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/zhihuiya-java
```
