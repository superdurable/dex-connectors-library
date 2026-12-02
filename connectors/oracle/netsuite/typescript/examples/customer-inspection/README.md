# Oracle NetSuite customer and vendor Flows (TypeScript)

The Worker registers customer inspection from `flow.ts` and the remaining customer and vendor operations from `operations.ts`. Configure the static `oracle-netsuite` connection as described in the [connector guide](../../../README.md), then run `npm run example:worker`. Start any registered Flow with its operation input. To run customer inspection, set `ORACLE_NETSUITE_CUSTOMER_ID` and run `npm run example:start`.

From the TypeScript package directory, build and link the package to generate and lint an FDG 2.0 graph.

```sh
npm run build
mkdir -p node_modules/@superdurable
ln -s ../.. node_modules/@superdurable/connector-oracle-netsuite
dexcli visualize examples/customer-inspection/operations.ts --flow OracleNetSuiteCreateCustomerTypeScript --schema-version 2.0 --lint app --json --out /tmp/oracle-netsuite-typescript-fdg --open=false
```

With `dexcli dev -open=false` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `npm run test:integration`. These tests exercise all ten operations through a real Dex Worker and Client against local provider fixtures. The create tests return HTTP 500 on the first send and verify recovery by external ID. Live Oracle NetSuite OAuth and API calls have not been verified.
