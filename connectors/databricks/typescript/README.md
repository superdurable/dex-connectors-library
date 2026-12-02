# Databricks TypeScript connector

Install with `npm install @superdurable/connector-databricks@0.2.0`. The package implements all nine [Databricks job and run operations](../README.md). Use the workspace HTTPS root and a token with Jobs API access. [Databricks connection setup](../README.md#connect)

The [example Worker](examples/job-run-inspection/README.md) uses the static connection name `databricks`. `runJob` uses the stable Dex call ID as Databricks' idempotency token. `createJob` records each possible send and checks a saved provider ID before considering another write. It selects `uncertain` when creation cannot be confirmed after the send cap.

Custom connections passed to `newConnectionWithOperations` must provide all nine operations. Run `npm run check` for Go-recorded provider conformance. The example integration tests run against real Dex with recorded responses. Live Databricks authorization and provider behavior remain unverified.
