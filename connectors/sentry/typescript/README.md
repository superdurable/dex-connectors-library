# Sentry TypeScript connector

Install `@superdurable/connector-sentry` 0.2.0 with `@superdurable/connectors-sdk` 0.12.0. The package
supports all 30 Sentry operations through generated Step factories on the
named connection. The [connector README](../README.md) describes each
operation and the [example Worker](examples/issue-review/README.md) shows how to register
the Steps and verify them through a local Dex server.

Store the Sentry token in Dex Web Connections as `api_key`. The client
resolves it on every provider attempt and sends it in the Authorization
header. Custom connection builders now bind all generated operations.

Use `exactIntegerJSONCodec` with `UpdateProjectInput` to preserve digest delays beyond JavaScript’s safe integer range.

The suites replay Go-recorded provider requests and outcomes. The integration
tests use a local Dex Worker and Client with an HTTP fixture. Live Sentry
authorization and API behavior remain unverified.
