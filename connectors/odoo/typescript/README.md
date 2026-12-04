# Odoo TypeScript connector

Supports all 16 Odoo operations, including company partner search and listing, reading, creating, updating, and deleting contacts, CRM opportunities, and supported model records. The Go-recorded conformance suite checks provider requests, outputs, branches, and retries. See the [connection guide](../README.md) for the site origin, database, and secret API key. The [runnable Dex Flows](examples/partner-search/README.md) use the static `odoo` connection.

When upgrading to v0.2.0, callers of `newConnectionWithOperations` must supply all 16 operations. Use the client-backed connection factory to register them automatically.

Odoo IDs use signed 64-bit integers. Keep the generated exact-integer codec on Flow steps, output values, and persisted attributes to preserve IDs outside JavaScript's safe integer range. For those IDs, the connector returns a native raw JSON integer token, which `JSON.stringify` writes exactly.
