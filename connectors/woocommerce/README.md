# WooCommerce connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/woocommerce/go@v0.3.0`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/woocommerce`.

Dex Query and Mutation Steps for WooCommerce orders, customers, and products. The module is `github.com/superdurable/dex-connectors-library/connectors/woocommerce/go`. See the [runnable resource-read and order-update Flows](go/examples/resource-read/README.md).

The Python package is [`dex-connector-woocommerce`](python/README.md), imported as
`dex_connectors.woocommerce`.

The TypeScript package is [`@superdurable/connector-woocommerce`](typescript/README.md), with [runnable order, customer, and product Flows](typescript/examples/resource-read/README.md). All 15 operations are available in Go, Python, and TypeScript.

## Operations

| Factory | Input | Output | Happy branch |
| --- | --- | --- | --- |
| `ListOrders` | `ListOrdersInput` | `OrderPage` | `listed` |
| `GetOrder` | `GetOrderInput` | `Order` | `found` |
| `CreateOrder` | `CreateOrderInput` | `Order` | `created` |
| `UpdateOrder` | `UpdateOrderInput` | `Order` | `updated` |
| `DeleteOrder` | `DeleteOrderInput` | `Order` | `deleted` |
| `ListCustomers` | `ListCustomersInput` | `CustomerPage` | `listed` |
| `GetCustomer` | `GetCustomerInput` | `Customer` | `found` |
| `CreateCustomer` | `CreateCustomerInput` | `Customer` | `created` |
| `UpdateCustomer` | `UpdateCustomerInput` | `Customer` | `updated` |
| `DeleteCustomer` | `DeleteCustomerInput` | `Customer` | `deleted` |
| `ListProducts` | `ListProductsInput` | `ProductPage` | `listed` |
| `GetProduct` | `GetProductInput` | `Product` | `found` |
| `CreateProduct` | `CreateProductInput` | `Product` | `created` |
| `UpdateProduct` | `UpdateProductInput` | `Product` | `updated` |
| `DeleteProduct` | `DeleteProductInput` | `Product` | `deleted` |

Each operation has optional error branches. Unwired optional branches fail the Flow. Reads use safe retries. `CreateOrder`, `CreateCustomer`, and `CreateProduct` use a three-send cap and an optional `uncertain` branch when the outcome cannot be confirmed; absolute updates and deletes use safe retries.

## Authentication and configuration

Follow the authorization guide in `connector.yaml` from [https://woocommerce.com/document/woocommerce-rest-api/](https://woocommerce.com/document/woocommerce-rest-api/). Select Read/Write permission when creating a key for mutations. The connection resolves credentials for each operation. Secrets travel in HTTP headers and never enter results, receipts, failures, or URLs. Enter the required HTTPS `storeUrl` from WordPress Settings > General, including any site path; the connector appends `/wp-json/wc/v3`. `timeout` bounds one HTTP request, and `maxResponseBytes` bounds JSON response size. The last two fields use a positive Go duration and a positive byte count, respectively; blank uses the displayed defaults.

If the store returns HTTP 401 despite valid keys, check whether the web server forwards the `Authorization` header to WordPress. This connector does not put credentials in URL parameters.

## Failure handling

Reads select the happy branch for a valid HTTP 200. HTTP 404 selects
`notFound`. Authentication and authorization errors select `providerRejected`.
HTTP 408, 429, 5xx, and transport interruptions retry. Malformed or oversized
successful read responses select `invalidResponse`.

Writes retry malformed or oversized confirmations. A definite refusal
requires a nonempty error code and message, and a matching `data.status`
when error data is present. A response that may contain evidence of acceptance
cannot establish a refusal. A limited create retries a refusal after a
possible earlier send. A saved WooCommerce resource ID is read back before
any resend. An unconfirmed create selects `uncertain` at the send cap.

The client bounds responses and keeps provider error text and credentials out
of failures.

## Mocks

The generated `woocommercemock` package returns one realistic default per operation from `connector.yaml`. The [mock-backed real Dex test](go/examples/resource-read/flow/workflow_mock_integration_test.go) executes the example Flow through a Worker and checks its mapped input and branch.

```go
mock := woocommercemock.New(t, resourceread.ConnectionName)
flow := resourceread.NewFlow(mock.Connection())
```

## Provider documentation

- [https://woocommerce.github.io/woocommerce-rest-api-docs/](https://woocommerce.github.io/woocommerce-rest-api-docs/)

## Verification

Python and TypeScript replay the Go-recorded provider scenarios and run the
example Flows on a real Dex Worker with synthetic WooCommerce responses.
Dex Web key setup and permissions, and actual store reads and writes, still
need verification with a user-controlled WooCommerce connection.
