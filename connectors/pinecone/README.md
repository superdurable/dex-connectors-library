# Pinecone connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/pinecone/go@v0.3.0`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/pinecone`.

Go, Python, and TypeScript expose `upsertVectors`, `queryVectors`, `fetchVectors`, `listVectorIDs`, `describeIndexStats`, `updateVector`, `deleteVectors`, and `clearNamespace`. The runnable [sample Flows](go/examples/sample-pinecone/README.md) use `upsertVectors` and `fetchVectors` with the static `pinecone` connection. Each operation uses a generated typed Step factory.

## Provider contract

`upsertVectors` replaces vectors by stable ID. `updateVector` replaces dense values and adds or replaces named metadata fields. `deleteVectors` removes selected IDs; `clearNamespace` deletes all vectors in an explicitly named namespace. These writes are safe to repeat with the same input. `fetchVectors` returns dense values without stored metadata. `listVectorIDs` works only for serverless indexes. Supply the unique index host as `baseUrl`; there is no safe universal default. The connector pins Pinecone API version `2025-04`. Query supports dense vectors only. The upsert and update inputs accept string-valued metadata so Dex Web can render a strict start form.

Official documentation used for the endpoint, authentication, and response contract:

- [https://docs.pinecone.io/reference/api/2025-04/data-plane/upsert](https://docs.pinecone.io/reference/api/2025-04/data-plane/upsert)
- [https://docs.pinecone.io/reference/api/2025-04/data-plane/query](https://docs.pinecone.io/reference/api/2025-04/data-plane/query)
- [Fetch vectors](https://docs.pinecone.io/reference/api/2025-04/data-plane/fetch)
- [List vector IDs](https://docs.pinecone.io/reference/api/2025-04/data-plane/list)
- [Update a vector](https://docs.pinecone.io/reference/api/2025-04/data-plane/update)
- [Delete vectors](https://docs.pinecone.io/reference/api/2025-04/data-plane/delete)
- [Index statistics](https://docs.pinecone.io/reference/api/2025-04/data-plane/describeindexstats)
- [https://docs.pinecone.io/guides/manage-data/target-an-index](https://docs.pinecone.io/guides/manage-data/target-an-index)

The Python package is [`dex-connector-pinecone`](python/README.md), imported as
`dex_connectors.pinecone`.

The TypeScript package is [`@superdurable/connector-pinecone`](typescript/README.md).
The [Python](python/examples/sample_pinecone/flow.py) and [TypeScript](typescript/examples/sample-pinecone/) Workers register the upsert Flow and example Flows for fetch, listing, stats, update, deletion, and namespace clearing. They use the same static `pinecone` connection.

## Authorization and configuration

Start at [https://app.pinecone.io](https://app.pinecone.io) and follow the authorization guide shown in Dex Web Connections. The `api_key` field is secret. It is resolved for each call and sent only in the `Api-Key` header. The connector never places it in a URL, Result, receipt, Failure, or log. Leave `timeout` blank for 15 seconds and `maxResponseBytes` blank for 2,097,152 bytes. A larger bounded value can be entered if a real response page exceeds that limit.

## Failure handling

| Provider outcome | Dex outcome |
| --- | --- |
| Documented success response with valid JSON shape | Happy-path branch |
| Query rejection, or a write response with status 400, 401, 403, 404, 411, 413, 414, 415, or 422 and an error message without conflicting success fields | Optional `providerRejected` branch |
| 408, 409, 429, 5xx, transport interruption, an unconfirmed write, or a transient credential failure such as an unavailable credential broker | Retry until the Step budget expires |
| Malformed, incomplete, or oversized response | Queries select `invalidResponse`. Writes retry. |
| Invalid input, an invalid credential, a required reauthorization, a missing or unselected connection, a credential broker refusal, or malformed stored credentials | Optional `defect` branch |

Provider error bodies are never copied into Failures. A Flow fails when an optional branch is selected without wiring. The default retry policy is exponential from one second to five minutes, with unlimited attempts within one hour.

## Mocks

The generated `pineconemock` package provides a default response for each operation. The [real-Dex mock test](go/examples/sample-pinecone/flow/workflow_mock_integration_test.go) constructs and runs the first operation this way:

```go
mock := pineconemock.New(t, ConnectionName)
flow := NewFlow(mock.Connection())
```

The mock defaults represent the same Meridian example resource across the sample operations.

## Verification limits

The provider HTTP behavior is tested with recorded local scenarios, and the sample's mapping has a deterministic unit test. A mock-backed Flow runs against real local Dex during verification. No live provider account was available; live authorization, permissions, and response variants remain unverified.
