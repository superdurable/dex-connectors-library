# Bitbucket connector for Python

The SDK supports all 22 Bitbucket operations and the repository event Trigger. Use the [connection guide](../README.md#authentication-and-configuration) to configure a Bitbucket workspace access token. The [resource example Worker](examples/resource_read/README.md) serves the operation Flows through the static `bitbucket` connection.

When upgrading to v0.2.0, pass all 22 operations to `new_connection_with_operations`. The client-backed `new_connection` factory registers them automatically. The Go-recorded replay tests cover request paths, provider decisions, response fields, and bounded sends.

The [repository webhook Worker](examples/repository_event/README.md) verifies Bitbucket deliveries and starts a Flow through a durable Trigger inbox.
