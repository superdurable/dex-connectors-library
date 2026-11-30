# VariFlight for Java

`VariFlightClient.fromProject` binds the static `variflight` connection to the flight status Step. Each attempt resolves the partner credentials and signs its own request. The `found` branch returns the total record count and up to twenty projected flight statuses. Provider error code 10 selects the optional `noData` branch. Configure partner credentials and IP allowlisting with the [connector guide](../README.md).

Run the [flight status Flow](examples/io/superdurable/dexconnectors/variflight/GetFlightStatusFlow.java) from this directory with Dex running and `DEX_FLOW_SERVICE_ADDRESS` set. Its start input accepts `flightNumber` and `departureDate` in YYYY-MM-DD format.

```sh
./gradlew --include-build ../../../sdkjava variFlightWorker
./gradlew --include-build ../../../sdkjava check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/variflight/GetFlightStatusFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/variflight-java-fdg
```

The FDG analyzer reports an unresolved SDK Step type and an unreachable completion Step. The Worker integration test runs both Steps and verifies the returned flight statuses.
