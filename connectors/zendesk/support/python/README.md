# Zendesk Support Python connector

Version 0.4.0 supports all 24 Zendesk Support operations and the `ticketChanged` poll Trigger with `dex-connectors-sdk` 0.12.0 or later. The [read-ticket Worker](examples/read_ticket/README.md) registers the generated ticket, ticket-field, user, and organization Steps on the static `zendesk-support-desk` connection.

When you construct a connection with custom operations, implement the full generated operation set. To clear tags or organization domains, supply an empty tuple. Omit the field to leave its current value alone. A blank external ID on a creation request derives one from the stable Dex call ID, which lets a retry identify the created resource.

Run `uv sync --group dev` and `uv run pytest` to replay Go-recorded requests and outcomes. The [example README](examples/read_ticket/README.md) gives the command to run the management Flows through a local Dex Worker and Client. The integration tests use recorded provider responses. Live Zendesk authorization and API behavior remain unverified.

## ticketChanged Trigger

`ticketChanged` reads Zendesk's cursor-based incremental ticket export at parity with the Go connector, as the [connector README](../README.md#ticketchanged-trigger) describes: a baseline that delivers no existing ticket, `created`, `updated`, and (with `includeDeleted`) `deleted` changes, a restart by `start_time` when Zendesk rejects a cursor, a 429 pause for `Retry-After`, and `per_page` halving for oversized pages. Its cursor documents and event IDs equal Go's, so Go and Python replicas share one binding; `tests/fixtures/go-ticket-export-cases.json`, recorded from the Go fetcher, pins requests, cursors, event IDs, and payloads. The connection must authenticate as a Zendesk administrator.

The [ticket change example](examples/ticket_changed/README.md) wires the saved binding into a Flow:

```python
target = new_dex_flow_trigger_target(
    dex_client,
    flow,
    accepts_event=accepts_every_ticket_change,
    resolve_flow_id=resolve_ticket_change_flow_id,
    map_to_flow_input=map_to_ticket_change,
)
route = ProjectTicketChangedTriggerRoute(TICKET_CHANGED_TRIGGER_BINDING, target)
return new_project_ticket_trigger_runner(
    project, connection, ProjectTicketTriggerRunnerConfig([route], logger=logger)
)
```

`new_project_ticket_trigger_runner` loads each binding's saved configuration and records every change in the binding's project Trigger inbox before its cursor commits in the project poll cursor. `new_ticket_trigger_runner` takes targets and cursor stores directly, and `new_ticket_changed_trigger` keeps its cursor in memory, so it records a new baseline on every start. Every binding of one `Client` shares its export request spacing: 10 requests per minute by default, or `Client(..., incremental_export_requests_per_minute=30)` for a High Volume account. `pollInterval` must be at least 5s.
