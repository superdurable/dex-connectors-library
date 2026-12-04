# Create one Airtable record

Configure the [Airtable connection](../../README.md) named `airtable-record-intake` for the test base. Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex server, and supply an input JSON file with `baseId`, `tableIdOrName`, and the `fields` to append.

From the package directory, run the Worker and starter in separate terminals.

```sh
uv run python -m examples.create_record.worker
uv run python -m examples.create_record.start intake-001 examples/create_record/sample-input.json
```
