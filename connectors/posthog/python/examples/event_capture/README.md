# PostHog Python event capture

This runnable Flow captures one event through the static `posthog` connection.
Configure the project token in Dex Web, then run
`uv run python -m examples.event_capture.worker` from `python/` with
`DEX_PROJECT_*` and `DEX_FLOW_SERVICE_ADDRESS` set. Start
`PostHogPythonEventCapture` with input such as:

```json
{"event":"Signed Up","distinctId":"member-1","timestamp":"2026-10-29T00:00:00Z"}
```

Generate strict FDG 2.0 with
`dexcli visualize examples/event_capture/flow.py --schema-version 2.0 --json --python .venv/bin/python --out /tmp/posthog-python-fdg --lint app`.
The integration test runs this Flow through a real Dex Worker and Client using
the generated mock. Live PostHog authorization and ingestion remain unverified.

## Capture profile activity

The same Worker registers [`PostHogProfileActivity`](profile_activity.py),
which associates an alias, sets the person’s plan, and captures page and
screen views. Use synthetic identifiers in a test PostHog project.

```json
{"distinctId":"test-person","alias":"test-alias","timestamp":"2026-10-29T00:00:00Z","plan":"trial","pageUrl":"https://example.com/start","screenName":"Welcome"}
```

From `connectors/posthog/python`, generate the strict FDG 2.0 graph:

```sh
dexcli visualize examples/event_capture/profile_activity.py --flow PostHogProfileActivity \
  --python .venv/bin/python --schema-version 2.0 --json --open=false --out /tmp/posthog-profile-python
```

Run `uv run pytest examples/event_capture/integration_test.py` with
`DEX_FLOW_SERVICE_ADDRESS` set to a local `dexcli dev -open=false` server.
The test checks all four events and verifies that a 503 retry preserves the
event UUID and timestamp. It uses a simulated PostHog provider.
