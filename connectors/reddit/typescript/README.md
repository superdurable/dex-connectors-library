# Reddit connector for TypeScript

This package implements all nine read Queries and replays Go-recorded provider scenarios. See the [connector guide](../README.md) for OAuth setup, result fields, and retry behavior. Applications that use `newConnectionWithOperations` must bind all nine operations.

The [runnable examples](examples/post/README.md) use the static `reddit` Dex Web connection. The [topic posts Flow](examples/topic-posts/README.md) combines the listing and search Queries. Script mock pagination with `respond`, as shown in its integration test. From this directory run `npm ci`, then `npm run check`. Live Reddit OAuth and provider API behavior remain unverified.
