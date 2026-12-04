# Google BigQuery connector for TypeScript

Use typed Step factories for all seven BigQuery Queries, including dataset and table metadata, bounded table rows, and read query jobs. See the [connector guide](../README.md) for OAuth setup, paging, and the required query billing ceiling. Applications supplying custom operations through `newConnectionWithOperations` must bind all seven.

Supply `maximumBytesBilled` as a positive JavaScript safe integer. Provider cells encoded as decimal strings keep their exact text. JSON numeric values use JavaScript number precision.

The [runnable examples](examples/datasets/README.md) use the static `google-bigquery` Dex Web connection. Run `npm ci` and then `npm run check` from this directory. Tests replay Go-recorded provider scenarios. Live Google OAuth and BigQuery API calls remain unverified.
