# Upsert contact with Google Sheets

This Flow uses the `google-sheets-contacts` project connection, reads the `email`, `name`, and `status` columns, and upserts a contact by email. Configure the Google Sheets OAuth connection in Dex Web as described in the [connector README](../../../README.md), then start a local Dex server and run `uv run python -m examples.upsert_contact.main` from `connectors/google/spreadsheet/python`.

Start `GoogleSheetsUpsertContactPython` with a unique Flow ID and this JSON input:

```json
{"spreadsheetId":"your-spreadsheet-id","sheetName":"Contacts","email":"ada@example.test","name":"Ada","status":"active"}
```

Only `upserted` is wired. A conflict, provider rejection, invalid response, uncertain write, or local defect fails the Flow. `integration_test.py` verifies retry and routing through a real local Dex Worker and Client with an inert provider stand-in.


## Spreadsheet, tab, and row operations

The Worker also registers the eight Flows in [`operations.py`](operations.py). Start each Flow by type with a unique Flow ID. Replace example IDs and ranges with values from an app-accessible test spreadsheet. Deleting a spreadsheet removes its Drive file. Deleting a tab or clearing a range removes data from the workbook.

| Flow type | Example input |
| --- | --- |
| `GoogleSheetsGetSpreadsheetPython` | `{"spreadsheetId":"test-sheet-id"}` |
| `GoogleSheetsCreateSpreadsheetPython` | `{"title":"Dex test spreadsheet"}` |
| `GoogleSheetsDeleteSpreadsheetPython` | `{"spreadsheetId":"test-sheet-id"}` |
| `GoogleSheetsCreateSheetPython` | `{"spreadsheetId":"test-sheet-id","title":"Contacts"}` |
| `GoogleSheetsDeleteSheetPython` | `{"spreadsheetId":"test-sheet-id","sheetId":1}` |
| `GoogleSheetsClearValuesPython` | `{"spreadsheetId":"test-sheet-id","range":"Contacts!A2:C3"}` |
| `GoogleSheetsAppendRowPython` | `{"spreadsheetId":"test-sheet-id","sheetName":"Contacts","values":["Ada","active"]}` |
| `GoogleSheetsUpdateRowPython` | `{"spreadsheetId":"test-sheet-id","sheetName":"Contacts","rowNumber":2,"values":["Ada","active"]}` |

Set `DEX_FLOW_SERVICE_ADDRESS` to the local Dex gRPC endpoint and run `uv run pytest -q examples/upsert_contact/integration_test.py`. The mock provider exercises all eight Flows, including an append deferred by HTTP 503.
