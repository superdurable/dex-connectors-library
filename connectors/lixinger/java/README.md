# Lixinger connector for Java

The [Java Worker](examples/io/superdurable/dexconnectors/lixinger/LixingerWorker.java) runs the [stock-company lookup Flow](examples/io/superdurable/dexconnectors/lixinger/ListStockCompaniesFlow.java) using the `lixinger` project connection. Supply one to one hundred distinct six-digit A-share codes. The Flow returns the matching companies in provider order. Each result includes the stock code, listing name, exchange, and listing status when supplied.

Configure the OpenAPI token under [Dex Web Connections](../README.md#connection). The client resolves the current token on every request and sends it in the JSON body to the official HTTPS endpoint. A reflected credential selects `defect` before the company data enters Dex. The manifest supplies a ten-second timeout and a 2 MiB response limit.

## Run and verify

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this module, replay the recorded Go provider scenarios and exercise a retry through a real Dex Worker with a local HTTP fixture.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the named project connection configured, start the Worker and generate its FDG 2.0 graph.

```sh
./gradlew --include-build ../../../sdkjava lixingerWorker
dexcli visualize examples/io/superdurable/dexconnectors/lixinger/ListStockCompaniesFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/lixinger-java
```
