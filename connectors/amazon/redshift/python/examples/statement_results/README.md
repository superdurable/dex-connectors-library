# Python Redshift statement results example

The Worker runs `AmazonRedshiftStatementResultsPython` through the static `amazon-redshift` connection and stores the result page in an Attribute. From `connectors/amazon/redshift/python`, run `uv run python -m examples.statement_results.worker` with the project `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start the Flow with a unique ID and `GetStatementResultInput(statement_id="d9b6c0c9-0747-4bf4-b142-e8883122f766", next_token="")`. Use your actual statement ID. Optional branches are unwired. `integration_test.py` runs the same Flow against real Dex and a local provider fixture. Configure the connection with the [connector guide](../../../README.md).

## Manage statements

The same Worker registers these Flows under the `amazon-redshift` connection. Start one with a unique Flow ID in Dex Web.

| Flow type | Example input |
| --- | --- |
| `RedshiftExecuteStatementPython` | `{"workgroupName":"example-workgroup","database":"dev","sql":"SELECT 1"}` |
| `RedshiftDescribeStatementPython` | `{"statementId":"<statement-id>"}` |
| `RedshiftListStatementsPython` | `{"maxResults":10,"nextToken":""}` |
| `RedshiftCancelStatementPython` | `{"statementId":"<statement-id>"}` |

Use the workgroup and database from the [connector configuration guide](../../README.md). Submission returns the provider statement ID for status and result lookups. A list returns one page; pass its nonempty `nextToken` to request the next page. To exercise cancellation, use a running statement you started for this purpose.

```sh
for flow in RedshiftExecuteStatementPython RedshiftDescribeStatementPython RedshiftListStatementsPython RedshiftCancelStatementPython; do
  dexcli visualize examples/statement_results/management.py --flow "$flow" --python .venv/bin/python \
    --schema-version 2.0 --lint app --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run pytest examples/statement_results/integration_test.py
```

The integration test uses a real Dex Worker with simulated Redshift Data API responses. It verifies that submission retries reuse the provider token and that cancellation reads back the status when Redshift returns false. Live AWS operations remain unverified.
