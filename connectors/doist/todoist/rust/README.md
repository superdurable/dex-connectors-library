# Todoist for Rust

The Rust package supports `createTask`, `getTask`, `listTasks`, `updateTaskContent`, `deleteTask`, `closeTask`, and `reopenTask`. Each resolves the selected account's personal API token at each Step attempt. Follow the [connection guide](../README.md) to configure the `todoist` connection.

The [lookup Worker](examples/get_task.rs) runs `RustTodoistGetTask` with a `taskId`. The [listing Worker](examples/list_tasks.rs) runs `RustTodoistListTasks` with an optional `projectId`, `cursor`, and `limit`. To continue a page, pass its `nextCursor` as `cursor` and preserve the filters. The examples wire the successful branches, `found` and `listed`.

The [update Worker](examples/update_task_content.rs) replaces the supplied title or description. An empty description clears it. When an accepted update returns an unusable response, the Step reads the task back before deciding whether to retry. The [delete Worker](examples/delete_task.rs) deletes the specified task and its subtasks. The Steps expose separate branches for a confirmed deletion and an already absent task.

The [close Worker](examples/close_task.rs) completes a task with a Todoist Sync command. A retry reuses the original command UUID so a recurring task advances only once. The [reopen Worker](examples/reopen_task.rs) restores a completed task by ID. An ambiguous response retries the same operation. Run the Workers with `cargo run --locked --example close_task` or `cargo run --locked --example reopen_task`.

The [create Worker](examples/create_task.rs) runs `RustTodoistCreateTask` with a required `content` title and optional `description` and `projectId`. Run it with `cargo run --locked --example create_task`. A create attempt uses a stable request ID. Once Todoist returns a task ID, the Step saves it so a retry can confirm the task by reading it.

From this directory, with Dex running and the project connection configured, start a query Worker with `cargo run --locked --example get_task` or `cargo run --locked --example list_tasks`. Start a mutation Worker with `cargo run --locked --example update_task_content` or `cargo run --locked --example delete_task`. Set `DEX_FLOW_SERVICE_ADDRESS` when the local Dex address differs from `127.0.0.1:8801`.

Run the recorded provider scenarios and the Worker retry tests with `cargo test --locked --all-targets` against a local Dex server. Generate each example's graph with:

```sh
dexcli visualize examples/get_task.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/todoist-rust-get
dexcli visualize examples/list_tasks.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/todoist-rust-list
dexcli visualize examples/delete_task.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/todoist-rust-delete
dexcli visualize examples/update_task_content.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/todoist-rust-update
dexcli visualize examples/close_task.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/todoist-rust-close
dexcli visualize examples/reopen_task.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/todoist-rust-reopen
dexcli visualize examples/create_task.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/todoist-rust-create
```
