# Salesforce record lookup example

This Flow reads one Salesforce record through the static `salesforce-crm` Dex Web connection. Configure that connection using the Salesforce authorization guide, then start `python -m examples.record_lookup.worker` from this package. Start a Flow of type `SalesforceRecordLookup` with a `GetRecordInput` such as `{"sObjectType":"Contact","recordId":"003RM000001AbcdYAC","fields":["Id","Email"]}`.

The integration test starts `dexcli dev` and exercises the checked-in Flow through a real Dex Worker and Client with an inert local Salesforce HTTP fake. Live Salesforce authorization remains unverified.

## Create and delete a disposable Contact

The same Worker registers `SalesforceContactLifecyclePython` on `salesforce-crm`.
The Flow creates a Contact and deletes the confirmed ID. Use a sandbox org if running it against Salesforce.

From `connectors/salesforce/python`, generate the strict FDG 2.0 graph:

```sh
dexcli visualize examples/record_lookup/contact_lifecycle.py --flow SalesforceContactLifecyclePython \
  --python .venv/bin/python --schema-version 2.0 --json --open=false --out /tmp/salesforce-contact-python
```

With the Worker running, submit the Flow with a new ID:

```sh
dexcli flow start salesforce-python-example-001 --flow-type SalesforceContactLifecyclePython \
  --start-step-type CreateSalesforceExampleContact --input '{"last_name":"Disposable Dex example"}' --yes
```

The integration test exercises creation after a 503, then deletion of the returned ID.
