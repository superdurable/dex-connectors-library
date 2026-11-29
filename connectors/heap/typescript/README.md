# Heap TypeScript connector

Use `setUserProperties` or `setAccountProperties` to overwrite selected properties, and `trackEvent` to record a custom event. The event carries the same Heap idempotency key across Dex retries. Each operation returns an acceptance result.

In Dex Web Connections, enter the non-secret numeric environment `appId` from [Heap Projects](https://heapanalytics.com). Leave `baseUrl` blank for US or use `https://c.eu.heap-api.com` for EU. See the [connection guide](../README.md) and [runnable example](examples/user-properties/README.md). Live Heap acceptance remains unverified.
