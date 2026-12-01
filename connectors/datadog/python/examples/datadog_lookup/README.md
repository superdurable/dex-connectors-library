# Datadog Python lookup and monitor examples

Run `uv run python -m examples.datadog_lookup.worker` with your local Dex project and its named `datadog` connection.

## Manage monitors

The Worker registers these Flows under the `datadog` connection. Start one in Dex Web with a unique Flow ID.

| Flow type | Example input |
| --- | --- |
| `DatadogCreateMonitorPython` | `{"name":"Dex test","query":"avg(last_5m):avg:system.cpu.user{*} > 90","message":"Test monitor"}` |
| `DatadogGetMonitorPython` | `{"monitorId":42}` |
| `DatadogUpdateMonitorPython` | `{"monitorId":42,"message":""}` |
| `DatadogDeleteMonitorPython` | `{"monitorId":42}` |

Use a test Datadog organization and a disposable monitor. Use the ID returned by creation or the numeric ID from **Monitors > Manage Monitors**. The example message contains no notification recipients. Updating with an empty message clears it. Delete the disposable monitor when finished.

```sh
for flow in DatadogCreateMonitorPython DatadogGetMonitorPython DatadogUpdateMonitorPython DatadogDeleteMonitorPython; do
  dexcli visualize examples/datadog_lookup/management.py --flow "$flow" --python .venv/bin/python \
    --schema-version 2.0 --lint app --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run pytest examples/datadog_lookup/integration_test.py
```

The integration check returns a monitor ID without accompanying metadata. The Dex Worker persists the ID, retries a temporary read-back failure, and confirms creation with a single send. Live Datadog operations remain unverified.
