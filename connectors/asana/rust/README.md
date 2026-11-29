# Asana task Steps for Rust

Configure an Asana connection named `asana` in Dex Web using the personal access token setup in the [connector guide](../README.md). Each operation resolves the token for its call. The endpoint defaults to `https://app.asana.com/api/1.0` and the response limit defaults to 4 MiB.

| Example Flow | Input | Result |
| --- | --- | --- |
| [Get a task](examples/get_task.rs) | Decimal task GID | Task details, including workspace, notes and custom fields |
| [List tasks](examples/list_tasks.rs) | One project or section GID, optional filters and offset | Up to 100 task summaries and an optional continuation offset |
| [Update a task](examples/update_task.rs) | Task GID, field replacements or a section GID | Confirmed task and section move status |
| [Create a task](examples/create_task.rs) | Project or workspace GID, task name and optional task fields | Created task and its GID |
| [Add a comment](examples/add_comment.rs) | Task GID and comment text | Created story and its GID |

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
