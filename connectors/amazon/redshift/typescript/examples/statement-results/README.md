# TypeScript Redshift statement results example

The Worker runs `AmazonRedshiftStatementResultsTypeScript` through the static `amazon-redshift` connection and stores the result page in an Attribute. From `connectors/amazon/redshift/typescript`, run `npm run example:worker` with the project `DEX_PROJECT_*` environment and a running `dexcli dev` service. Run `npm run example:start -- <statement-uuid> [next-token]`; omit the token for the first page, then pass each returned `nextToken` to fetch another page. Optional branches are unwired. The integration test runs the same Flow against real Dex and a local provider fixture. Configure the connection with the [connector guide](../../../README.md).

## Manage statements

The same Worker registers these Flows under the `amazon-redshift` connection. Start one with a unique Flow ID in Dex Web.

| Flow type | Example input |
| --- | --- |
| `RedshiftExecuteStatementTypeScript` | `{"workgroupName":"example-workgroup","database":"dev","sql":"SELECT 1"}` |
| `RedshiftDescribeStatementTypeScript` | `{"statementId":"<statement-id>"}` |
| `RedshiftListStatementsTypeScript` | `{"maxResults":10,"nextToken":""}` |
| `RedshiftCancelStatementTypeScript` | `{"statementId":"<statement-id>"}` |

Use the workgroup and database from the [connector configuration guide](../../README.md). Submission returns the provider statement ID for status and result lookups. A list returns one page; pass its nonempty `nextToken` to request the next page. To exercise cancellation, use a running statement you started for this purpose.

```sh
npm run build
ln -s ../.. node_modules/@superdurable/connector-amazon-redshift
for flow in RedshiftExecuteStatementTypeScript RedshiftDescribeStatementTypeScript RedshiftListStatementsTypeScript RedshiftCancelStatementTypeScript; do
  dexcli visualize examples/statement-results/management.ts --flow "$flow" \
    --typescript-compiler node_modules/typescript --schema-version 2.0 --lint app \
    --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 npm run test:integration
```

The integration test uses a real Dex Worker with simulated Redshift Data API responses. It verifies that submission retries reuse the provider token and that cancellation reads back the status when Redshift returns false. Live AWS operations remain unverified.
