# Constant Contact Python connector

The Python package implements all 17 Go-verified operations for contacts, contact lists, segments, and bulk activities. OAuth authorization requires `contact_data`; the connection refreshes tokens with `offline_access` and the app's Client Secret. See the [connector guide](../README.md) for setup and [contact inspection](examples/contact_inspection/README.md) for a runnable Flow.

Python replays the Go provider recordings in `conformance/connectors/constantcontact/scenarios.json`. The runnable example registers a Flow for each operation.

Custom connections built with `new_connection_with_operations` now supply the full set of operations. Use `new_connection` for the provider client or the connector mock for tests.
