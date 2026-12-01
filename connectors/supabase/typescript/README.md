# Supabase connector for TypeScript

Install `@superdurable/connector-supabase@0.2.0`. This package provides all six Supabase operations for Dex TypeScript applications.
It exports generated models, operation definitions, named connection helpers,
Step factories, and manifest mocks.

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `selectRows` | `newSelectRowsStep` | `selected` | `providerRejected`, `invalidResponse`, `defect` |
| `upsertRows` | `newUpsertRowsStep` | `upserted` | `providerRejected`, `invalidResponse`, `defect` |
| `getRow` | `newGetRowStep` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `createRow` | `newCreateRowStep` | `created` | `providerRejected`, `defect`, `uncertain` |
| `updateRow` | `newUpdateRowStep` | `updated` | `providerRejected`, `invalidResponse`, `defect` |
| `deleteRow` | `newDeleteRowStep` | `deleted` | `providerRejected`, `invalidResponse`, `defect` |

`selectRows` reads one bounded PostgREST page. Its `columns` field is a comma
separated identifier list; blank selects all columns. Its `limit` ranges from
1 through 1000, with zero selecting 100. `upsertRows` merges 1 through 100
complete rows on the database enforced unique `onConflict` columns. It sends
`Prefer: resolution=merge-duplicates,return=representation` and returns the
provider's JSON row array. Repeated writes use the same conflict keys, so
transport, 408, 429, and 5xx failures retry safely. Invalid local input and
credentials choose `defect`; malformed or oversized success responses choose
`invalidResponse`. Failure messages never include provider error bodies.
Serialized output JSON preserves provider numeric literals, including integers above
JavaScript's safe integer range and decimal scale.

Configure the Dex Web connection named `supabase` with the project Data API URL
ending in `/rest/v1` and the private `api_key` field. See the [connector
configuration guide](../README.md#authorization-and-configuration). The
`timeout` field is a positive Go duration and `maxResponseBytes` is a positive
byte count; blank uses the manifest defaults. The client resolves the API key
for each request and sends it only in the `apikey` header.

The runnable [row examples](examples/select-rows/README.md) uses the
static `supabase` connection. The Worker registers bounded select, single-row lookup, and a disposable row lifecycle. The generated mock cases are available through
`@superdurable/connector-supabase/mock`.

Run `npm ci`, `npm run check`, and, with a local Dex server address in
`DEX_FLOW_SERVICE_ADDRESS`, `npm run test:integration`. The conformance suite
replays Go recorded provider requests and outcomes. Live Supabase authorization
and provider behavior have not been verified.

Custom connection bindings supply all six operations in v0.2.0. Use the generated mock connection to script any operation.
