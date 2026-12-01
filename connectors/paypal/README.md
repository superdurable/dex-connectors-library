# PayPal connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/paypal/go@v0.3.0`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/paypal`.

Typed Dex Steps for PayPal order and transaction reads and payout batch and item operations. The module is `github.com/superdurable/dex-connectors-library/connectors/paypal/go`. See the [runnable resource-read Flow](go/examples/resource-read/README.md).

## Operations

| Factory | Input | Output | Happy branch |
| --- | --- | --- | --- |
| `GetOrder` | `GetOrderInput` | `Order` | `found` |
| `ListTransactions` | `ListTransactionsInput` | `TransactionPage` | `listed` |
| `GetPayoutBatch` | `GetPayoutBatchInput` | `PayoutBatch` | `found` |
| `GetPayoutItem` | `GetPayoutItemInput` | `PayoutItem` | `found` |
| `CreatePayoutBatch` | `CreatePayoutBatchInput` | `PayoutBatch` | `created` |
| `CancelPayoutItem` | `CancelPayoutItemInput` | `PayoutItem` | `canceled` |

Each operation has optional applicable `notFound`, `providerRejected`, `invalidResponse`, and `defect` branches. Unwired optional branches fail the Flow. All operations use async Execute durability and the default one-hour retry budget. `CreatePayoutBatch` sends a Dex call ID as `sender_batch_id`; [PayPal deduplicates this value for 30 days](https://developer.paypal.com/api/payments.payouts-batch/v1/definitions/create_payout_request/), longer than the retry budget. Payouts require an enabled Payouts capability on the REST app and can move real funds.

PayPal Transaction Search requires the reporting/search/read permission, returns transactions with up to a three-hour visibility delay, and supports only the previous three years. [PayPal publishes the endpoint and scope](https://github.com/paypal/paypal-rest-api-specifications/blob/main/openapi/reporting_transactions_v1.json). This connector reads only the minimal transaction_info fields.

The [Python](python/README.md) and [TypeScript](typescript/README.md) packages implement all six operations from v0.2.0. Runnable [Python](python/examples/resource_read/README.md) and [TypeScript](typescript/examples/resource-read/README.md) examples cover the four payout operations.

## Authentication and configuration

Follow the authorization guide in `connector.yaml` from [https://developer.paypal.com/dashboard/applications/live](https://developer.paypal.com/dashboard/applications/live). The connection resolves credentials for each operation and caches the resulting access token in memory until shortly before expiry. Secrets travel in HTTP headers and never enter results, receipts, failures, or URLs. The `baseUrl` field uses the provider API URL, `timeout` bounds one HTTP request, and `maxResponseBytes` bounds JSON response size. The last two fields use a positive Go duration and a positive byte count, respectively; blank uses the displayed defaults.

## Failure handling

| Provider response | Result |
| --- | --- |
| HTTP 200 with valid JSON | Happy branch |
| HTTP 404 | `notFound` |
| HTTP 401, 403, or other definite 4xx (except 408/429) | `providerRejected` |
| HTTP 408, 429, or 5xx; transport interruption | Retry |
| Malformed or oversized JSON | `invalidResponse` |
| Invalid local input or unavailable credentials | `defect` |

Provider error text is never copied into a Failure. Responses are bounded and redirects are not followed. PayPal's 30-day payout deduplication supports safe retry of batch creation. Cancellation applies only to unclaimed payout items.

## Mocks

The generated `paypalmock` package returns one realistic default per operation from `connector.yaml`. The [mock-backed real Dex test](go/examples/resource-read/flow/workflow_mock_integration_test.go) executes the example Flow through a Worker and checks its mapped input and branch.

```go
mock := paypalmock.New(t, resourceread.ConnectionName)
flow := resourceread.NewFlow(mock.Connection())
```

## Provider documentation

- [https://developer.paypal.com/api/rest/authentication](https://developer.paypal.com/api/rest/authentication)
- [https://developer.paypal.com/docs/api/orders/v2/](https://developer.paypal.com/docs/api/orders/v2/)
- [https://github.com/paypal/paypal-rest-api-specifications/blob/main/openapi/reporting_transactions_v1.json](https://github.com/paypal/paypal-rest-api-specifications/blob/main/openapi/reporting_transactions_v1.json)
- [Payouts v1 API](https://developer.paypal.com/api/payments.payouts-batch/v1/)

## Unverified live behavior

No real PayPal account or Dex Web connection was available in this dispatch. Live credential creation, access scope selection, store configuration, provider data shapes beyond the documented fields, and response behavior remain unverified. GitHub Actions runs real Dex integration coverage; a user-controlled connection is needed for a live provider check.

## TypeScript package

`@superdurable/connector-paypal` v0.1.0 implements `getOrder` and `listTransactions` as Dex Query operations. The package exports generated models, operation-specific Step factories, typed named connections, and a PayPal client that exchanges the configured REST app client ID and secret for a short-lived access token. It retries temporary token and read failures and selects the same terminal branches as the Go connector.

The runnable TypeScript [resource-read example](typescript/examples/resource-read/README.md) binds the static `paypal` connection and reads one checkout order through a real Dex Worker. It includes a local PayPal HTTP stand-in integration test. Run `npm ci` and `npm run check` from `connectors/paypal/typescript`; then start `dexcli dev` and run `DEX_FLOW_SERVICE_ADDRESS=<dev-address> npm run test:integration`.

Live PayPal authorization, token exchange, and order or transaction reads have not been verified against a real PayPal account.
