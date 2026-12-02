# Braze TypeScript connector

Install with `npm install @superdurable/connector-braze@0.2.0`. The package implements all eight [Braze operations](../README.md), including profile reads and writes, marketing identity lists, and targeted campaign and Canvas sends. Configure the regional REST endpoint and an API key with the permissions for the operations you use. [Braze connection setup](../README.md)

The [example Worker](examples/profile-inspection/README.md) uses the static connection name `braze`. Profile updates submit only supplied absolute attributes. Each send targets one existing user and uses the configured send cap. An unconfirmed outcome at the cap selects `uncertain`.

Custom connections passed to `newConnectionWithOperations` must provide all eight operations. Run `npm run check` for Go-recorded provider conformance. The example integration tests run against real Dex with recorded responses. Live Braze authorization and provider behavior remain unverified.
