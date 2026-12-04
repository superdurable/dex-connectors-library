# Datadog TypeScript connector

`@superdurable/connector-datadog` provides the generated `newQueryMetricsStep`
and `newListMonitorsStep` factories, typed inputs and outputs, and a Datadog
provider client. It implements all six operations from the connector manifest. Each operation resolves both private keys for every call.

`queryMetrics` accepts `from` and `to` in Unix seconds and a nonblank Datadog
metric expression. `listMonitors` accepts a zero-based `page` and `pageSize`;
zero page size selects 100, and both fields are optional. The success branches are `queried` and `listed`.
Monitor lookup and write inputs require positive JavaScript safe integers.
Optional `providerRejected`, `invalidResponse`, and `defect` branches fail a
Flow when unwired. HTTP 408, 409, 429, 5xx, and transport failures retry.

The [metrics lookup example](examples/metrics-lookup/README.md) is the consuming
Flow. It binds the static `datadog` connection, calls `queryMetrics`, and
retains the safe result. Its local integration runner exercises the same Flow
through a real Dex Worker and Client with a loopback Datadog stand-in.
`newProjectConnection` validates the named project's configuration and
credentials before binding the client.

From this directory, run `npm ci`, `npm run check`, and, with a local Dex server
address in `DEX_FLOW_SERVICE_ADDRESS`, `npm run integration:metrics-lookup`.
The integration runner does not use live Datadog credentials. Live Datadog
authorization and provider behavior remain unverified.

The [monitor examples](examples/metrics-lookup/README.md) cover creation, lookup, absolute updates, and deletion. Custom connection bindings must supply all six operations in v0.3.0. The generated mock connection provides defaults for each operation.
