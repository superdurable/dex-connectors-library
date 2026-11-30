# TypeScript function lookup example

The Worker runs `AmazonLambdaFunctionLookupTypeScript` through the static `amazon-lambda` connection and stores the function details. Configure `region`, `access_key_id`, and `secret_access_key` as described in the [connector README](../../../README.md). From `connectors/amazon/lambda/typescript`, run `npm run example:worker` with the project `DEX_PROJECT_*` environment and a running `dexcli dev` service. Run `npm run example:start -- example-function` to read that function. Optional branches are unwired. The integration test runs the same Flow against real Dex and a local provider fixture.

The same Worker also registers three independently started Flows.

| Flow | Input | Result |
| --- | --- | --- |
| `AmazonLambdaListFunctionsTypeScript` | Optional `marker` and `maxItems` (1–50) | Function names, ARNs, and the next marker |
| `AmazonLambdaUpdateFunctionDescriptionTypeScript` | `functionName` and `description` | Updated function identity. An empty description clears it. |
| `AmazonLambdaDeleteFunctionTypeScript` | `functionName` | Confirms deletion of the entire function, including versions and aliases |
