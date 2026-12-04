# MongoDB connector for Python

Use `findDocuments` to read matching documents or `aggregateDocuments` to run a read-only pipeline through PyMongo’s asynchronous driver. Both return canonical Extended JSON and preserve the prefix that fits the configured document and byte limits.

The [runnable examples](examples/document_discovery/README.md) use the static `mongodb` connection. The [connector guide](../README.md) covers setup and permitted stages.

Applications constructing a connection with `new_connection_with_operations` supply both `find_documents` and `aggregate_documents` in v0.2.0. The generated mock binds both queries.
