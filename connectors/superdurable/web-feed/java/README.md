# Web Feeds for Java

`WebFeedClient` exposes typed Queries for `readFeed`, `discoverFeeds`, `readSitemap`, `readPageMetadata` and `readPage`. Bind an operation to its matching factory in `WebFeedSteps`. Complete-document reads apply `maxDocumentBytes`. Discovery and metadata read a prefix of at most `maxPageBytes` and report truncation. All reads use HTTPS and check resolved addresses before connecting. The connection requires no credentials.

The [runnable Flow](examples/io/superdurable/dexconnectors/webfeed/ReadFeedFlow.java) reads entries from the feed URL supplied at startup. The [Worker](examples/io/superdurable/dexconnectors/webfeed/WebFeedWorker.java) loads the static `web-feed-public` connection from a hosted Dex project. Create that Web Feeds connection in Dex Web and use the [Java SDK's hosted project environment](../../../../sdkjava/README.md). Start the Worker from this directory.

```sh
./gradlew --include-build ../../../../sdkjava webFeedWorker
```

Start `JavaReadPublicFeed` with `{"url":"https://go.dev/blog/feed.atom","limit":2}`. The Flow returns a typed `Feed` on the `read` branch.

Build the JAR and run the Go-recorded HTTP scenarios with the Java connector SDK in the same checkout. With a running `dexcli dev -open=false`, the integration test exercises a 503 retry through a real Dex Worker and Client.

```sh
./gradlew --include-build ../../../../sdkjava build
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 ./gradlew --include-build ../../../../sdkjava dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/webfeed/ReadFeedFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/web-feed-java
```

The Java visualizer validates the graph and emits warnings for the imported SDK Query Step and its branch to the completion Step. The integration test executes that transition.
