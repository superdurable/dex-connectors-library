# Coda connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/coda/go@v0.3.1`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/coda`.

This Dex connector exposes `listDocs`, `getDoc`, `listTables`, `getTable`, `listColumns`, `listRows`, and `getRow` in Go, Python, TypeScript, Java, and Rust. The runnable [sample Flow](go/examples/sample-coda/flow/workflow.go) reads table metadata and rows with the static `coda` connection. Each operation uses the generated typed Step factory.

The [Python](python/examples/sample_coda/table_schema.py) and [TypeScript](typescript/examples/schema-discovery/flow.ts) schema discovery Flows use all five metadata queries. They select the first accessible document and table on the requested page, then return a page of columns. An empty document or table page completes with an empty column page.

The [Java Worker](java/README.md) registers seven operation-specific Flows. The [Rust examples](rust/README.md) each run one of the seven Flows. Both clients resolve the API token on every provider attempt and preserve row cell values through Dex persistence.

The Python package is [`dex-connector-coda`](python/README.md), imported as
`dex_connectors.coda`.

The TypeScript package is
[`@superdurable/connector-coda`](typescript/README.md). Its
[runnable Flow](typescript/examples/list-rows/flow/workflow.ts) uses the static
`coda` connection and calls `listRows` through the generated Step factory.
Its Go-recorded [conformance scenarios](../../conformance/connectors/coda/scenarios.json)
cover the operations those packages implement. Live Coda authorization and permissions remain
unverified for this package.

## Provider contract

This connector is read-only. Coda accepts upserts asynchronously with HTTP 202, and the public contract does not establish safe deduplication of overlapping queued requests, so `upsertRows` is intentionally absent. The documented authorization guide requests a read-only token. The new metadata operations follow the provider's opaque `nextPageToken`, with a maximum requested page size of 500.

Official documentation used for the endpoint, authentication, and response contract:

- [https://coda.io/developers/apis/v1](https://coda.io/developers/apis/v1)
- [https://help.coda.io/hc/en-us/articles/39763414725389-Manage-your-Coda-account-settings](https://help.coda.io/hc/en-us/articles/39763414725389-Manage-your-Coda-account-settings)

## Authorization and configuration

Start at [https://docs.superhuman.com/account](https://docs.superhuman.com/account) and follow the authorization guide shown in Dex Web Connections. The `api_token` field is secret. It is resolved for each call and sent only in the `Authorization` header. The connector never places it in a URL, Result, receipt, Failure, or log. Leave `timeout` blank for 15 seconds and `maxResponseBytes` blank for 2,097,152 bytes. A larger bounded value can be entered if a real response page exceeds that limit.

## Failure handling

| Provider outcome | Dex outcome |
| --- | --- |
| Documented success response with valid JSON shape | Happy-path branch |
| 404 for a single-resource read | Optional `notFound` branch |
| 400, 401, 403, or another definite 4xx | Optional `providerRejected` branch |
| 408, 409, 429, 5xx, or transport interruption | Retry until the Step budget expires |
| Malformed, incomplete, or oversized success response | Optional `invalidResponse` branch |
| Invalid input or credential | Optional `defect` branch |

Provider error bodies are never copied into Failures. A Flow fails when an optional branch is selected without wiring. The default retry policy is exponential from one second to five minutes, with unlimited attempts within one hour.

## Mocks

The generated `codamock` package provides a default response for each operation. The [real-Dex mock test](go/examples/sample-coda/flow/workflow_mock_integration_test.go) constructs and runs the first operation this way:

```go
mock := codamock.New(t, ConnectionName)
flow := NewFlow(mock.Connection())
```

The mock defaults represent the same Meridian example resource across the metadata and row operations.

## Verification limits

The provider HTTP behavior is tested with local `httptest` servers, and the sample's mapping has a deterministic unit test. The TypeScript package also passes Go-recorded provider conformance and a real Dex integration test against a local HTTP fixture. Real Coda authorization, permissions, and response variants remain unverified. The Go mock-backed Flow and the Python and TypeScript schema discovery Flows also run against a local Dex service.
