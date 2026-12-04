# Todoist for Java

The Java package supports all seven Todoist operations. Each Step resolves the personal API token from the named `todoist` connection at the start of its attempt. Configure the connection using the [Todoist guide](../README.md).

The [Worker](examples/io/superdurable/dexconnectors/todoist/TodoistWorker.java) registers seven runnable Flows.

- [JavaTodoistGetTask](examples/io/superdurable/dexconnectors/todoist/GetTaskFlow.java) reads one task by its opaque `taskId`.
- [JavaTodoistListTasks](examples/io/superdurable/dexconnectors/todoist/ListTasksFlow.java) accepts optional `projectId`, `cursor`, and `limit` fields. Pass a page's `nextCursor` as the next input's `cursor` while retaining the filters.
- [JavaTodoistDeleteTask](examples/io/superdurable/dexconnectors/todoist/DeleteTaskFlow.java) deletes a task and its subtasks by immutable ID. The example wires the `deleted` branch. An application can also handle `alreadyAbsent`.
- [JavaTodoistCreateTask](examples/io/superdurable/dexconnectors/todoist/CreateTaskFlow.java) creates a task with a required title in `content` and optional `description` and `projectId`. Each attempt reuses the request ID. Once an accepted task ID is saved, retries read the task by ID.
- [JavaTodoistUpdateTaskContent](examples/io/superdurable/dexconnectors/todoist/UpdateTaskContentFlow.java) replaces the supplied fields. An omitted field retains its value. An empty description clears it. An ambiguous successful response triggers a read-back.
- [JavaTodoistCloseTask](examples/io/superdurable/dexconnectors/todoist/CloseTaskFlow.java) closes a task by ID. Retries reuse the same Sync command UUID so they cannot advance a recurring task twice.
- [JavaTodoistReopenTask](examples/io/superdurable/dexconnectors/todoist/ReopenTaskFlow.java) restores a completed task by ID. An ambiguous response retries the same operation.

From this directory, with a configured project and local Dex server, run the Worker or verify the examples with:

```sh
./gradlew --include-build ../../../../sdkjava todoistWorker
./gradlew --include-build ../../../../sdkjava check dexDevTest
for flow in GetTaskFlow ListTasksFlow CreateTaskFlow UpdateTaskContentFlow CloseTaskFlow ReopenTaskFlow DeleteTaskFlow; do
  dexcli visualize "examples/io/superdurable/dexconnectors/todoist/$flow.java" --language java --schema-version 2.0 --lint app --json --open=false --out "/tmp/todoist-java-$flow"
done
```

The Worker defaults to `127.0.0.1:8801`. Set `DEX_FLOW_SERVICE_ADDRESS` to use another Dex address. The integration tests use a loopback HTTP provider and a real Dex Worker.
