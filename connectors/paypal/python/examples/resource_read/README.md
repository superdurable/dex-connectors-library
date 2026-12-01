# PayPal Python examples

Run `uv run python -m examples.resource_read.worker` in the Python package with your Dex project and its named `paypal` connection.

## Payouts

The Worker registers these Flows under the `paypal` connection. Start one with a unique Flow ID in Dex Web. To try the write examples, configure this test project's connection for the PayPal sandbox using the [connector configuration guide](../../README.md#authentication-and-configuration).

| Flow type | Example input |
| --- | --- |
| `PayPalGetPayoutBatchPython` | `{"batchId":"<sandbox-batch-id>","page":2}` |
| `PayPalGetPayoutItemPython` | `{"itemId":"<sandbox-item-id>"}` |
| `PayPalCreatePayoutBatchPython` | `{"emailSubject":"Test payout","items":[{"recipient_type":"EMAIL","receiver":"<sandbox-recipient>","amount":{"currency":"USD","value":"1.00"}}]}` |
| `PayPalCancelPayoutItemPython` | `{"itemId":"<unclaimed-sandbox-item-id>"}` |

The created batch ID can be used for lookup. A batch page returns item IDs that can be passed to the item lookup. The cancellation example takes the ID of an unclaimed item.

```sh
for action in GetPayoutBatch GetPayoutItem CreatePayoutBatch CancelPayoutItem; do
  flow="PayPal${action}Python"
  dexcli visualize examples/resource_read/management.py --flow "$flow" --python .venv/bin/python \
    --schema-version 2.0 --lint app --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run pytest examples/resource_read/integration_test.py
```

The integration tests use synthetic provider responses. A real Dex Worker retries batch creation after HTTP 503 with the same sender batch ID, then exercises the read and cancellation Flows. Live PayPal operations remain unverified.
