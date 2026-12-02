# Shopify connector for TypeScript

Install `@superdurable/connector-shopify@0.2.0`. The package requires
`@superdurable/connectors-sdk@0.12.0` and `@superdurable/dex>=1.28.0`.

| Resource | Step factories |
| --- | --- |
| Order | `newGetOrderStep`, `newListOrdersStep`, `newCountOrdersStep`, `newCreateOrderStep`, `newUpdateOrderStep`, `newDeleteOrderStep` |
| Product | `newGetProductStep`, `newListProductsStep`, `newCreateProductStep`, `newUpdateProductStep`, `newDeleteProductStep` |

Pass `nextPageInfo` back as `pageInfo` with only the optional page limit.
Creation checks the provider for its Dex call marker after an ambiguous
response and bounds POST sends with `maxSends`. For a product update, supply an
empty string to clear an optional text field, or omit it to keep its value.
See the [operation and failure behavior](../README.md#operations).

Shopify IDs and counts use `SignedInteger`. Safe integers still use
JavaScript numbers. To preserve larger integers, parse application JSON with
`parseExactIntegerJSON` and use `exactIntegerJSONCodec` for Flow input, Step
transitions, and results that carry them. If you supply your own operation
bindings, pass all 11 to `newConnectionWithOperations`. Generated mocks supply
each binding from its manifest default.

Configure `shopify-orders` in [Dex Web](../README.md#authentication-and-configuration).
The [runnable examples](examples/order-read/README.md) use this connection.
Run `npm ci && npm run check` for the package and provider conformance tests.
With `DEX_FLOW_SERVICE_ADDRESS` set to the gRPC address of a running `dexcli dev`,
run `npm run test:integration` for real Worker and Client coverage with a
synthetic Shopify transport.
