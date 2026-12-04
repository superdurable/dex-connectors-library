# MongoDB connector for TypeScript

Use `findDocuments` to read matching documents or `aggregateDocuments` to run a read-only pipeline through the MongoDB Node.js driver. Both return canonical Extended JSON and preserve the prefix that fits the configured document and byte limits.

The [runnable examples](examples/document-discovery/README.md) use the static `mongodb` connection. The [connector guide](../README.md) covers setup and permitted stages.

In v0.2.0, custom operation bindings passed to `newConnectionWithOperations` implement both `findDocuments()` and `aggregateDocuments()`. The generated mock binds both queries.
