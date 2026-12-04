# Teamwork.com TypeScript connector

Install with `npm install @superdurable/connector-teamwork@0.2.0`. The package implements all nine [Teamwork.com operations](../README.md). Use the site HTTPS root and an API token with permissions for the operations you run. [Teamwork.com connection setup](../README.md#connect)

The [example Worker](examples/task-inspection/README.md) uses the static connection name `teamwork`. Task and project creation use a cap on possible sends. When Teamwork does not confirm creation within the cap, the operation selects `uncertain`. Rename operations replace the exact name, and task deletion treats a definite HTTP 404 as already absent.

Custom connections passed to `newConnectionWithOperations` must provide all nine operations. Run `npm run check` for Go-recorded provider conformance. The example integration tests run against real Dex with recorded responses. Live Teamwork.com authorization and provider behavior remain unverified.
