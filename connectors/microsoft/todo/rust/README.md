# Microsoft To Do for Dex Rust

`dex-connector-microsoft-todo` provides six typed Microsoft Graph Queries and operation-specific Dex Step factories. The client binds renewable delegated OAuth credentials to the selected `microsoft-todo` project connection. [Microsoft To Do setup](../README.md#connection)

| Query | Runnable Flow | Start input |
| --- | --- | --- |
| `listTaskLists` | [list_task_lists](examples/list_task_lists.rs) | none |
| `listTasks` | [list_tasks](examples/list_tasks.rs) | list ID |
| `getTaskList` | [get_task_list](examples/get_task_list.rs) | list ID |
| `getTask` | [get_task](examples/get_task.rs) | list and task IDs |
| `listLinkedResources` | [list_linked_resources](examples/list_linked_resources.rs) | list and task IDs |
| `getLinkedResource` | [get_linked_resource](examples/get_linked_resource.rs) | list, task, and resource IDs |

Start a Worker from this directory with `cargo run --example get_task` or another example from the table. Use `DEX_CONNECTOR_CONFIG_FILE` for a local Dex Web connection or the hosted project's `DEX_PROJECT_*` environment. Set `DEX_FLOW_SERVICE_ADDRESS` when the server differs from `127.0.0.1:8801`. Generate FDG 2.0 with `dexcli visualize examples/get_task.rs --open=false --json --out -`. The Flow form uses the Graph IDs returned by the preceding reads.

Run `cargo test --locked --tests` for Go and OAuth refresh recordings. With a local `dexcli dev -open=false` server, run `cargo test --locked --examples -- --ignored` to verify all six Flows with a simulated Graph 503 followed by the recorded success. To test against the workspace SDK, append `--config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'` to the Cargo command before any `--` separator. Live Microsoft authorization, token refresh, and Graph reads remain unverified.
