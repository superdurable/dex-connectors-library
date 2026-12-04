# Read a Harvest account record

Run this Worker to read one record or one page. In Dex Web, start `HarvestAccountReadPython` with [the example input](input.example.json) to list ten open invoices. Set `operation` to another [supported query](../../README.md#account-reads) to select a different resource. Queries by ID require a positive `id`. For a subsequent page, pass the cursor from the previous result. Contacts, invoices and estimates accept a client ID. Expenses accept a project ID. Tasks accept an active-state filter.

Configure the `harvest` connection using the [Harvest authorization guide](../../../README.md#connection). Start `dexcli dev -open=false` and point `DEX_FLOW_SERVICE_ADDRESS` at the service it reports. From the package directory, start the Worker with `uv run python -m examples.account_records.worker`.

Run the example against the local Dex service and the recorded provider responses with `uv run pytest examples/account_records/integration_test.py`. The integration test exercises every read through a temporary 503 response and checks the persisted result.

Generate the Flow Definition Graph from the same directory.

```sh
dexcli visualize examples/account_records/flow.py --language python --schema-version 2.0 --lint app --open=false --json --out /tmp/harvest-account-python
```
