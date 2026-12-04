# Delete one Airtable record

Configure the [Airtable connection](../../README.md) named `airtable-record-cleanup` for the disposable test base. Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex server, and supply an input JSON file with `baseId`, `tableIdOrName`, and the `recordId` to delete.

From the package directory, run the Worker and starter in separate terminals.

```sh
uv run python -m examples.delete_record.worker
uv run python -m examples.delete_record.start cleanup-001 examples/delete_record/sample-input.json
```
