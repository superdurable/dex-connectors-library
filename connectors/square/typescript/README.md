# Square connector for TypeScript

Install `@superdurable/connector-square@0.2.0` for all 35 Square operations. See the
[connector contract](../README.md#operations) for inputs, outputs, and branches.

Use the [runnable payment Flow](examples/resource-read/flow/workflow.ts) and
[resource queries](examples/resource-read/reads.ts), and
[payment writes](examples/resource-read/payment-writes.ts), and
[customer, order, catalog, invoice, and inventory writes](examples/resource-read/resource-writes.ts)
with the static connection
name `square`. `newProjectConnection` uses the Dex Web connection settings.
Each request resolves the access token for the current attempt and sends it
in the bearer header with `Square-Version: 2026-09-16`.

Run `npm run check` for package tests and `npm run test:integration` with a local
`dexcli dev` service. Both use Go provider recordings for the resource queries.
