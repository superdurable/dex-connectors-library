# STO Express Tracking

The Go `queryWaybillTrace` Query reads scan type, scan time, and scan branch name for a single authorized STO waybill. The [official API definition](https://open.sto.cn/#/apiDocument/STO_TRACE_QUERY_COMMON) defines `waybillNoList`, the per-waybill result map, and a maximum of 20 waybills per request. This connector sends one waybill per call and omits names, phone numbers, pickup codes, addresses, and detailed memos from its result.

## Connection

At [STO Open Platform](https://open.sto.cn), complete onboarding, then use **控制台 → 应用管理** to create an application. Subscribe to `STO_TRACE_QUERY_COMMON`, submit it for review, and activate it for production. In the application's details, copy App Key, secret App Secret, and the application resource code to Dex Web Connections. The [onboarding guide](https://open.sto.cn/#/help/mp2qqe) and [gateway guide](https://open.sto.cn/#/help/tz5gl0) describe the setup.

The gateway accepts HTTPS POST form data at `https://cloudinter-linkgateway.sto.cn/gateway/link.do`. The connector sets the fixed `api_name`, `to_appkey`, and `to_code`; it signs the exact JSON `content` as `base64(md5(content + appSecret))` per the [official signature guide](https://open.sto.cn/#/help/gtknvy). App Secret remains local. HTTP 429, HTTP 5xx, provider retry hints, gateway timeout/availability codes, and transport failures retry. Definite provider errors select optional `providerRejected`; malformed or oversized responses select optional `invalidResponse`. The example leaves optional branches unwired, so those outcomes fail the Flow. The public API detail does not publish a fixed quota or price; check the subscribed application's terms before live use.

## Runnable Flow

The [waybill-trace example](go/examples/waybill-trace/README.md) starts `STOWaybillTrace` with `{"waybillNo":"884000400421364"}`. Its static ConnectionName is `sto`, and it stores only minimized tracking data in a Dex Attribute. See the example README for the Worker command, strict FDG generation, and real Dex mock test.

## Python

The [`python/`](python/) package implements the `queryWaybillTrace` Query. Its checked-in example runs a Worker and a real Dex retry test; provider authorization remains unverified.

## TypeScript

The TypeScript package under [`typescript/`](typescript/) implements `queryWaybillTrace` and includes a runnable Dex Flow, Go-recorded conformance replay, and a real Dex integration test.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/sto/WaybillWorker.java) and
[Rust Worker](rust/examples/query_waybill_trace.rs) serve the
`queryWaybillTrace` Flow on connection `sto`. Start either Flow with
`{"waybillNo":"884000400421364"}`. The `found` branch returns the waybill
and its tracking events. Each attempt resolves the account credentials and signs a new request.

Java consumers use `io.superdurable:dex-connector-sto:0.1.0` and
`WaybillSteps.newQueryWaybillTraceStep`. Bind a loaded project with
`STOClient.fromProject(project, "sto")`. To run the example, supply
`STO_APP_KEY`, `STO_APP_SECRET`, `STO_FROM_CODE` in the Worker environment, set
`DEX_FLOW_SERVICE_ADDRESS`, and run `./gradlew waybillWorker` from `java/`.

Rust consumers use `dex-connector-sto` version `0.1.0` and
`new_query_waybill_trace_step`. Configure the named connection in Dex Web,
then run `cargo run --example query_waybill_trace` from `rust/` with that
project's settings and `DEX_FLOW_SERVICE_ADDRESS`.

With a local `dexcli dev -open=false` running, run `./gradlew test dexDevTest`
from `java/` and `cargo test --all-targets --locked` from `rust/`. Tests
replay signed Go requests and check the completed Flow output after a simulated
provider outage. Generate the Flow Definition Graphs from this connector's directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/sto/QueryWaybillTraceFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/sto-java
dexcli visualize rust/examples/query_waybill_trace.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/sto-rust
```

The visualizer marks the SDK Query Step as external and reports its completion
Step as unreachable. The Worker tests exercise that branch and verify its output.
