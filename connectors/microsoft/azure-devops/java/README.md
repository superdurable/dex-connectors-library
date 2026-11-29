# Azure DevOps connector for Java

Configure a Dex project connection named `azure-devops` with your organization URL and a personal access token. The client resolves the token on each attempt. A request defaults to a 15-second timeout and a 1 MiB response limit. See the [connection instructions](../README.md).

| Example | Input | Result |
| --- | --- | --- |
| [`getWorkItem`](examples/io/superdurable/dexconnectors/azuredevops/GetWorkItemFlow.java) | Decimal work item ID | Work item ID, title, state, and type |
| [`listProjects`](examples/io/superdurable/dexconnectors/azuredevops/ListProjectsFlow.java) | Page size and optional offset | Project IDs, names, and states |
| [`queryWorkItems`](examples/io/superdurable/dexconnectors/azuredevops/QueryWorkItemsFlow.java) | Project, WIQL SELECT query, and result limit | Matching work item IDs in provider order |

The examples wire the success branch. Dex retries temporary provider failures. Only a work item lookup maps HTTP 404 to `notFound`.

Start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to the service address, and run the tests from this directory. The tests use a local HTTP provider.

```sh
./gradlew --include-build ../../../../sdkjava build dexDevTest
```

With the project connection configured, start the Worker that registers all three Flows.

```sh
./gradlew --include-build ../../../../sdkjava azureDevOpsWorker
```

Generate and lint the FDG 2.0 graphs.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/azuredevops/GetWorkItemFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/azure-devops-java-get_work_item
dexcli visualize examples/io/superdurable/dexconnectors/azuredevops/ListProjectsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/azure-devops-java-list_projects
dexcli visualize examples/io/superdurable/dexconnectors/azuredevops/QueryWorkItemsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/azure-devops-java-query_work_items
```
