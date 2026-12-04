# Google Contacts list Flow (Python)

This runnable Flow uses `listContacts` with the static `google-contacts` connection. Run `uv run pytest tests/test_manifest_contract.py` to check registration. From the connector directory, generate FDG 2.0 with `dexcli visualize python/examples/contacts/flow.py --schema-version 2.0 --lint app --json --python python/.venv/bin/python --out /tmp/google-contacts-python-fdg --open=false`.

With `dexcli dev` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `uv run pytest examples/contacts/integration_test.py` for the real Worker and Client path. Configure the Google OAuth connection in Dex Web before running `uv run python -m examples.contacts.worker` against Google. Live Google authorization has not been verified here.

## Update and delete a disposable contact

The same Worker registers `GoogleContactMaintenancePython` on `google-contacts`.
It reads the selected contact's source etag, replaces its name, clears its email,
and deletes the contact. Use only a disposable contact in a test account.

From `connectors/google/contacts/python`, generate the strict FDG 2.0 graph:

```sh
dexcli visualize examples/contacts/maintenance.py --flow GoogleContactMaintenancePython \
  --python .venv/bin/python --schema-version 2.0 --json --open=false \
  --out /tmp/google-contact-maintenance-python
```

With the Worker running, replace the sample resource name with your disposable contact's resource name:

```sh
dexcli flow start google-contact-python-example-001 --flow-type GoogleContactMaintenancePython \
  --start-step-type ReadGoogleExampleContactRevision --input '{"resourceName":"people/c123"}' --yes
```

The local Dex integration test verifies read-back after an HTTP 412 and confirms the deletion from a Google-shaped 404 response.
