# Microsoft To Do for Dex Java

`io.superdurable:dex-connector-microsoft-todo:0.1.0` provides six read-only Microsoft Graph Queries and their typed Dex Step factories in `TodoSteps`. A named project connection resolves and refreshes delegated OAuth credentials. [Microsoft To Do setup](../README.md#connection)

The Worker registers these flows with the static `microsoft-todo` connection. Use the IDs returned by the preceding reads.

| Query | Flow source | Start input |
| --- | --- | --- |
| `listTaskLists` | [ListTaskListsFlow](examples/io/superdurable/dexconnectors/microsofttodo/ListTaskListsFlow.java) | none |
| `listTasks` | [ListTasksFlow](examples/io/superdurable/dexconnectors/microsofttodo/ListTasksFlow.java) | list ID |
| `getTaskList` | [GetTaskListFlow](examples/io/superdurable/dexconnectors/microsofttodo/GetTaskListFlow.java) | list ID |
| `getTask` | [GetTaskFlow](examples/io/superdurable/dexconnectors/microsofttodo/GetTaskFlow.java) | list and task IDs |
| `listLinkedResources` | [ListLinkedResourcesFlow](examples/io/superdurable/dexconnectors/microsofttodo/ListLinkedResourcesFlow.java) | list and task IDs |
| `getLinkedResource` | [GetLinkedResourceFlow](examples/io/superdurable/dexconnectors/microsofttodo/GetLinkedResourceFlow.java) | list, task, and resource IDs |

Start the Worker with `./gradlew todoWorker` using the hosted project's `DEX_PROJECT_*` configuration. Set `DEX_FLOW_SERVICE_ADDRESS` when the server differs from `127.0.0.1:8801`. Generate any example's FDG 2.0 from this directory with `dexcli visualize examples/io/superdurable/dexconnectors/microsofttodo/GetTaskFlow.java --open=false --json --out -`.

Run `./gradlew --include-build ../../../../sdkjava test` for the Go recordings and the manifest OAuth refresh cases. With a local `dexcli dev -open=false` server, run `./gradlew --include-build ../../../../sdkjava dexDevTest` to verify all six Flows with a simulated Graph 503 followed by the recorded success. Live Microsoft authorization, token refresh, and Graph reads remain unverified.
