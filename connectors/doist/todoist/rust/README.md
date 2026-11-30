# Todoist for Rust

The Rust package supports `getTask` and `listTasks`. Both resolve the selected account's personal API token at each Step attempt. Follow the [connection guide](../README.md) to configure the `todoist` connection.

The [lookup Worker](examples/get_task.rs) runs `RustTodoistGetTask` with a `taskId`. The [listing Worker](examples/list_tasks.rs) runs `RustTodoistListTasks` with an optional `projectId`, `cursor`, and `limit`. To continue a page, pass its `nextCursor` as `cursor` and preserve the filters. The examples wire the successful branches, `found` and `listed`.

From this directory, with Dex running and the project connection configured, start either Worker with `cargo run --locked --example get_task` or `cargo run --locked --example list_tasks`. Set `DEX_FLOW_SERVICE_ADDRESS` when the local Dex address differs from `127.0.0.1:8801`.

Run the recorded provider scenarios and both Worker retry tests with `cargo test --locked --all-targets` against a local Dex server. Generate each example's graph with:

```sh
dexcli visualize examples/get_task.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/todoist-rust-get
dexcli visualize examples/list_tasks.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/todoist-rust-list
```
