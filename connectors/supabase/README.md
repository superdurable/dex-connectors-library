# Supabase connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/supabase/go@v0.3.1`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/supabase`.

This Dex connector exposes `selectRows`, `getRow`, `createRow`, `upsertRows`, `updateRow`, and `deleteRow`. The runnable [sample Flow](go/examples/sample-supabase/flow/workflow.go) uses `getRow` with the static `supabase` connection. Each operation uses the generated typed Step factory.

## Provider contract

`upsertRows` uses `POST`, `Prefer: resolution=merge-duplicates,return=representation`, and `on_conflict`. The selected conflict columns must have a database-enforced primary key or unique constraint. Repeating the same rows merges the same values. Use a server-side secret API key in `apikey`; publishable keys remain subject to row-level security. Supply the project REST URL ending in `/rest/v1` as `baseUrl`; there is no shared project default.

`getRow` reads one row by a required equality filter. `updateRow` sets literal replacement values with `PATCH`; `deleteRow` uses `DELETE`. Both write operations require a filter to prevent table-wide changes and return the affected rows. `createRow` inserts one row and requires a unique string marker already present in the row, backed by a database unique constraint. On an unknown insert outcome it reads that marker back and compares every supplied column before any bounded resend. The application must supply a marker unique to this request, not a reused display name.

Official documentation used for the endpoint, authentication, and response contract:

- [https://supabase.com/docs/guides/api/creating-routes](https://supabase.com/docs/guides/api/creating-routes)
- [https://supabase.com/docs/guides/getting-started/api-keys](https://supabase.com/docs/guides/getting-started/api-keys)
- [https://docs.postgrest.org/en/v14/references/api/tables_views.html](https://docs.postgrest.org/en/v14/references/api/tables_views.html)

The [Python package](python/README.md) and [TypeScript package](typescript/README.md) support all six operations from v0.2.0. The [Python examples](python/examples/sample_supabase/flow.py) and [TypeScript examples](typescript/examples/select-rows/README.md) use the same named connection for a bounded read, single-row lookup, and disposable row lifecycle.

The single-row operations reject PostgREST control parameters as filter columns before dispatch. Use ordinary table column names in equality filters. The insert marker must also contain a nonblank value so it can be used for read-back. See the [PostgREST query parameter parser](https://github.com/PostgREST/postgrest/blob/main/src/library/PostgREST/ApiRequest/QueryParams.hs).

## Authorization and configuration

Start at [https://supabase.com/dashboard/projects](https://supabase.com/dashboard/projects) and follow the authorization guide shown in Dex Web Connections. The `api_key` field is secret. It is resolved for each call and sent only in the `apikey` header. The connector never places it in a URL, Result, receipt, Failure, or log. Leave `timeout` blank for 15 seconds and `maxResponseBytes` blank for 2,097,152 bytes. A larger bounded value can be entered if a real response page exceeds that limit.

## Failure handling

| Provider outcome | Dex outcome |
| --- | --- |
| Documented success response with valid JSON shape | Happy-path branch |
| Definite refusal before a possible send | Optional `providerRejected` branch |
| Unknown write outcome | Safe operations retry; `createRow` reads back by a request-unique marker and resends within its send cap, then selects optional `uncertain` if unconfirmed |
| Malformed, incomplete, or oversized read response | Optional `invalidResponse` branch; safe writes retry |
| Invalid local input or configuration before dispatch | Optional `defect` branch |

Provider error bodies are never copied into Failures. A Flow fails when an optional branch is selected without wiring. The default retry policy is exponential from one second to five minutes, with unlimited attempts within one hour.

## Mocks

The generated `supabasemock` package provides a default response for each operation. The [real-Dex mock test](go/examples/sample-supabase/flow/workflow_mock_integration_test.go) constructs and runs the first operation this way:

```go
mock := supabasemock.New(t, ConnectionName)
flow := NewFlow(mock.Connection())
```

The mock defaults represent the same Meridian example resource across both operations.

## Verification limits

The provider HTTP behavior is tested with local `httptest` servers, and the sample's mapping has a deterministic unit test. The TypeScript select rows example passed against a local Dex stack and an HTTP provider stand-in. Real Supabase authorization, permissions, and response variants remain unverified.
