# Bitbucket TypeScript connector

The SDK supports all 22 Bitbucket operations and the repository event Trigger. Use the [connection guide](../README.md#authentication-and-configuration) to configure a Bitbucket workspace access token. The [resource example Worker](examples/resource-read/README.md) serves the operation Flows through the static `bitbucket-resource-read` connection.

When upgrading to v0.2.0, pass all 22 operations to `newConnectionWithOperations`. The client-backed `newConnection` factory registers them automatically. The Go-recorded replay tests cover request paths, provider decisions, response fields, and bounded sends.

The [repository webhook Worker](examples/repository-event/README.md) verifies Bitbucket deliveries and starts a Flow through a durable Trigger inbox. Use `repositoryEventCodec` for Step inputs, Attributes, and Flow results that contain Bitbucket events. It preserves the decimal digits of issue, pull request, and comment IDs beyond JavaScript’s safe integer range.

Use `exactIntegerJSONCodec` for Flows and persisted data that contain operation pull request IDs, comment IDs, or pagination values. For numbers outside the safe JavaScript integer range, it preserves the original decimal integer as native raw JSON.
