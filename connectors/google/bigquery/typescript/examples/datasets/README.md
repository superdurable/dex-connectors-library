# Google BigQuery TypeScript examples

The Worker registers seven Flows on the static `google-bigquery` connection. Configure Google OAuth with the [connector guide](../../../README.md). From this package run `npm ci` and `npm run example:worker` with a running `dexcli dev` and the project's `DEX_PROJECT_*` environment.

Start a Flow in Dex Web with a unique Flow ID. Replace the sample project, dataset, and table IDs with your own. Use the job ID returned by BigQuery for `GetQueryResults`.

| Flow type | Sample input |
| --- | --- |
| `BigQueryDatasetsListTypeScript` | `{"projectId":"sample-project"}` |
| `BigQueryGetDatasetTypeScript` | `{"projectId":"sample-project","datasetId":"reporting"}` |
| `BigQueryListTablesTypeScript` | `{"projectId":"sample-project","datasetId":"reporting"}` |
| `BigQueryGetTableTypeScript` | `{"projectId":"sample-project","datasetId":"reporting","tableId":"daily"}` |
| `BigQueryListTableRowsTypeScript` | `{"projectId":"sample-project","datasetId":"reporting","tableId":"daily","maxResults":10}` |
| `BigQueryRunReadQueryTypeScript` | `{"projectId":"sample-project","query":"SELECT 1","maximumBytesBilled":1000000}` |
| `BigQueryGetQueryResultsTypeScript` | `{"projectId":"sample-project","jobId":"sample-job","location":"US"}` |

The examples wire the completed query branch. Applications that need to keep waiting on a pending job can handle the `pending` branch and call `getQueryResults` using the returned job ID and location.

For TypeScript graph generation, run `npm run build` and link the local package with `ln -sfn ../.. node_modules/@superdurable/connector-google-bigquery`.

Run `dexcli visualize examples/datasets/operations.ts --flow BigQueryListTableRowsTypeScript --lint app --json --open=false --out /tmp/bigquery-row-fdg` for the row listing graph.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running local Dex service and run `npm run test:integration` to exercise the examples with simulated provider responses, including a 503 retry on a result read.
