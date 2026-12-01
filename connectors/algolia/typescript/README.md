# Algolia connector for Dex TypeScript

Install with `npm install @superdurable/connector-algolia @superdurable/dex`.
Use Node.js 22 or 24. This package implements all six operations from the
[Algolia connector contract](../README.md).

| Operation | Factory | Happy branch |
| --- | --- | --- |
| `search` | `newSearchStep` | `searched` |
| `getObject` | `newGetObjectStep` | `found` |
| `listIndices` | `newListIndicesStep` | `listed` |
| `saveObject` | `newSaveObjectStep` | `saved` |
| `partialUpdateObject` | `newPartialUpdateObjectStep` | `updated` |
| `deleteObject` | `newDeleteObjectStep` | `deleted` |

Write results include a stable record ID and the queued Algolia task ID.
Partial updates set only the supplied string attributes on an existing record.

The [runnable examples](examples/index-search) bind the static `algolia`
connection for index searches, index listings, record replacements, and test
record maintenance. Configure the application ID and restricted API key as
described in the [authorization guide](../README.md#authorization). The Worker
resolves credentials for each call.

Run `npm ci && npm run check` for type checking, lint, build, and Go-recorded
provider parity. The examples also exercise a real Dex Worker with simulated
Algolia responses. Live Algolia access remains unverified.

For custom bindings, implement all six methods in `Operations` and pass
that object to `newConnectionWithOperations`. For scripted tests,
`GeneratedMock` supplies defaults for all six operations.
