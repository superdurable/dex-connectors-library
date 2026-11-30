# Create one Airtable record

Configure the [Airtable connection](../../README.md) named `airtable-record-intake` for the test base. Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex server, and supply an input JSON file with `baseId`, `tableIdOrName`, and the `fields` to append.

From the package directory, run the Worker and starter in separate terminals.

```sh
npm run build
npx tsx examples/create-record/main.ts
npx tsx examples/create-record/start.ts examples/create-record/input.example.json
```
