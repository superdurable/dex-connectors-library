# Todoist for Java

The Java package supports `getTask`, `listTasks`, and `deleteTask`. Each Step resolves the personal API token from the named `todoist` connection at the start of its attempt. Configure the connection using the [Todoist guide](../README.md).

The [Worker](examples/io/superdurable/dexconnectors/todoist/TodoistWorker.java) registers three runnable Flows.

- [JavaTodoistGetTask](examples/io/superdurable/dexconnectors/todoist/GetTaskFlow.java) reads one task by its opaque `taskId`.
- [JavaTodoistListTasks](examples/io/superdurable/dexconnectors/todoist/ListTasksFlow.java) accepts optional `projectId`, `cursor`, and `limit` fields. Pass a page's `nextCursor` as the next input's `cursor` while retaining the filters.
- [JavaTodoistDeleteTask](examples/io/superdurable/dexconnectors/todoist/DeleteTaskFlow.java) deletes a task and its subtasks by immutable ID. The example wires the `deleted` branch. An application can also handle `alreadyAbsent`.

From this directory, with a configured project and local Dex server, run the Worker or verify the examples with:

```sh
./gradlew --include-build ../../../../sdkjava todoistWorker
./gradlew --include-build ../../../../sdkjava check dexDevTest
for flow in GetTaskFlow ListTasksFlow DeleteTaskFlow; do
  dexcli visualize "examples/io/superdurable/dexconnectors/todoist/$flow.java" --language java --schema-version 2.0 --lint app --json --open=false --out "/tmp/todoist-java-$flow"
done
```

The Worker defaults to `127.0.0.1:8801`. Set `DEX_FLOW_SERVICE_ADDRESS` to use another Dex address. The integration tests use a loopback HTTP provider and a real Dex Worker.
