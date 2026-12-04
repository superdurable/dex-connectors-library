# Delete one Airtable record

Configure the [Airtable connection](../../README.md) named `airtable-record-cleanup` for the disposable test base. Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex server, and supply an input JSON file with `baseId`, `tableIdOrName`, and the `recordId` to delete.

From the package directory, run the Worker and starter in separate terminals.

```sh
npm run build
npx tsx examples/delete-record/main.ts
npx tsx examples/delete-record/start.ts examples/delete-record/input.example.json
```
