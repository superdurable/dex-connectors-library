# Odoo Python connector

Supports all 16 Odoo operations, including company partner search and listing, reading, creating, updating, and deleting contacts, CRM opportunities, and supported model records. The Go-recorded conformance suite checks provider requests, outputs, branches, and retries. See the [connection guide](../README.md) for the site origin, database, and secret API key. The [runnable Dex Flows](examples/partner_search/README.md) use the static `odoo` connection.

When upgrading to v0.2.0, callers of `new_connection_with_operations` must supply all 16 operations. Use the client-backed connection factory to register them automatically.
