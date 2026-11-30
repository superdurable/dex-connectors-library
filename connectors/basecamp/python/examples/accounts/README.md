# Account discovery Flow (Python)

This runnable Flow calls `listAccounts` through the static `basecamp` Dex Web connection. Configure OAuth in the [connector guide](../../../README.md), then run `uv run python -m examples.accounts.worker` from the Python package directory. The result is stored in a declared Attribute.

Run `dexcli visualize python/examples/accounts/flow.py --schema-version 2.0 --lint app --json --python python/.venv/bin/python --out /tmp/basecamp-python-fdg --open=false` from the connector directory. With `dexcli dev` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `uv run pytest examples/accounts/integration_test.py` from the Python package directory to verify the real Worker and Client path against a local provider fixture. Live Basecamp authorization has not been verified.

## Read an account resource

The same worker registers `BasecampResourceReadPython`. Start this Flow with
`operation`, `accountId`, and, when listed below, `resourceId`. Use the
account ID from the accounts Flow. Each successful read returns the record or
page from its operation-specific Step.

| Operation | Resource ID |
| --- | --- |
| `listProjects` | Omit |
| `getProject` | project ID |
| `listTodos` | todo list ID |
| `getTodo` | todo ID |
| `listPeople` | Omit |
| `listProjectPeople` | project ID |
| `getPerson` | person ID |
| `listTodoLists` | todo set ID |
| `getTodoList` | todo list ID |
| `listMessages` | message board ID |
| `getMessage` | message ID |
| `listScheduleEntries` | schedule ID |
| `getScheduleEntry` | entry ID |

For example, start a project lookup with

```json
{"operation":"getProject","accountId":"123","resourceId":"456"}
```
