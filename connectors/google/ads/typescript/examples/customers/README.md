# Customer and campaign Flows (TypeScript)

This runnable Flow calls `listAccessibleCustomers` through the static `google-ads` Dex Web connection. Configure OAuth in the [connector guide](../../../README.md), run `npm run example:worker`, then `npm run example:start`. The result is stored in a declared Attribute.

For local FDG 2.0 generation, link this unreleased package under `node_modules/@superdurable/connector-google-ads`, then run `dexcli visualize examples/customers/flow.ts --schema-version 2.0 --lint app --json --out /tmp/google-ads-typescript-fdg --open=false` from the TypeScript package directory.

With `dexcli dev` running, `npm run test:integration` exercises the Flow through a real Dex Worker and Client against a local provider fixture. Live Ads authorization has not been verified.

The same Worker serves five campaign Flows defined in [campaigns.ts](campaigns.ts). Their start inputs use unhyphenated customer and campaign IDs, with a manager customer ID when acting through a manager account. Creation needs an existing budget in that customer account and an explicit EU political advertising declaration. The Flow creates a paused Search campaign. The status Flow accepts `ENABLED` or `PAUSED`.

To generate a campaign graph, use `campaigns.ts` as the source in the command above and add `--flow GoogleAdsCreateCampaignTypeScript`. The integration test starts all five campaign Flows with sample inputs and verifies the create retry, campaign reads, status update, and removal.
