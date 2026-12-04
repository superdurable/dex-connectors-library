# MongoDB connector for Java

`MongoDBClient.findDocuments()` and `aggregateDocuments()` bind native MongoDB reads. Use `DocumentSteps.newFindDocumentsStep` or `newAggregateDocumentsStep` to run them in a Dex Flow. The client resolves its secret URI on each attempt. See the [connector guide](../README.md) for permitted stages, bounds and the canonical Extended JSON result shape.

The [Worker](examples/io/superdurable/dexconnectors/mongodb/MongoDBWorker.java) registers the [document lookup](examples/io/superdurable/dexconnectors/mongodb/FindDocumentsFlow.java) and [status count](examples/io/superdurable/dexconnectors/mongodb/AggregateDocumentsFlow.java) on the static connection `mongodb`. Supply the read-only URI through `MONGODB_CONNECTION_URI`, set `MONGODB_DATABASE` and `DEX_FLOW_SERVICE_ADDRESS`, and run `./gradlew mongoDBWorker` from this directory. Start either Flow with a collection name and status. Applications with a loaded Dex project can bind its saved configuration and credential provider with `MongoDBClient.fromProject`.

Generate each Flow definition with the corresponding Java source file.

```sh
for flow in examples/io/superdurable/dexconnectors/mongodb/*Flow.java; do
  dexcli visualize "$flow" --language java --schema-version 2.0 --lint app --open=false --json --out "/tmp/$(basename "$flow" .java)"
done
```

The analyzer reports the external SDK `QueryStep` as unresolved and its completion Step as unreachable. The real Worker tests verify the transition.

Run `./gradlew test` for validation and failure classification. With `MONGODB_CONNECTOR_TEST_URI` set to a disposable MongoDB service, run `./gradlew mongodbTest`. Run `./gradlew dexDevTest` with that service and Dex running to verify both examples. Integration tests seed and remove uniquely named collections in `connector_test`.
