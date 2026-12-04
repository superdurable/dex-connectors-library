# Eventbrite Python connector

Supports all 20 Eventbrite operations, including organization and event queries, event lifecycle changes, attendee and order metadata, and ticket class management. Go recordings verify requests and responses, read-back, retries, and send caps. Use the [connection guide](../README.md) to configure the Private Token and run the [Dex examples](examples/organization_inspection/README.md) through the static `eventbrite` connection.

When upgrading to v0.2.0, supply all 20 operations to `new_connection_with_operations`. The client-backed `new_connection` factory registers them automatically.
