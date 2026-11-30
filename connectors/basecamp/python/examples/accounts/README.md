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

## Change a resource

The account Worker also serves [the resource action Flow](resource_actions.py). Start `BasecampResourceActionPython` with `operation`, `accountId`, and `resourceId` to change one resource on the named connection. Copy the account ID from `listAccounts` and the resource ID from its list Query. IDs are positive decimal strings.

| Resource | Supported operations |
| --- | --- |
| Project | `updateProject`, `grantProjectAccess`, `revokeProjectAccess`, `archiveProject`, `unarchiveProject`, `trashProject` |
| Message | `updateMessage`, `publishMessage`, `pinMessage`, `unpinMessage`, `trashMessage` |
| To-do | `completeTodo`, `uncompleteTodo`, `trashTodo`, `repositionTodo` |
| To-do list | `updateTodoList`, `repositionTodoList`, `trashTodoList` |
| Schedule entry | `trashScheduleEntry` |

For either reposition operation, supply the absolute one-based `position` as a decimal string in the Flow start input. For `repositionTodo`, an optional `parentId` moves the item to another to-do list or set. An empty value keeps its parent. Status and position changes return the resource ID and its acknowledged status. Once a request may have reached Basecamp, a subsequent rejection retries because it cannot establish the earlier outcome.

For project and to-do list updates, supply the replacement `name` and `description`. For message updates, supply `subject` and `content`. Updates and publication return the resource confirmed by Basecamp. To change project access, pass the project ID as `resourceId` and the existing person’s decimal ID from `listPeople` as `personId`. The Flow returns both IDs and the acknowledged access change.

Generate the action graph from the language package directory.

```sh
dexcli visualize examples/accounts/resource_actions.py --language python --python .venv/bin/python --schema-version 2.0 --lint app --json --open=false --out /tmp/basecamp-actions-python
```


## Replace a to-do or schedule entry

The same Worker serves `BasecampUpdateTodoPython` and `BasecampUpdateScheduleEntryPython`. Each accepts the connector's typed operation input and returns the updated resource. Obtain `accountId`, the resource ID, and person IDs from the corresponding list Queries.

For a to-do, supply its content and both full person lists. An empty `assigneeIds` or `completionSubscriberIds` list clears that list. For a schedule entry, omit `participantIds` to preserve participants or supply an empty list to remove them all. Use calendar dates for all-day entries and RFC 3339 timestamps otherwise. The end may equal the start.

- [UpdateTodo Flow](update_todo.py)
- [UpdateScheduleEntry Flow](update_schedule_entry.py)

Generate both update graphs from the language package directory.

```sh
dexcli visualize examples/accounts/update_todo.py --language python --python .venv/bin/python --schema-version 2.0 --lint app --json --open=false --out /tmp/basecamp-update-todo-python
dexcli visualize examples/accounts/update_schedule_entry.py --language python --python .venv/bin/python --schema-version 2.0 --lint app --json --open=false --out /tmp/basecamp-update-schedule-entry-python
```
