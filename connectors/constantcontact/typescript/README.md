# Constant Contact TypeScript connector

The TypeScript package implements all 17 Go-verified operations for contacts, contact lists, segments, and bulk activities. OAuth authorization requires `contact_data`; the connection refreshes tokens with `offline_access` and the app's Client Secret. See the [connector guide](../README.md) for setup and [contact inspection](examples/contact-inspection/README.md) for a runnable Flow.

TypeScript replays the Go provider recordings in `conformance/connectors/constantcontact/scenarios.json`. The runnable example registers a Flow for each operation.

Custom connections built with `newConnectionWithOperations` now supply the full `Operations` contract. Use `newConnection` for the provider client or the connector mock for tests.
