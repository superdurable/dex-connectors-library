# Razorpay Python payment inspection

This runnable Flow calls `getPayment` through the static `razorpay` connection, persists the selected payment status, and completes. Optional branches are unwired and fail the Flow when selected. Configure `key_id` and `key_secret` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/razorpay/python`, run `uv run python -m examples.payment_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `RazorpayPaymentInspectionPython` with a unique Flow ID and input `{"paymentId":"pay_DG4ZdRK8ZnXC3k"}`. Replace the sample payment ID with one returned by Razorpay.

## Payment resource Flows

The same Worker registers the Flows below. Start each with the matching typed input and a unique Flow ID. Use disposable resources in Razorpay Test Mode for live write verification. [Sample inputs and outputs](../../../../../conformance/connectors/razorpay/scenarios.json)

| Flow | Input type |
| --- | --- |
| `RazorpayListPaymentLinksPython` | `ListPaymentLinksInput` |
| `RazorpayGetPaymentLinkPython` | `GetPaymentLinkInput` |
| `RazorpayCreatePaymentLinkPython` | `CreatePaymentLinkInput` |
| `RazorpayCancelPaymentLinkPython` | `CancelPaymentLinkInput` |
| `RazorpayListRefundsPython` | `ListRefundsInput` |
| `RazorpayGetRefundPython` | `GetRefundInput` |
| `RazorpayCreateNormalRefundPython` | `CreateNormalRefundInput` |
| `RazorpayListPaymentsPython` | `ListPaymentsInput` |
| `RazorpayCapturePaymentPython` | `CapturePaymentInput` |
| `RazorpayListOrdersPython` | `ListOrdersInput` |
| `RazorpayGetOrderPython` | `GetOrderInput` |
| `RazorpayCreateOrderPython` | `CreateOrderInput` |

Generate a strict Flow graph from the package directory. Replace the Flow name to check another operation.

```sh
dexcli visualize examples/payment_inspection/operations.py --flow RazorpayCreateOrderPython --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/razorpay-order-fdg --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run `uv run pytest examples/payment_inspection/resource_integration_test.py` from the package directory. The test uses synthetic credentials and Go-recorded responses. It checks both stable retry keys and preserves an order amount greater than JavaScript's safe integer limit.
