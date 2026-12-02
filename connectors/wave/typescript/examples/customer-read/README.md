# Wave TypeScript customer, product, and invoice Flows

The Worker registers all 17 Wave Flows through the static `wave` connection. The customer lookup Flow persists the profile, and the other Flows return their operation outputs. Configure secret `accessToken` in Dex Web Connections using the [connection guide](../../../README.md). Optional branches are unwired and fail the Flow when selected.

From `connectors/wave/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- business-1 customer-1`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Replace the sample IDs with IDs from your Wave business.

Start `WaveListCustomersTypeScript` with `{"businessId":"business-1","page":1,"pageSize":20}` to list customers. The [operation Flows](operations.ts) show the remaining Flow types and input models.
