# Kuaidi100 connector

`QueryTracking` reads the current status and latest-first tracking events for one carrier code and waybill number through Kuaidi100's [real-time query API](https://api.kuaidi100.com/document/5f0ffb5ebc8da837cbd8aefc.html). It is a billed Query. The provider [requires at least 30 minutes between queries for one parcel](https://api.kuaidi100.com/document/shishichaxunchanpinjieshao); automatic retries wait 30 minutes and stop after one retry. A 24-hour frequency lock is a definite rejection that applications can handle on the optional branch.

In Dex Web **Connections**, create a `kuaidi100` connection and enter the enterprise account's `customer` and `key` as secrets. The connection guide points to the provider console and its My Information > Enterprise Information page. The input fields are `carrierCode` (lowercase code from the [carrier table](https://api.kuaidi100.com/document/5f0ffb5ebc8da837cbd8aefc.html), nonsecret), `trackingNumber` (6–32 characters, potentially sensitive), and optional `phone` (sender or recipient phone; required by SF Express and ZTO). The phone and credential values are never returned, stored as a Flow result, or logged by this connector. Use the provider's current carrier table; some carriers require a phone even though the generic input is optional.

The runnable [parcel tracking Flow](go/examples/parcel-tracking/README.md) uses the static `kuaidi100` connection. It stores only the provider's tracking result in a Dex Attribute, and the generated mock uses synthetic parcel events. Live provider authorization and real carrier queries require a customer-controlled enterprise account.

```go
client, err := kuaidi100.New(
    kuaidi100.Config{},
    sdkgo.StaticCredentialProvider[kuaidi100.Credentials]{
        {Provider: "kuaidi100", Name: "kuaidi100"}: {
            Customer: sdkgo.NewSecretString(customer),
            Key: sdkgo.NewSecretString(key),
        },
    },
)
if err != nil { return err }
connection, err := kuaidi100.NewConnection(client, sdkgo.ConnectionRef{Provider: "kuaidi100", Name: "kuaidi100"})
if err != nil { return err }
_ = connection
```

For application code, use `NewProjectConnection` and the operation-specific `NewQueryTrackingStep` shown in the runnable Flow.

The [Python package](python/) implements the same `QueryTracking` Query with Go-recorded replay and a real Dex Worker/Client mock example. Live provider authorization remains unverified.

The [TypeScript package](typescript/README.md) implements the same `queryTracking` Query, including Go-recorded conformance replay and a real Dex Worker and Client integration test.

## Java and Rust

The [Java Flow](java/examples/io/superdurable/dexconnectors/kuaidi100/QueryTrackingFlow.java) and
[Rust Flow](rust/examples/query_tracking.rs) query one parcel using connection
`kuaidi100`. Start either with `{"carrierCode":"yuantong","trackingNumber":"YT1234567890123"}`.
Add the optional `phone` only for a carrier that requires recipient verification.
The `retrieved` branch returns the carrier, waybill number, state code, and
events in the provider's order.
Kuaidi100 delays retries for 30 minutes to respect its per-parcel query limit.

Java consumers use `io.superdurable:dex-connector-kuaidi100:0.1.0`,
`Kuaidi100Client.fromProject(project, "kuaidi100")`, and `TrackingSteps.newQueryTrackingStep`.
The [example Worker](java/examples/io/superdurable/dexconnectors/kuaidi100/WaybillWorker.java)
reads `KUAIDI100_CUSTOMER` and `KUAIDI100_KEY`
from its environment. Set `DEX_FLOW_SERVICE_ADDRESS` and run
`./gradlew waybillWorker` from `java/`.

Rust consumers use `dex-connector-kuaidi100` version `0.1.0` and
`new_query_tracking_step`. Configure the named connection in Dex Web and run
`cargo run --example query_tracking` from `rust/` with the project's settings
and `DEX_FLOW_SERVICE_ADDRESS`.

With `dexcli dev -open=false` running, use `./gradlew test dexDevTest` in
`java/` and `cargo test --all-targets --locked` in `rust/`. Both suites
replay the Go provider recordings and run the example through Dex. Generate the
Flow Definition Graphs from this connector's directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/kuaidi100/QueryTrackingFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/kuaidi100-java
dexcli visualize rust/examples/query_tracking.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/kuaidi100-rust
```

The visualizer marks the SDK Query Step as external and reports its completion
Step as unreachable. The Worker tests exercise that branch and verify its output.
