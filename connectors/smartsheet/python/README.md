# Smartsheet connector for Python

Install with `pip install dex-connector-smartsheet==0.2.0`. The package
requires `dex-connectors-sdk==0.12.0` and `dex-python-sdk>=1.28.0`. It
implements all 25 manifest operations with the same branches, defaults, and
failure classification as the Go module.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `listSheets` | `new_list_sheets_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getSheet` | `new_get_sheet_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `getRow` | `new_get_row_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listColumns` | `new_list_columns_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getColumn` | `new_get_column_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `getFolder` | `new_get_folder_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listWorkspaces` | `new_list_workspaces_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getWorkspace` | `new_get_workspace_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |

`listSheets` reads one page: `page` zero means 1, `page_size` zero means 100,
at most 1000. `getSheet` requires a positive sheet ID and returns its columns
and rows, keeping each row's cell objects as untouched JSON; 404 selects
`notFound`. 408, 409, 429, 5xx, and transport failures retry; 401, 403, and
other non-200 responses select `providerRejected`.

## Authorization

Create a Dex Web connection named `smartsheet` as described in the
[connector README](../README.md#connection). The API access token travels only
in the `Authorization: Bearer` header and is resolved for every attempt.

## Example

[`examples/smartsheet_lookup`](examples/smartsheet_lookup/flow.py) lists a page
of sheets and reads the first one. Run the Worker with
`uv run python -m examples.smartsheet_lookup.worker` after `dexcli dev` has
loaded a project containing the `smartsheet` connection. The same Worker
registers the [row, column, folder, and workspace Flows](examples/smartsheet_lookup/operations.py).
For workspace pagination, pass the returned token using the `lastKey` Flow input.
The Worker also registers all 17 [write Flows](examples/smartsheet_lookup/write_flows.py).
Repeated updates apply absolute values. Creates use bounded sends and return
an uncertain outcome if Smartsheet never confirms the creation.

## Tests

`smartsheetmock.Mock` scripts the operations and defaults to the manifest answers.
Run `uv run pytest tests` for provider parity and manifest contract checks.
With a local Dex stack, set `DEX_FLOW_SERVICE_ADDRESS` and run
`uv run pytest examples/smartsheet_lookup/queries_integration_test.py` to verify
the read Flows against recorded provider responses. Run
`uv run pytest examples/smartsheet_lookup/writes_integration_test.py` with the
same server address for the mutations, including retries and the create send cap.

In v0.2.0, custom connections must provide each declared operation. Connections
created from a Smartsheet client or a Dex project bind them automatically.
