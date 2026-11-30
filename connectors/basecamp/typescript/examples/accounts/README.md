# Account discovery Flow (TypeScript)

This runnable Flow calls `listAccounts` through the static `basecamp` Dex Web connection. Configure OAuth in the [connector guide](../../../README.md), run `npm run example:worker`, then `npm run example:start`. The result is stored in a declared Attribute.

For local FDG 2.0 generation, link this unreleased package under `node_modules/@superdurable/connector-basecamp`, then run `dexcli visualize examples/accounts/flow.ts --schema-version 2.0 --lint app --json --out /tmp/basecamp-typescript-fdg --open=false` from the TypeScript package directory.

With `dexcli dev` running, `npm run test:integration` exercises the Flow through a real Dex Worker and Client against a local provider fixture. Live Basecamp authorization has not been verified.

## Read an account resource

The same worker registers `BasecampResourceReadTypeScript`. Start this Flow with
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

The account Worker also serves [the resource action Flow](resource-actions.ts). Start `BasecampResourceActionTypeScript` with `operation`, `accountId`, and `resourceId` to change one resource on the named connection. Copy the account ID from `listAccounts` and the resource ID from its list Query. IDs are positive decimal strings.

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
dexcli visualize examples/accounts/resource-actions.ts --language typescript --schema-version 2.0 --lint app --json --open=false --out /tmp/basecamp-actions-typescript
```


## Replace a to-do or schedule entry

The same Worker serves `BasecampUpdateTodoTypeScript` and `BasecampUpdateScheduleEntryTypeScript`. Each accepts the connector's typed operation input and returns the updated resource. Obtain `accountId`, the resource ID, and person IDs from the corresponding list Queries.

For a to-do, supply its content and both full person lists. An empty `assigneeIds` or `completionSubscriberIds` list clears that list. For a schedule entry, omit `participantIds` to preserve participants or supply an empty list to remove them all. Use calendar dates for all-day entries and RFC 3339 timestamps otherwise. The end may equal the start.

- [UpdateTodo Flow](update-todo.ts)
- [UpdateScheduleEntry Flow](update-schedule-entry.ts)

Generate both update graphs from the language package directory.

```sh
dexcli visualize examples/accounts/update-todo.ts --language typescript --schema-version 2.0 --lint app --json --open=false --out /tmp/basecamp-update-todo-typescript
dexcli visualize examples/accounts/update-schedule-entry.ts --language typescript --schema-version 2.0 --lint app --json --open=false --out /tmp/basecamp-update-schedule-entry-typescript
```
