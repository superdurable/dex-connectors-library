# Microsoft Advertising connector for TypeScript

Supports all 20 Campaign Management operations across campaigns, ad groups, keywords, and responsive search ads. The connector preserves positive signed 64-bit IDs as decimal strings. The Go-recorded conformance suite verifies provider requests, responses, retry decisions, and creation checkpoints. Use the [connection guide](../README.md) to configure OAuth and run the [Dex examples](examples/campaign-discovery/README.md) with the static `microsoft-advertising` connection.

When upgrading to v0.2.0, supply all 20 operations to `newConnectionWithOperations`. The client-backed `newConnection` factory registers them automatically.
