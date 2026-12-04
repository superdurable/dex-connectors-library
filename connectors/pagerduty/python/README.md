# PagerDuty connector for Python

Install with `pip install dex-connector-pagerduty==0.4.0`. The package requires
`dex-connectors-sdk==0.14.0` and `dex-python-sdk>=1.28.0`. It implements all nine
manifest operations with Go-compatible branches, defaults, and failure classification.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `listIncidents` | `new_list_incidents_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getIncident` | `new_get_incident_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listIncidentNotes` | `new_list_incident_notes_step` | `listed` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listLogEntries` | `new_list_log_entries_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getLogEntry` | `new_get_log_entry_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `getUser` | `new_get_user_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `updateIncident` | `new_update_incident_step` | `updated` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `createIncident` | `new_create_incident_step` | `created` | `providerRejected`, `uncertain`, `defect` |
| `createIncidentNote` | `new_create_incident_note_step` | `created` | `notFound`, `providerRejected`, `uncertain`, `defect` |

`listLogEntries` uses the same page window as `listIncidents`. Writes require
the PagerDuty actor's email address as `fromUserEmail`. The incident update
sets an absolute status and can safely retry. Incident creation uses a stable
key for read-back before resending. Note creation caps possible sends and
selects `uncertain` when acceptance remains unresolved.

Custom connections passed to `new_connection_with_operations`
must now supply all nine operations. Built-in provider connections supply them
automatically.

`listIncidents` sends `limit` (zero or omitted means 25, at most 100) and a
nonnegative `offset` (zero or omitted starts at the first incident). `getIncident` unwraps PagerDuty's `incident` envelope and selects
`notFound` for HTTP 404. 408, 429, 5xx, and transport failures retry; other
non-200 responses select `providerRejected`.

## Authorization

Create a Dex Web connection named `pagerduty` as described in the
[connector README](../README.md#authorization). The REST API key travels only
in the `Authorization: Token token=...` header and is resolved for every attempt.

## Example

[`examples/incident_review`](examples/incident_review/flow.py) checks the page
window, lists incidents with `new_list_incidents_step`, and records the page. The same Worker serves the [seven additional operation Flows](examples/incident_review/operations.py).
Run the Worker with `uv run python -m examples.incident_review.worker` after
`dexcli dev` has loaded a project containing the `pagerduty` connection.

## Tests

`pagerdutymock.Mock` scripts all nine operations and defaults to the manifest mock
answers. Run `uv run pytest tests` for provider parity and manifest contract
checks.

Run `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:<dex-port> uv run pytest examples/incident_review/integration_test.py`
to test the new Flows through a real Dex Worker and Client with Go-recorded
provider responses. Live PagerDuty authorization and provider behavior remain
unverified.
