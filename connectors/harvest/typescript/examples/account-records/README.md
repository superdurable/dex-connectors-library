# Read a Harvest account record

Run this Worker to read one record or one page. In Dex Web, start `HarvestAccountReadTypeScript` with [the example input](input.example.json) to list ten open invoices. Set `operation` to another [supported query](../../README.md#account-reads) to select a different resource. Queries by ID require a positive decimal `id` as text. Supply client and project filter IDs as decimal text as well. For a subsequent page, pass the cursor from the previous result. Contacts, invoices and estimates accept a client ID. Expenses accept a project ID. Tasks accept an active-state filter.

Configure the `harvest` connection using the [Harvest authorization guide](../../../README.md#connection). Start `dexcli dev -open=false` and point `DEX_FLOW_SERVICE_ADDRESS` at the service it reports. From the package directory, start the Worker with `npm exec -- tsx examples/account-records/main.ts`.

Run the example against the local Dex service and the recorded provider responses with `npm run integration:account-records`. The integration test exercises every read through a temporary 503 response and checks the persisted result.

Generate the Flow Definition Graph from the same directory.

```sh
dexcli visualize examples/account-records/flow.ts --language typescript --schema-version 2.0 --lint app --open=false --json --out /tmp/harvest-account-typescript
```
