# Cohere connector for Java

Create the [Cohere connection](../README.md#connection) named `cohere`. Each attempt resolves its API key from the project. The manifest supplies a 30-second timeout and a 4 MiB response limit. A retry can incur another provider charge.

| Example Flow | Input | Result |
| --- | --- | --- |
| [chat](examples/io/superdurable/dexconnectors/cohere/ChatFlow.java) | Model, conversation and optional maximum output token count | Response ID, text and finish reason |
| [embed](examples/io/superdurable/dexconnectors/cohere/EmbedFlow.java) | Model, texts and input type | Response ID and ordered float vectors |
| [rerank](examples/io/superdurable/dexconnectors/cohere/RerankFlow.java) | Model, query, documents and optional result count | Document indices and relevance scores |

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. From this directory, run the Go-recorded scenarios and the real Worker tests. Each example checks the request on both sides of a 503 retry.

```sh
./gradlew --include-build ../../../sdkjava test dexDevTest
```

With the project connection configured, start the Worker for all three Flows.

```sh
./gradlew --include-build ../../../sdkjava cohereWorker
```

Generate and lint the FDG 2.0 examples.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/cohere/ChatFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cohere-java-chat
dexcli visualize examples/io/superdurable/dexconnectors/cohere/EmbedFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cohere-java-embed
dexcli visualize examples/io/superdurable/dexconnectors/cohere/RerankFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cohere-java-rerank
```

The single-file analyzer leaves the external Query Step unresolved. The Worker tests exercise its transition to the return Step.
