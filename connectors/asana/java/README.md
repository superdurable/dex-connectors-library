# Asana task queries for Java

Configure an Asana connection named `asana` in Dex Web using the personal access token setup in the [connector guide](../README.md). Each query resolves the token for its call. The endpoint defaults to `https://app.asana.com/api/1.0` and the response limit defaults to 4 MiB.

| Example Flow | Input | Result |
| --- | --- | --- |
| [Get a task](examples/io/superdurable/dexconnectors/asana/GetTaskFlow.java) | Decimal task GID | Task details, including workspace, notes and custom fields |
| [List tasks](examples/io/superdurable/dexconnectors/asana/ListTasksFlow.java) | One project or section GID, optional filters and offset | Up to 100 task summaries and an optional continuation offset |

Pass the offset unchanged with the same filters for the next page. Rate limits, temporary outages and interrupted reads retry under the Step policy. A missing task or project selects `notFound`. A malformed successful response selects `invalidResponse`.

## Run the examples

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its server address. From this directory, run the Go-recorded query scenarios and the local provider tests, then start the Worker with the named connection in your Dex project.

```sh
./gradlew --include-build ../../../sdkjava test dexDevTest
./gradlew --include-build ../../../sdkjava asanaWorker
```

Generate each Flow Definition Graph with Dex CLI.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/asana/GetTaskFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-java-task
dexcli visualize examples/io/superdurable/dexconnectors/asana/ListTasksFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/asana-java-tasks
```
