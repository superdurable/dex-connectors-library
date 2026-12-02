# Iterable TypeScript connector

This package implements all seven [Iterable operations](../README.md). The user queries return email and user ID. Profile writes, list membership changes, and event tracking return acceptance. Event tracking reuses the same provider event ID on each retry.

In 0.2.0, custom connection bindings must supply the six added operations. The standard connection factories supply them automatically.

Create a secret Server-side API key under **Integrations > API Keys** in the Iterable project. Save it as `api_key` in Dex Web Connections. Leave `baseUrl` blank for a US project or use `https://api.eu.iterable.com/api` for an EU project. See the [connection guide](../README.md) and [runnable example](examples/user-inspection/README.md). Live provider authorization remains unverified.
