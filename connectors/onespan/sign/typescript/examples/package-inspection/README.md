# OneSpan Sign package and signer Flows (TypeScript)

The Worker registers package inspection from `flow.ts` and all remaining package and signer Flows from `operations.ts`. Package inspection calls `getPackage` through the static `onespan-sign` connection and persists the selected package status. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/onespan/sign/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <package-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

Build the package and generate and lint an operation’s FDG 2.0 graph from the TypeScript package directory.

```sh
npm run build
ln -sfn ../.. node_modules/@superdurable/connector-onespan-sign
dexcli visualize examples/package-inspection/operations.ts --flow OneSpanSignSendPackageTypeScript --schema-version 2.0 --lint app --json --out /tmp/onespan-typescript-fdg --open=false
```

With `dexcli dev -open=false` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `npm run test:integration`. The tests exercise all twelve operations through a real Dex Worker and Client with local provider fixtures. They verify delivery succeeds after a 503 refusal and stops at the configured send cap when every outcome is ambiguous. Live OneSpan authorization and API calls have not been verified.
