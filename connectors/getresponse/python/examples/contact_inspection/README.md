# GetResponse Python contact inspection

This runnable Flow calls `listContacts` using the static `getresponse` connection, stores the page in an Attribute, and completes with the typed result. Sign in at https://app.getresponse.com/api, open Integrations and API > API, and generate or copy the API Key into the secret `api_key` field. This release supports SMB accounts; leave `baseUrl`, timeout, and response-size fields blank for their displayed defaults.

With `DEX_PROJECT_*` and `DEX_FLOW_SERVICE_ADDRESS` set for a running Dex development environment, run from `connectors/getresponse/python`:

```bash
uv run python -m examples.contact_inspection.worker
```

Start Flow type `GetResponseContactInspection` with a unique Flow ID and input `{"page":1,"perPage":20}`. The Worker has no inbound listener. Optional outcome branches are unwired and fail the Flow when selected.

Generate a strict FDG 2.0 graph from this package with `dexcli visualize ./examples/contact_inspection/flow.py --language python --python .venv/bin/python --schema-version 2.0 --json --out /tmp/getresponse-python-fdg --open=false`. The graph must report `valid: true` with no diagnostics. Run `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8905 uv run pytest -q examples/contact_inspection/integration_test.py` against `dexcli dev` for the real Worker retry path. Live GetResponse authorization has not been tested.

## Queue or maintain a test contact

The same Worker registers `GetResponseQueueContactPython` and
`GetResponseContactMaintenancePython` on `getresponse`. The first returns the
email and list token that GetResponse accepted for processing. The second
updates and deletes a disposable contact whose ID you supply.

From `connectors/getresponse/python`, generate the strict FDG 2.0 graphs:

```sh
for flow in GetResponseQueueContactPython GetResponseContactMaintenancePython; do
  dexcli visualize examples/contact_inspection/contact_writes.py --flow "$flow" \
    --python .venv/bin/python --schema-version 2.0 --json --open=false --out "/tmp/$flow"
done
```

With the Worker running, use a test list token and a disposable contact ID:

```sh
dexcli flow start getresponse-queue-python-001 --flow-type GetResponseQueueContactPython \
  --start-step-type QueueGetResponseExampleContact \
  --input '{"email":"ada@example.com","campaignId":"list123","name":"Ada"}' --yes

dexcli flow start getresponse-maintain-python-001 --flow-type GetResponseContactMaintenancePython \
  --start-step-type UpdateGetResponseExampleContact \
  --input '{"contactId":"abc123","name":"Dex example"}' --yes
```

The integration test exercises both Flows on Dex against a local stand-in. It
verifies retry after a 503 during creation, and after an update response that
contains the wrong contact ID.
