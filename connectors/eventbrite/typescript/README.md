# Eventbrite TypeScript connector

Supports all 20 Eventbrite operations, including organization and event queries, event lifecycle changes, attendee and order metadata, and ticket class management. Go recordings verify requests and responses, read-back, retries, and send caps. Use the [connection guide](../README.md) to configure the Private Token and run the [Dex examples](examples/organization-inspection/README.md) through the static `eventbrite` connection.

When upgrading to v0.2.0, supply all 20 operations to `newConnectionWithOperations`. The client-backed `newConnection` factory registers them automatically.

The generated exact-integer codec preserves provider pagination and ticket quantities across Dex Steps, result output, and persisted values. Integers outside JavaScript's safe range use native raw JSON integer tokens, which `JSON.stringify` writes exactly.
