# 51Tracking parcel status counts

This Go connector reads aggregate counts of registered parcels by delivery status through the [51Tracking V3 API](https://www.51tracking.com/api-index-cn.html). It never returns tracking numbers, names, contacts, addresses, or raw tracking events. 51Tracking is operated by 深圳市执尚方舟网络科技有限公司, identified in a [Beijing Stock Exchange filing](https://www.bse.cn/disclosure/2026/2026-05-20/1779270493_288642.pdf) as an established logistics API provider.

`GetShipmentStatusCounts` calls `GET https://api.51tracking.com/v3/trackings/status` with a protected `Tracking-Api-Key` header. The [official contract](https://www.51tracking.com/api-index-cn.html) defines the HTTPS endpoint and status-count response; it excludes accounts with over two million shipment numbers. The [help center](https://www.51tracking.com/help_article-75-141-cn.html) says API access is a paid feature after a trial, recommends V4, and says V2/V3 will eventually be retired. This V3 connector will require migration when 51Tracking publishes a complete V4 contract. HTTP 429, 5xx, and transport failures retry; definite authorization errors fail the Flow.

The [runnable Dex Flow](go/examples/shipment-status-counts/README.md) shows setup and typed output. The logo uses the [official 51Tracking site SVG](https://s.51tracking.com/B-revised/comm/img/logoto.svg). Live authorization and production status counts remain unverified.

The [Python package](python/README.md) includes a [runnable Dex Flow](python/examples/status_counts/README.md) and replays the Go-recorded provider scenarios. Live provider authorization remains unverified without user-controlled credentials.

The [TypeScript package](typescript/README.md) includes a [runnable Dex Flow](typescript/examples/basic/README.md) and replays the Go-recorded provider scenarios. Live provider authorization remains unverified without user-controlled credentials.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/fiftyonetracking/ShipmentOverviewWorker.java) and [Rust Worker](rust/examples/get_shipment_status_counts.rs) run `getShipmentStatusCounts` on the static `fiftyonetracking` connection. The query returns all eight parcel-status counts. Individual shipment records never enter the Flow. Java and Rust preserve nonnegative signed 64-bit counters. TypeScript supports counts up to `Number.MAX_SAFE_INTEGER`.

From `java/`, set `FIFTYONETRACKING_API_KEY` through the Worker environment and run `./gradlew shipmentOverviewWorker`. Applications with a loaded Dex project can use `ShipmentOverview.fromProject(project, "fiftyonetracking")`. From `rust/`, run `cargo run --example get_shipment_status_counts` with the named Dex Web connection configured.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service. From the respective package directories, `./gradlew test dexDevTest` and `cargo test --all-targets --locked` replay the Go recordings and exercise provider retries with a real Worker. From the connector directory, generate the FDG 2.0 graphs with these commands.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/fiftyonetracking/ShipmentOverviewWorker.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/fiftyonetracking-java
dexcli visualize rust/examples/get_shipment_status_counts.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/fiftyonetracking-rust
```
