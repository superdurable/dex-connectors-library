# Read a HubSpot contact with Dex Python

This Flow reads one contact using the static `hubspot-crm` connection. Only the `found` branch is wired; a missing or rejected record fails the Flow.

Generate the Go example's strict FDG 2.0 reference from `connectors/hubspot`:

```sh
mkdir -p build
cd go
dexcli visualize ./examples/lead-qualification/flow/workflow.go --schema-version 2.0 --json --out ../build/lead-qualification
```

Start `dexcli dev -dex-port 44400 -web-port 44401 -open=false -flow-rendering-dir ./build/lead-qualification`. Configure `hubspot / hubspot-crm` in Dex Web Connections, and set `DEX_CONNECTOR_CONFIG_FILE` to the resulting owner-only `connections.json`. A private app token or HubSpot OAuth connection can be used. The generated project connection handles OAuth refresh outside Flow state.

From `connectors/hubspot/python`, run:

```sh
uv sync --locked
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:44400 DEX_CONNECTOR_CONFIG_FILE=/path/to/connections.json uv run python -m examples.read_contact.main
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:44400 DEX_CONNECTOR_CONFIG_FILE=/path/to/connections.json uv run python -m examples.read_contact.start hubspot-contact-001 examples/read_contact/sample-input.json
```

The first command stays running as a Worker; run the second in another terminal with a new Flow ID each time. `sample-input.json` contains a contact object type, numeric record ID, and the property names to return. The integration test uses a fake provider through a real Dex Worker and Client; a real HubSpot account is needed to verify live authorization and CRM behavior.

## Create and archive a disposable deal

The same Worker registers `HubSpotCreateAndArchivePython` on `hubspot-crm`.
It creates a deal with the supplied properties, then archives the deal ID returned by HubSpot.
Use a test account with deal write permission if running against HubSpot.

From `connectors/hubspot/python`, generate its strict FDG 2.0 graph and submit it to the running Worker:

```sh
dexcli visualize examples/read_contact/flow.py --flow HubSpotCreateAndArchivePython \
  --python .venv/bin/python --schema-version 2.0 --json --open=false \
  --out /tmp/hubspot-create-and-archive-python
dexcli flow start hubspot-python-example-001 --server 127.0.0.1:44400 \
  --flow-type HubSpotCreateAndArchivePython --start-step-type CreateHubSpotExampleRecord \
  --input '{"objectType":"deals","properties":{"dealname":"Disposable Dex example","dealstage":"appointmentscheduled","pipeline":"default"}}' --yes
```

Use a new Flow ID for each run. The example integration test sends a 503 on the first create attempt and verifies the Worker retries before archiving the returned ID.
