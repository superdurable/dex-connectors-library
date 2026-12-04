# Webflow connector for Java

Read site collections, collection schemas, and staged or published CMS items in Dex Flows.
Bind the static `webflow` connection to a Webflow site token with CMS read permission. The client resolves the token before each HTTP attempt. [Connection setup](../README.md#authorization-and-configuration)

| Operation | Step factory | Runnable Flow |
| --- | --- | --- |
| `listCollections` | `WebflowSteps.newListCollectionsStep` | [ListCollections](examples/io/superdurable/dexconnectors/webflow/ListCollectionsFlow.java) |
| `getCollection` | `WebflowSteps.newGetCollectionStep` | [GetCollection](examples/io/superdurable/dexconnectors/webflow/GetCollectionFlow.java) |
| `listCollectionItems` | `WebflowSteps.newListCollectionItemsStep` | [ListCollectionItems](examples/io/superdurable/dexconnectors/webflow/ListCollectionItemsFlow.java) |
| `getCollectionItem` | `WebflowSteps.newGetCollectionItemStep` | [GetCollectionItem](examples/io/superdurable/dexconnectors/webflow/GetCollectionItemFlow.java) |
| `listLiveCollectionItems` | `WebflowSteps.newListLiveCollectionItemsStep` | [ListLiveCollectionItems](examples/io/superdurable/dexconnectors/webflow/ListLiveCollectionItemsFlow.java) |
| `getLiveCollectionItem` | `WebflowSteps.newGetLiveCollectionItemStep` | [GetLiveCollectionItem](examples/io/superdurable/dexconnectors/webflow/GetLiveCollectionItemFlow.java) |

Each CMS ID is 24 hexadecimal characters. Both item lists accept a limit from 0 to 100 and a nonnegative offset. Zero omits the corresponding query parameter.

Lists select `listed`. Single-resource reads select `found`. HTTP 404 selects `providerRejected` for item lists and `notFound` for the other reads. The connector retries HTTP 408, 409, 429, 5xx and interrupted requests within the Step retry policy. Successful outputs contain the provider document in `data`.

## Run an example

Start Dex with `dexcli dev -open=false` and load the project environment for the Worker. If using a custom Dex address, set `DEX_FLOW_SERVICE_ADDRESS`.

From this directory, run `./gradlew --include-build ../../../sdkjava webflowWorker`. The Worker registers all six Flows. Start `JavaWebflowListCollections` with a site ID. [Worker entrypoint](examples/io/superdurable/dexconnectors/webflow/WebflowWorker.java)

Run `./gradlew --include-build ../../../sdkjava build dexDevTest` to replay the Go scenarios and exercise each Flow against a local HTTP server that returns a 503 before succeeding.

Generate a strict FDG 2.0 graph with `dexcli visualize examples/io/superdurable/dexconnectors/webflow/ListCollectionsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/webflow-java-collections`.

The CLI writes valid FDG 2.0 graphs for all six examples. It reports `step_type_unresolved` for the SDK Query Step and `unreachable_step` for its completion target. The Worker tests exercise both Steps in each Flow.
