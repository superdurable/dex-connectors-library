# 17TRACK connector for Java

The [JavaSeventeenTrackShipmentList Worker](examples/io/superdurable/dexconnectors/seventeentrack/ShipmentListWorker.java) lists a page of up to 40 registered shipments. Configure a hosted project connection named `seventeentrack` in Dex Web using the [17TRACK authorization guide](../connector.yaml). The Worker loads the hosted project snapshot using its `DEX_PROJECT_*` settings and resolves the API key for each Query attempt. Supply `pageNumber` from 1 through 100000. Zero selects the first page.

A successful result carries the provider page number, total count, and shipment records. Each record contains its tracking number, carrier code, package status, and tracking status. A 429, 408, or server error retries the Query. A malformed provider response takes the optional `invalidResponse` branch.

From this package directory, use a running `dexcli dev -open=false` instance for the Worker integration test. Set `DEX_FLOW_SERVICE_ADDRESS` when using a custom address. The final command starts the Worker with the project connection configuration.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/seventeentrack/ShipmentListWorker.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/seventeentrack-java-fdg
./gradlew test dexDevTest
./gradlew shipmentListWorker
```
