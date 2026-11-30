# Customer.io connector for Java

The four runnable Flows use the [Customer.io App API connection](../README.md). Start the customer lookup with an email, the campaign list with an empty object, or the detail lookup with a positive campaign ID. The metrics lookup also takes the start and end in UTC Unix seconds and a resolution of hours, days, weeks or months.

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to the service address. Run the Go-recorded provider scenarios and the Worker integration tests from this directory.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

Configure the [hosted project environment](../../../sdkjava/README.md) and run `./gradlew --include-build ../../../sdkjava customerioWorker` to register all four Flows. To generate the FDG 2.0 for the campaign list, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/customerio/ListCampaignsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/customerio-java
```

Dex CLI validates all four example graphs. It reports the SDK QueryStep as unresolved and its completion Step as unreachable in the static graph. The Worker integration tests execute each transition.
