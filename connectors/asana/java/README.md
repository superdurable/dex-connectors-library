# Asana task Steps and Trigger for Java

Configure an Asana connection named `asana` in Dex Web using the personal access token setup in the [connector guide](../README.md). Each operation resolves the token for its call. The endpoint defaults to `https://app.asana.com/api/1.0` and the response limit defaults to 4 MiB.

| Example Flow | Input | Result |
| --- | --- | --- |
| [Get a task](examples/io/superdurable/dexconnectors/asana/GetTaskFlow.java) | Decimal task GID | Task details, including workspace, notes and custom fields |
| [List tasks](examples/io/superdurable/dexconnectors/asana/ListTasksFlow.java) | One project or section GID, optional filters and offset | Up to 100 task summaries and an optional continuation offset |
| [Update a task](examples/io/superdurable/dexconnectors/asana/UpdateTaskFlow.java) | Task GID, field replacements or a section GID | Confirmed task and section move status |
| [Create a task](examples/io/superdurable/dexconnectors/asana/CreateTaskFlow.java) | Project or workspace GID, task name and optional task fields | Created task and its GID |
| [Add a comment](examples/io/superdurable/dexconnectors/asana/AddCommentFlow.java) | Task GID and comment text | Created story and its GID |

Pass the offset unchanged with the same filters for the next page. Rate limits, temporary outages and interrupted reads retry under the Step policy. A missing task or project selects `notFound`. A malformed successful query response selects `invalidResponse`.

`updateTask` moves the task first, then sets its fields. A section-only change
reads the task back. A retry repeats absolute changes, so setting a completion
flag or moving to the same section converges even after a lost response.

When either creation operation saves a GID, subsequent attempts read that
task or story back. Without a GID, an ambiguous send can repeat up to the
configured send cap (three by default). Reaching the cap without confirmation
selects `uncertain`.

## Run the examples

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its server address. From this directory, run the Go-recorded scenarios and the local provider tests, then start the Worker with the named connection in your Dex project.

```sh
./gradlew --include-build ../../../sdkjava test dexDevTest
./gradlew --include-build ../../../sdkjava asanaWorker
```

Generate each Flow Definition Graph with Dex CLI.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/asana/GetTaskFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-java-task
dexcli visualize examples/io/superdurable/dexconnectors/asana/ListTasksFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-java-tasks
dexcli visualize examples/io/superdurable/dexconnectors/asana/UpdateTaskFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-java-update
dexcli visualize examples/io/superdurable/dexconnectors/asana/CreateTaskFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-java-create
dexcli visualize examples/io/superdurable/dexconnectors/asana/AddCommentFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-java-comment
```

Dex CLI analyzes each example file in isolation. It reports warnings for the imported Step and input types and may display the completion Step as unreachable. The Worker tests exercise the branch into that Step.

## Watch task changes

The [task change Flow](examples/io/superdurable/dexconnectors/asana/TaskChangedFlow.java) watches the project saved for the `asana-task-watcher` connection and `project-task-changes` binding. On first start it records a baseline. Each subsequent task change starts one Flow with ID `asana-task-change-<event ID>`. The Worker restores its cursor and pending deliveries when it reopens the project. An expired token or a change of project establishes a fresh baseline.

Generate the setup and Flow graphs from this directory. The [generator](examples/task_changed_graphs.py) uses Python 3, Dex CLI and the published Asana Go module. Dex CLI 1.48.0 reads the Flow steps from Java and the released project picker from the Go graph.

```sh
python3 examples/task_changed_graphs.py /tmp/asana-java-task-graphs
dexcli dev -open=false -flow-rendering-dir /tmp/asana-java-task-graphs
```

In Dex Web **Connectors**, open **asana-task-watcher** and authorize it using the personal access token guide. Select **project-task-changes**, choose the workspace and project and save. The picker saves the workspace gid, project gid and project name. Its manual field accepts the non-secret numeric gid in the Asana project's URL. A hosted Worker reads that binding from its pinned project configuration. Supply the hosted `DEX_PROJECT_*` environment and the Dex server address to the Worker. The Java SDK currently supports hosted configuration and does not load a local Dex Web connections file.

```sh
./gradlew --include-build ../../../sdkjava asanaWorker --args=task-changed
```

Use `ProjectTaskChanges.newProjectTaskChangedTrigger` for one binding. For multiple bindings on a connection, pass the named delivery targets to `newProjectTaskTriggerRunner` so all respect the provider's Retry-After. `newTaskChangedTrigger` uses a process-local cursor. Every poll resolves the credential again.

The provider tests replay the Go-recorded events. The Worker integration test runs against a real Dex service with a simulated Asana API and a shared test project store, restarts the Worker, and verifies the completed Flow and saved cursor.
