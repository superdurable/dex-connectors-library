# Google BigQuery Python examples

The Worker registers seven Flows on the static `google-bigquery` connection. Configure Google OAuth with the [connector guide](../../../README.md). From this package run `uv sync --locked` and `uv run python -m examples.datasets.worker` with a running `dexcli dev` and the project's `DEX_PROJECT_*` environment.

Start a Flow in Dex Web with a unique Flow ID. Replace the sample project, dataset, and table IDs with your own. Use the job ID returned by BigQuery for `GetQueryResults`.

| Flow type | Sample input |
| --- | --- |
| `BigQueryDatasetsListPython` | `{"projectId":"sample-project"}` |
| `BigQueryGetDatasetPython` | `{"projectId":"sample-project","datasetId":"reporting"}` |
| `BigQueryListTablesPython` | `{"projectId":"sample-project","datasetId":"reporting"}` |
| `BigQueryGetTablePython` | `{"projectId":"sample-project","datasetId":"reporting","tableId":"daily"}` |
| `BigQueryListTableRowsPython` | `{"projectId":"sample-project","datasetId":"reporting","tableId":"daily","maxResults":10}` |
| `BigQueryRunReadQueryPython` | `{"projectId":"sample-project","query":"SELECT 1","maximumBytesBilled":1000000}` |
| `BigQueryGetQueryResultsPython` | `{"projectId":"sample-project","jobId":"sample-job","location":"US"}` |

The examples wire the completed query branch. Applications that need to keep waiting on a pending job can handle the `pending` branch and call `getQueryResults` using the returned job ID and location.

Run `dexcli visualize examples/datasets/operations.py --python .venv/bin/python --flow BigQueryListTableRowsPython --lint app --json --open=false --out /tmp/bigquery-row-fdg` for the row listing graph.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running local Dex service and run `uv run pytest examples/datasets/integration_test.py` to exercise the examples with simulated provider responses, including a 503 retry on a result read.
