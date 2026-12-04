# TypeScript DynamoDB item lookup example

The Worker runs `AmazonDynamoDBItemLookupTypeScript` through the static `amazon-dynamodb` connection and stores the item result in an Attribute. From `connectors/amazon/dynamodb/typescript`, run `npm run example:worker` with the project `DEX_PROJECT_*` environment and a running `dexcli dev` service. Run `npm run example:start -- Examples example` to read the table item whose partition key is `pk` with string value `example`. Adapt `start.ts` for a different key name or a composite key. Optional branches are unwired. The integration test runs the same Flow against real Dex and a local provider fixture. Configure the connection with the [connector guide](../../../README.md).

## Scan or exercise a disposable item

The Worker also registers these example Flows. Start a Flow in Dex Web with a unique Flow ID.

| Flow type | Example input |
| --- | --- |
| `DynamoDBItemScanTypeScript` | `{"tableName":"Examples","limit":1}` |
| `DynamoDBTestItemLifecycleTypeScript` | `{"tableName":"Examples","partitionKeyName":"pk","partitionKeyValue":"dex-example-disposable"}` |

Choose a test table with a single string partition key and supply an unused key value for the lifecycle Flow. It replaces the item at that key, sets its `dex_example_status` attribute, and deletes it by the original key. A scan returns one page. Pass a nonempty `lastEvaluatedKey` as the next run's `exclusiveStartKey`. An empty key marks the end.

```sh
npm run build
ln -s ../.. node_modules/@superdurable/connector-amazon-dynamodb
for flow in DynamoDBItemScanTypeScript DynamoDBTestItemLifecycleTypeScript; do
  dexcli visualize examples/item-lookup/lifecycle.ts --flow "$flow" \
    --typescript-compiler node_modules/typescript --schema-version 2.0 --lint app \
    --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 npm run test:integration
```

The integration test runs through Dex with simulated DynamoDB responses, including a 503 retry and a scan resumed with the returned key. Live AWS table operations remain unverified.
