# PagerDuty connector for TypeScript

Install `@superdurable/connector-pagerduty@0.3.0`. It implements all nine manifest operations and requires `@superdurable/connectors-sdk@0.13.0` and `@superdurable/dex>=1.28.0`.

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `listIncidents` | `newListIncidentsStep` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getIncident` | `newGetIncidentStep` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listIncidentNotes` | `newListIncidentNotesStep` | `listed` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listLogEntries` | `newListLogEntriesStep` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getLogEntry` | `newGetLogEntryStep` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `getUser` | `newGetUserStep` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `updateIncident` | `newUpdateIncidentStep` | `updated` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `createIncident` | `newCreateIncidentStep` | `created` | `providerRejected`, `uncertain`, `defect` |
| `createIncidentNote` | `newCreateIncidentNoteStep` | `created` | `notFound`, `providerRejected`, `uncertain`, `defect` |

`listLogEntries` uses the same page window as `listIncidents`. Writes require
the PagerDuty actor's email address as `fromUserEmail`. The incident update
sets an absolute status and can safely retry. Incident creation uses a stable
key for read-back before resending. Note creation caps possible sends and
selects `uncertain` when acceptance remains unresolved.

Custom connections passed to `newConnectionWithOperations`
must now supply all nine operations. Built-in provider connections supply them
automatically.

`listIncidents` requests a page of 1–100 incidents; an omitted or zero limit selects 25, and an omitted or zero offset starts at the first incident. A negative offset is a local defect. `getIncident` escapes the supplied ID as a URL path segment. HTTP 408, 429, 5xx, and transport errors retry. All other non-200 responses are terminal provider rejections, except HTTP 404 on `getIncident`, which selects `notFound`.

HTTP errors retain their status classification even when the error body exceeds `maxResponseBytes`. An oversized HTTP 200 body selects `invalidResponse`.

Create a Dex Web connection named `pagerduty` using the [authorization instructions](../README.md#authorization). The API key is resolved for each attempt and sent only in the `Authorization` header. Leave configuration fields blank for the manifest defaults.

Project connections accept `timeout` as a Go duration such as `1m` or as nanoseconds. The configured duration controls each provider request; `maxResponseBytes` bounds the response body.

The [incident review example](examples/incident-review/README.md) runs a real Dex Worker and persists an incident page or detail. The same Worker serves the [seven additional operation Flows](examples/incident-review/operations.ts). Run `npm run check` for unit, conformance, type, and lint checks. Run `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:<dex-port> npm run test:integration` against `dexcli dev` to test the example through a real Worker and Client.

Live PagerDuty authorization and provider responses remain unverified; use a user-controlled Dex Web connection to exercise them.
