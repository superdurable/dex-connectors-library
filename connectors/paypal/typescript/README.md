# PayPal connector for Dex TypeScript

This package implements all six manifest operations. `PayPalClient` resolves the connection's client ID and secret at invocation time, exchanges them for a bearer token, and sends bounded, no-redirect HTTP requests through the Connector SDK. The client keeps a token only until its safe expiry and clears it after a read returns HTTP 401.

Use `newProjectConnection(project, 'paypal')` when loading a Dex project, or bind a `PayPalClient` with `newConnection(client, { provider: 'paypal', name: 'paypal' })`. Build a Flow with the generated `newGetOrderStep` or `newListTransactionsStep` factory. The [runnable resource-read example](examples/resource-read/README.md) shows the `getOrder` path, Worker entrypoint, and Dex integration test.

Project connections accept `timeout` as a positive Go duration such as `2s` or `1m`, or as an integer nanosecond count. The value sets the timeout for both token exchange and resource reads. Omit it to use the manifest default. `newProjectConnection` also accepts optional `PayPalClientOptions` as its third argument for an injected request sender or clock.

Run `npm ci`, `npm run check`, and `DEX_FLOW_SERVICE_ADDRESS=<dev-address> npm run test:integration` from this directory. The conformance tests replay Go-recorded provider exchanges for all six operations. Live PayPal provider behavior remains unverified.

The [payout examples](examples/resource-read/README.md) show batch and item reads, creation with a stable sender batch ID, and cancellation. Custom connection bindings must supply all six operations in v0.2.0. A generated mock connection provides defaults for each operation.
