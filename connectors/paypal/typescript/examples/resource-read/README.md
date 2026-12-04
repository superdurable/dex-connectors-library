# Read a PayPal order

`ResourceReadFlow` uses the static `paypal` connection. Its provider call runs in the generated getOrder Query Step. A missing order selects the unwired optional `notFound` branch and fails the Flow.

Start `dexcli dev`, set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC address, and create a `paypal` connection in Dex Web Connections using the authorization guide. Set `DEX_CONNECTOR_CONFIG_FILE` to the mode-0600 local Connections file. From `connectors/paypal/typescript`, run `npm run example:resource-read`. In another terminal, run `npm run example:resource-read:start -- examples/resource-read/input.example.json`. The starter prints the safe order summary; credentials never enter Flow input.

Run the real Worker and Client integration test against a local PayPal stand-in with `DEX_FLOW_SERVICE_ADDRESS=<dev-address> npm run test:integration`.

Generate and lint strict FDG 2.0 from this package directory:

```sh
npm run build
npm install --prefix examples/resource-read --no-save --no-package-lock --ignore-scripts .
dexcli visualize examples/resource-read/flow/workflow.ts --language typescript --schema-version 2.0 --lint app --json --out - --open=false
```

## Payouts

The Worker registers these Flows under the `paypal` connection. Start one with a unique Flow ID in Dex Web. To try the write examples, configure this test project's connection for the PayPal sandbox using the [connector configuration guide](../../README.md#authentication-and-configuration).

| Flow type | Example input |
| --- | --- |
| `PayPalGetPayoutBatchTypeScript` | `{"batchId":"<sandbox-batch-id>","page":2}` |
| `PayPalGetPayoutItemTypeScript` | `{"itemId":"<sandbox-item-id>"}` |
| `PayPalCreatePayoutBatchTypeScript` | `{"emailSubject":"Test payout","items":[{"recipient_type":"EMAIL","receiver":"<sandbox-recipient>","amount":{"currency":"USD","value":"1.00"}}]}` |
| `PayPalCancelPayoutItemTypeScript` | `{"itemId":"<unclaimed-sandbox-item-id>"}` |

The created batch ID can be used for lookup. A batch page returns item IDs that can be passed to the item lookup. The cancellation example takes the ID of an unclaimed item.

```sh
npm run build
ln -s ../.. node_modules/@superdurable/connector-paypal
for action in GetPayoutBatch GetPayoutItem CreatePayoutBatch CancelPayoutItem; do
  flow="PayPal${action}TypeScript"
  dexcli visualize examples/resource-read/flow/management.ts --flow "$flow" \
    --typescript-compiler node_modules/typescript --schema-version 2.0 --lint app \
    --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 npm run test:integration
```

The integration tests use synthetic provider responses. A real Dex Worker retries batch creation after HTTP 503 with the same sender batch ID, then exercises the read and cancellation Flows. Live PayPal operations remain unverified.
