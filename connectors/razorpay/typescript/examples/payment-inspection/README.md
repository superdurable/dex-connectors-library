# Razorpay TypeScript payment inspection

This runnable Flow calls `getPayment` through the static `razorpay` connection and persists the selected payment status. Optional branches are unwired and fail the Flow when selected. Configure `key_id` and `key_secret` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/razorpay/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <payment-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

Build the connector package and make its package import available for strict Flow analysis.

```sh
npm run build
npm install --prefix examples/payment-inspection --no-save --no-package-lock --ignore-scripts .
```

## Payment resource Flows

The same Worker registers the Flows below. Start each with the matching typed input and a unique Flow ID. Use disposable resources in Razorpay Test Mode for live write verification. [Sample inputs and outputs](../../../../../conformance/connectors/razorpay/scenarios.json)

| Flow | Input type |
| --- | --- |
| `RazorpayListPaymentLinksTypeScript` | `ListPaymentLinksInput` |
| `RazorpayGetPaymentLinkTypeScript` | `GetPaymentLinkInput` |
| `RazorpayCreatePaymentLinkTypeScript` | `CreatePaymentLinkInput` |
| `RazorpayCancelPaymentLinkTypeScript` | `CancelPaymentLinkInput` |
| `RazorpayListRefundsTypeScript` | `ListRefundsInput` |
| `RazorpayGetRefundTypeScript` | `GetRefundInput` |
| `RazorpayCreateNormalRefundTypeScript` | `CreateNormalRefundInput` |
| `RazorpayListPaymentsTypeScript` | `ListPaymentsInput` |
| `RazorpayCapturePaymentTypeScript` | `CapturePaymentInput` |
| `RazorpayListOrdersTypeScript` | `ListOrdersInput` |
| `RazorpayGetOrderTypeScript` | `GetOrderInput` |
| `RazorpayCreateOrderTypeScript` | `CreateOrderInput` |

Generate a strict Flow graph from the package directory. Replace the Flow name to check another operation.

```sh
dexcli visualize examples/payment-inspection/operations.ts --flow RazorpayCreateOrderTypeScript --schema-version 2.0 --lint app --json --out /tmp/razorpay-order-fdg --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run `npm run test:integration` from the package directory. The test uses synthetic credentials and Go-recorded responses. It checks both stable retry keys and preserves an order amount greater than JavaScript's safe integer limit.
