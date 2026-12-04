# Zendesk Support for Dex TypeScript

Version 0.4.0 supports all 24 Zendesk Support operations and the `ticketChanged` poll Trigger on `@superdurable/connectors-sdk` 0.12.0. The [customer-issue Worker](examples/customer-issue/README.md) registers the generated ticket, ticket-field, user, and organization Steps on the static `zendesk-support` connection. Store the email and API token through Dex Web Connections.

Custom connection builders accept the full generated operation set. IDs and counts declared as `SignedInteger` use safe JavaScript numbers or native raw JSON integers for larger values. Use the examples' `exactIntegerJSONCodec` at typed Flow boundaries to preserve larger IDs. Supply an empty array to clear tags or organization domains. A blank external ID on a creation request derives one from the stable Dex call ID for retry read-back.

Run `npm ci` and `npm run check` to replay Go-recorded requests and outcomes. The [example README](examples/customer-issue/README.md) gives the command to run the management Flows through a local Dex Worker and Client. The integration tests use recorded provider responses. Live Zendesk authorization and API behavior remain unverified.

## ticketChanged Trigger

`ticketChanged` reads Zendesk's cursor-based incremental ticket export at parity with the Go connector, as the [connector README](../README.md#ticketchanged-trigger) describes: a baseline that delivers no existing ticket, `created`, `updated`, and (with `includeDeleted`) `deleted` changes, a restart by `start_time` when Zendesk rejects a cursor, a 429 pause for `Retry-After`, and `per_page` halving for oversized pages. Its cursor documents and event IDs equal Go's, so Go and TypeScript replicas share one binding; `test/fixtures/go-ticket-export-cases.json`, recorded from the Go fetcher, pins requests, cursors, event IDs, and payloads. The connection must authenticate as a Zendesk administrator.

The [ticket-changed example](examples/ticket-changed/README.md) wires the saved binding into a Flow, as [app.ts](examples/ticket-changed/app.ts) does:

```ts
return newProjectTicketTriggerRunner(project, connection, {
  ticketChangedRoutes: [{ bindingName: TicketChangedTriggerBinding, target: newDexFlowTriggerTarget(client, flow, acceptEveryTicketChange, resolveFlowId, mapToFlowInput) }],
});
```

`newProjectTicketTriggerRunner` loads each binding's saved configuration and records every change in the binding's project Trigger inbox before its cursor commits in the project poll cursor. `newTicketTriggerRunner` takes targets and cursor stores directly, and `newTicketChangedTrigger` keeps its cursor in memory, so it records a new baseline on every start. Every binding of one `ZendeskClient` shares its export request spacing: 10 requests per minute by default, or `incrementalExportRequestsPerMinute: 30` for a High Volume account. `pollInterval` must be at least 5s, and the `logger` option receives the runner's records, which never carry ticket payloads, cursors, or credentials.

Regenerate from the repository root with `GOWORK=off go run ./cmd/connectorctl generate connectors/zendesk/support/connector.yaml`, then check drift with `GOWORK=off go run ./cmd/connectorctl generate --check connectors/zendesk/support/connector.yaml`.
