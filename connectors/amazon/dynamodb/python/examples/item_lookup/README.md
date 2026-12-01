# Python DynamoDB item lookup example

The Worker runs `AmazonDynamoDBItemLookupPython` through the static `amazon-dynamodb` connection and stores the item result in an Attribute. From `connectors/amazon/dynamodb/python`, run `uv run python -m examples.item_lookup.worker` with the project `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start the Flow with a unique ID and `GetItemInput(table_name="Examples", key={"pk": {"S": "example"}}, consistent_read=False)`. Optional branches are unwired. `integration_test.py` runs the same Flow against real Dex and a local provider fixture. Configure the connection with the [connector guide](../../../README.md).

## Scan or exercise a disposable item

The Worker also registers these example Flows. Start a Flow in Dex Web with a unique Flow ID.

| Flow type | Example input |
| --- | --- |
| `DynamoDBItemScanPython` | `{"tableName":"Examples","limit":1}` |
| `DynamoDBTestItemLifecyclePython` | `{"tableName":"Examples","partitionKeyName":"pk","partitionKeyValue":"dex-example-disposable"}` |

Choose a test table with a single string partition key and supply an unused key value for the lifecycle Flow. It replaces the item at that key, sets its `dex_example_status` attribute, and deletes it by the original key. A scan returns one page. Pass a nonempty `lastEvaluatedKey` as the next run's `exclusiveStartKey`. An empty key marks the end.

```sh
for flow in DynamoDBItemScanPython DynamoDBTestItemLifecyclePython; do
  dexcli visualize examples/item_lookup/lifecycle.py --flow "$flow" --python .venv/bin/python \
    --schema-version 2.0 --lint app --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run pytest examples/item_lookup/integration_test.py
```

The integration test runs through Dex with simulated DynamoDB responses, including a 503 retry and a scan resumed with the returned key. Live AWS table operations remain unverified.
