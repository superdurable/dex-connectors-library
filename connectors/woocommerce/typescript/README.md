# WooCommerce connector for TypeScript

Install `@superdurable/connector-woocommerce@0.2.0`. The package requires
`@superdurable/connectors-sdk@0.12.0` and `@superdurable/dex>=1.28.0`.

| Resource | Step factories |
| --- | --- |
| Order | `newListOrdersStep`, `newGetOrderStep`, `newCreateOrderStep`, `newUpdateOrderStep`, `newDeleteOrderStep` |
| Customer | `newListCustomersStep`, `newGetCustomerStep`, `newCreateCustomerStep`, `newUpdateCustomerStep`, `newDeleteCustomerStep` |
| Product | `newListProductsStep`, `newGetProductStep`, `newCreateProductStep`, `newUpdateProductStep`, `newDeleteProductStep` |

Set `maxSends` to override a create Step's send cap. Creation reads back any
WooCommerce ID already saved by the Step. See the [operation contract](../README.md).
IDs, page numbers, and line-item quantities preserve signed 64-bit integers.
Use `parseExactIntegerJSON` and `exactIntegerJSONCodec` to carry values outside
the JavaScript safe integer range. Supply all 15 operation bindings if you
call `newConnectionWithOperations` directly. Generated mocks supply manifest defaults.

Configure the private `woocommerce` connection in [Dex Web](../README.md#authentication-and-configuration)
and start the [example Worker](examples/resource-read/README.md). Run
`npm ci && npm run check` for package checks and Go-recorded provider conformance.
Set `DEX_FLOW_SERVICE_ADDRESS` to the gRPC address of a running `dexcli dev`
and run `npm run test:integration` for real Dex integration with synthetic
WooCommerce responses.
