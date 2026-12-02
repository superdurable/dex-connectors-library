# Upstash Redis TypeScript connector

Install with `npm install @superdurable/connector-upstash-redis@0.2.0`. The package implements all eight [connector operations](../README.md).
Use a read-only REST token for queries or a standard token for writes, following the [connection setup](../README.md).

The [runnable example](examples/key-lookup/README.md) includes typed Flows for all operations. It uses `newSetKeyStep` to replace a string with an optional absolute expiration. List pushes and publications can be repeated within the configured send cap. They select `uncertain` when the cap is reached and acceptance remains unknown.

Custom connections passed to `newConnectionWithOperations` must provide all eight operations. Run `npm run check` for provider conformance. The examples have run through local Dex with recorded provider responses. Live Upstash authorization and provider behavior remain unverified.
