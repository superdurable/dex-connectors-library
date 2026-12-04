# Asana tasks and project events for Rust

Configure an Asana connection named `asana` in Dex Web using the personal access token setup in the [connector guide](../README.md). Each operation resolves the token for its call. The endpoint defaults to `https://app.asana.com/api/1.0` and the response limit defaults to 4 MiB.

| Example Flow | Input | Result |
| --- | --- | --- |
| [Get a task](examples/get_task.rs) | Decimal task GID | Task details, including workspace, notes and custom fields |
| [List tasks](examples/list_tasks.rs) | One project or section GID, optional filters and offset | Up to 100 task summaries and an optional continuation offset |
| [Update a task](examples/update_task.rs) | Task GID, field replacements or a section GID | Confirmed task and section move status |
| [Create a task](examples/create_task.rs) | Project or workspace GID, task name and optional task fields | Created task and its GID |
| [Add a comment](examples/add_comment.rs) | Task GID and comment text | Created story and its GID |
| [Watch task changes](examples/task_changed.rs) | Event from the selected project | Task, action, changed field, parent and user as supplied by Asana |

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
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_task
```

Generate each Flow Definition Graph with Dex CLI.

```sh
dexcli visualize examples/get_task.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-rust-task
dexcli visualize examples/list_tasks.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-rust-tasks
dexcli visualize examples/update_task.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-rust-update
dexcli visualize examples/create_task.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-rust-create
dexcli visualize examples/add_comment.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-rust-comment
```

Dex CLI analyzes each example file in isolation and reports a warning for the imported Step type. The Worker tests exercise its branch into the completion Step.

## Watch task changes

The [taskChanged Worker](examples/task_changed.rs) starts one Flow per Asana task event in the selected project, including subtasks. Its connection is `asana-task-watcher` and its binding is `project-task-changes`. The first poll saves a baseline. After a restart, the Worker replays pending events and resumes with the project's sync token. If Asana expires the token or you change projects, it records a fresh baseline. Asana cannot replay the gap across that reset.

Generate the two graphs from this directory before starting Dex Web. The Rust graph describes the consuming Flow. Dex CLI 1.48.0 omits Trigger bindings from Rust source graphs, so the [graph generation script](examples/task_changed_graphs.py) also builds the Asana setup graph from the published Go release named in this crate's descriptor. That graph supplies the released project picker. Generation requires Python 3, Go, Dex CLI, and access to the public Go module or its cache.

```sh
python3 examples/task_changed_graphs.py /tmp/asana-task-changed-graphs
dexcli dev -open=false -flow-rendering-dir /tmp/asana-task-changed-graphs
```

In Dex Web **Connectors**, open **asana-task-watcher** and authorize it through the personal access token form. Select **project-task-changes**, choose the workspace and watched project, and save. The picker records the workspace gid, project gid, and project name. The form also accepts the non-secret project gid from the project's Asana URL. Restart the Worker after changing the selection.

Set `DEX_FLOW_SERVICE_ADDRESS` to the dev server address and use the `DEX_CONNECTOR_CONFIG_FILE` path displayed by Dex Web. Run the Worker from this directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --locked --example task_changed
```

For one binding, use `new_project_task_changed_trigger`. Use `new_project_task_trigger_runner` for multiple bindings on the same connection so a 429 pauses requests across them. Local Dex Web and hosted project stores keep the cursor and pending deliveries across Worker restarts. The process-local constructor `new_task_changed_trigger` starts with an empty cursor when constructed. Every poll resolves the connection credential again.

The crate tests compare event IDs and payloads to Go recordings. The Worker example uses a local Asana HTTP fixture and a real Dex service to exercise restart, 412 reseeding, multi-page polling, and Flow completion. Live Asana authorization and event delivery remain unverified.
