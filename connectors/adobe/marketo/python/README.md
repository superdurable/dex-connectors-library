# Marketo Python connector

The package implements all 16 Marketo operations for leads, companies, opportunities, and activity metadata. The [connection guide](../README.md) covers API-Only users, Custom services, subscription endpoints, and write behavior.

The [example Worker](examples/lead_inspection/README.md) registers the management Flows using the static `adobe-marketo` connection. Local tests replay Go-recorded requests and outcomes and run the Flows through a real Dex Worker with a provider stand-in. Live Marketo authorization remains unverified.

Custom connections built with `new_connection_with_operations` now supply the complete operation set.
