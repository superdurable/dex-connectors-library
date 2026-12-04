# Campaign Monitor TypeScript client discovery

This Flow calls `listClients` with the static `campaignmonitor` Dex Web connection. It stores client IDs and names in a Dex Attribute and completes with the typed result. Sign in at [Campaign Monitor](https://login.createsend.com/l) and open Profile image > Account settings > API keys ([guide](https://help.campaignmonitor.com/articles/Knowledge/api-keys)) and save the full key in secret `api_key`. Leave configuration fields blank for their displayed defaults.

With `DEX_PROJECT_*` and `DEX_FLOW_SERVICE_ADDRESS` set for a running Dex development environment, run from this package:

```sh
npm ci
npm run example:worker
```

In another terminal with the same project configuration, start the Flow:

```sh
npm run example:start
```

The Worker has no inbound listener. Optional outcome branches are unwired and fail the Flow when selected. Run `npm run test:integration` against `dexcli dev` for deterministic real-Dex verification. Live provider authorization remains unverified.

## Strict FDG 2.0 generation

After building the package, make its own package import available to the analyzer:

```sh
npm run build
npm install --prefix examples/client-discovery --no-save --no-package-lock --ignore-scripts .
cd examples/client-discovery
dexcli visualize flow.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/campaignmonitor-ts-fdg --open=false
```

The generated FDG must report `valid: true` with no diagnostics.

The same Worker registers the [campaign, segment, list, and subscriber Flows](operations.ts). Start `CampaignMonitorListCampaignsTypeScript` with `{"clientId":"client-1","status":"draft"}` to list draft campaigns for one client. Replace the sample client ID with the ID returned by client discovery.
