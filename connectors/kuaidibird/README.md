# KuaidiBird connector

`QueryTracking` reads one carrier waybill's status and tracking events through KuaidiBird's [Instant Query API](https://www.kdniao.com/api-track), request type `1002`. The provider documents a limit of 500 requests per day. Its response is a current snapshot: the connector preserves event order exactly as returned. Some carriers can include contact details inside event descriptions, so applications should control access to the Flow result and Attribute.

In Dex Web **Connections**, create a `kuaidibird` connection and enter the decimal `business_id` (EBusinessID) and paired secret `api_key` (AppKey) from the [user management console](https://www.kdniao.com). The connection guide describes registration, verification, product enablement, and rotation. The input fields are `carrierCode` (uppercase code from the provider's carrier table) and `trackingNumber` (6–30 characters). Both are required. The connector does not place the API key or merchant ID in the Flow result, receipt, or logs.

A failed query returns the optional `providerRejected` branch; HTTP rate limits and server failures retry at most twice under the quota-aware policy. The runnable [parcel tracking Flow](go/examples/parcel-tracking/README.md) uses a static `kuaidibird` connection and synthetic mock data for real Dex integration testing. A live customer account is required to verify provider authorization and carrier responses.

For a complete Go application example, see the runnable Flow's `NewProjectConnection` wiring and `NewQueryTrackingStep` usage.

The [Python package](python/) implements the same `QueryTracking` Query with Go-recorded replay and a real Dex Worker/Client mock example. Live provider authorization remains unverified.

The [TypeScript package](typescript/README.md) implements the same `queryTracking` Query, including Go-recorded conformance replay and a real Dex Worker and Client integration test.

## Java and Rust

The [Java Flow](java/examples/io/superdurable/dexconnectors/kuaidibird/QueryTrackingFlow.java) and
[Rust Flow](rust/examples/query_tracking.rs) query one parcel using connection
`kuaidibird`. Start either with `{"carrierCode":"YTO","trackingNumber":"YT1234567890123"}`.
The `retrieved` branch returns the carrier, waybill number, state code, and
events in the provider's order.
KuaidiBird preserves the wire spelling of numeric state codes and respects the provider's `Retry-After` delay for temporary HTTP failures.

Java consumers use `io.superdurable:dex-connector-kuaidibird:0.1.0`,
`KuaidiBirdClient.fromProject(project, "kuaidibird")`, and `TrackingSteps.newQueryTrackingStep`.
The [example Worker](java/examples/io/superdurable/dexconnectors/kuaidibird/WaybillWorker.java)
reads `KUAIDIBIRD_BUSINESS_ID` and `KUAIDIBIRD_API_KEY`
from its environment. Set `DEX_FLOW_SERVICE_ADDRESS` and run
`./gradlew waybillWorker` from `java/`.

Rust consumers use `dex-connector-kuaidibird` version `0.1.0` and
`new_query_tracking_step`. Configure the named connection in Dex Web and run
`cargo run --example query_tracking` from `rust/` with the project's settings
and `DEX_FLOW_SERVICE_ADDRESS`.

With `dexcli dev -open=false` running, use `./gradlew test dexDevTest` in
`java/` and `cargo test --all-targets --locked` in `rust/`. Both suites
replay the Go provider recordings and run the example through Dex. Generate the
Flow Definition Graphs from this connector's directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/kuaidibird/QueryTrackingFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/kuaidibird-java
dexcli visualize rust/examples/query_tracking.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/kuaidibird-rust
```

The visualizer marks the SDK Query Step as external and reports its completion
Step as unreachable. The Worker tests exercise that branch and verify its output.
