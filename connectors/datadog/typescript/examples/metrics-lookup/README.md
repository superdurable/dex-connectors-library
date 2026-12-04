# Datadog metrics lookup

`MetricsLookupFlow` accepts `from`, `to` (Unix seconds), and a Datadog metric
`query`. It calls `newQueryMetricsStep` through the static `datadog` connection
and completes with `MetricsQuery`. The optional failure branches are unwired.

From `connectors/datadog/typescript`, install dependencies with `npm ci`.
Start `dexcli dev` with ports of your choice, set `DEX_FLOW_SERVICE_ADDRESS` to
the resulting Dex gRPC address, and run `npm run integration:metrics-lookup`.
The runner uses a provider stand-in on a free local port and checks a rate-limit
retry, successful completion, and an unwired authentication rejection through
a real Dex Worker and Client.

For a configured Datadog connection in Dex Web, run
`npx tsx examples/metrics-lookup/main.ts`. The Worker reads project
configuration from the environment and keeps the keys outside Flow state.
Start `DatadogMetricsLookup` with a request such as
`{"from":1793145600,"to":1793149200,"query":"system.cpu.user{*}"}`.
Use a recent window for a live account.

Generate and inspect the Flow Definition Graph with
`dexcli visualize examples/metrics-lookup/flow.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/datadog-metrics-lookup`.

## Manage monitors

The Worker registers these Flows under the `datadog` connection. Start one in Dex Web with a unique Flow ID.

| Flow type | Example input |
| --- | --- |
| `DatadogCreateMonitorTypeScript` | `{"name":"Dex test","query":"avg(last_5m):avg:system.cpu.user{*} > 90","message":"Test monitor"}` |
| `DatadogGetMonitorTypeScript` | `{"monitorId":42}` |
| `DatadogUpdateMonitorTypeScript` | `{"monitorId":42,"message":""}` |
| `DatadogDeleteMonitorTypeScript` | `{"monitorId":42}` |

Use a test Datadog organization and a disposable monitor. Use the ID returned by creation or the numeric ID from **Monitors > Manage Monitors**. The example message contains no notification recipients. Updating with an empty message clears it. Delete the disposable monitor when finished.

```sh
npm run build
ln -s ../.. node_modules/@superdurable/connector-datadog
for flow in DatadogCreateMonitorTypeScript DatadogGetMonitorTypeScript DatadogUpdateMonitorTypeScript DatadogDeleteMonitorTypeScript; do
  dexcli visualize examples/metrics-lookup/management.ts --flow "$flow" \
    --typescript-compiler node_modules/typescript --schema-version 2.0 --lint app \
    --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 npm run integration:metrics-lookup
```

The integration check returns a monitor ID without accompanying metadata. The Dex Worker persists the ID, retries a temporary read-back failure, and confirms creation with a single send. Live Datadog operations remain unverified.
