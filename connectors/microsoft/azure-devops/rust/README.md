# Azure DevOps connector for Rust

Configure a Dex project connection named `azure-devops` with your organization URL and a personal access token. The client resolves the token on each attempt. A request defaults to a 15-second timeout and a 1 MiB response limit. See the [connection instructions](../README.md).

| Example | Input | Result |
| --- | --- | --- |
| [`getWorkItem`](examples/get_work_item.rs) | Decimal work item ID | Work item ID, title, state, and type |
| [`listProjects`](examples/list_projects.rs) | Page size and optional offset | Project IDs, names, and states |
| [`queryWorkItems`](examples/query_work_items.rs) | Project, WIQL SELECT query, and result limit | Matching work item IDs in provider order |

The examples wire the success branch. Dex retries temporary provider failures. Only a work item lookup maps HTTP 404 to `notFound`.

Start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to the service address, and run the tests from this directory. The tests use a local HTTP provider.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' test --all-targets --locked
```

With the project connection configured, start the Worker for a selected Flow.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' run --example query_work_items
```

Generate and lint the FDG 2.0 graphs.

```sh
dexcli visualize examples/get_work_item.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/azure-devops-rust-get_work_item
dexcli visualize examples/list_projects.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/azure-devops-rust-list_projects
dexcli visualize examples/query_work_items.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/azure-devops-rust-query_work_items
```
