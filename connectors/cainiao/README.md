# Cainiao electronic-waybill connector

The Go `queryWaybillTrace` Query reads logistics events for a Cainiao electronic waybill through the [official TOP API](https://developer.alibaba.com/docs/api.htm?apiId=27230). It requires the carrier `cp_code` and electronic waybill number. Ordinary carrier tracking numbers may have no data. The API is labeled free but requires application permission and merchant authorization; check current quotas in the TOP console.

## Connect

At the [Alibaba developer console](https://developer.alibaba.com), open **控制台 → 开发 → 我的应用 → 应用管理** and select an application with permission for `cainiao.waybill.logisticstrace.get`. Copy its AppKey and secret AppSecret into Dex Web Connections. Have the merchant authorize the application, then obtain its SessionKey (access token) using the console authorization tool for development or your existing TOP authorization flow for production. Store SessionKey as a secret Dex credential and renew it before expiry. The [authorization guide](https://developer.alibaba.com/docs/doc.htm?articleId=102635&docType=1) explains token lifetime. Leave transport settings blank for their displayed defaults.

TOP's [signature rules](https://developer.alibaba.com/docs/doc.htm?articleId=101617&docType=1) require HMAC-MD5 over sorted request fields. The connector signs each request, sends the token only over HTTPS, and never includes the AppSecret in the request. HTTP 429, HTTP 5xx, and transport failures retry; definite provider errors select optional `providerRejected`, and malformed or oversized responses select optional `invalidResponse`. The example leaves optional branches unwired, so those outcomes fail the Flow.

The runnable Flow is in [`go/examples/waybill-trace`](go/examples/waybill-trace). Provider tests cover signing and response classifications. Live merchant authorization, application permission, and production trace data remain unverified without user-controlled credentials and a qualifying waybill.

The [Python package](python/) includes a runnable waybill-trace Flow and Go-recorded conformance replay.

The [TypeScript package](typescript/README.md) includes a [runnable Flow](typescript/examples/waybill-trace/README.md) and Go-recorded conformance replay.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/cainiao/WaybillWorker.java) and
[Rust Worker](rust/examples/query_waybill_trace.rs) serve the
`queryWaybillTrace` Flow on connection `cainiao`. Start either Flow with
`{"carrierCode":"YTO","waybillCode":"12345"}`. The `found` branch returns the waybill
and its tracking events. Each attempt resolves the account credentials and signs a new request.

Java consumers use `io.superdurable:dex-connector-cainiao:0.1.0` and
`WaybillSteps.newQueryWaybillTraceStep`. Bind a loaded project with
`CainiaoClient.fromProject(project, "cainiao")`. To run the example, supply
`CAINIAO_APP_KEY`, `CAINIAO_APP_SECRET`, `CAINIAO_SESSION_KEY` in the Worker environment, set
`DEX_FLOW_SERVICE_ADDRESS`, and run `./gradlew waybillWorker` from `java/`.

Rust consumers use `dex-connector-cainiao` version `0.1.0` and
`new_query_waybill_trace_step`. Configure the named connection in Dex Web,
then run `cargo run --example query_waybill_trace` from `rust/` with that
project's settings and `DEX_FLOW_SERVICE_ADDRESS`.

With a local `dexcli dev -open=false` running, run `./gradlew test dexDevTest`
from `java/` and `cargo test --all-targets --locked` from `rust/`. Tests
replay signed Go requests and check the completed Flow output after a simulated
provider outage. Generate the Flow Definition Graphs from this connector's directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/cainiao/QueryWaybillTraceFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cainiao-java
dexcli visualize rust/examples/query_waybill_trace.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cainiao-rust
```

The visualizer marks the SDK Query Step as external and reports its completion
Step as unreachable. The Worker tests exercise that branch and verify its output.
