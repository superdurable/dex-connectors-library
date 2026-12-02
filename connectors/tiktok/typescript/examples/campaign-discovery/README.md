# TypeScript campaign discovery example

The Worker runs `TikTokCampaignDiscoveryTypeScript` through the static `tiktok-business` connection and stores the selected campaign page. Configure the secret `access_token` as described in the [connector README](../../README.md). From `connectors/tiktok/typescript`, run `npm run example:worker` with the project `DEX_PROJECT_*` environment and a running `dexcli dev` service. Run `npm run example:start -- <advertiser-id>` with your decimal Ads Manager account ID. Optional branches are unwired. The integration test runs the same Flow against real Dex and a local provider fixture.

Build the connector package and make its package import available locally for strict Flow analysis.

```sh
npm run build
npm install --prefix examples/campaign-discovery --no-save --no-package-lock --ignore-scripts .
```

## Advertising resource Flows

The same Worker registers the Flows below. Start each with the matching typed input and a unique Flow ID. Use a test advertiser and disposable resources when exercising live writes. [Sample inputs and outputs](../../../../../conformance/connectors/tiktok/scenarios.json)

| Flow | Input type |
| --- | --- |
| `TikTokCreateAdTypeScript` | `CreateAdInput` |
| `TikTokUpdateAdTypeScript` | `UpdateAdInput` |
| `TikTokCreateAdgroupTypeScript` | `CreateAdgroupInput` |
| `TikTokUpdateAdgroupTypeScript` | `UpdateAdgroupInput` |
| `TikTokCreateCampaignTypeScript` | `CreateCampaignInput` |
| `TikTokUpdateCampaignTypeScript` | `UpdateCampaignInput` |
| `TikTokUpdateCampaignStatusTypeScript` | `UpdateCampaignStatusInput` |
| `TikTokUpdateAdgroupStatusTypeScript` | `UpdateAdgroupStatusInput` |
| `TikTokUpdateAdStatusTypeScript` | `UpdateAdStatusInput` |
| `TikTokListAdgroupsTypeScript` | `ListAdgroupsInput` |
| `TikTokListAdsTypeScript` | `ListAdsInput` |

Generate a strict Flow graph from the package directory. Replace the Flow name to check another operation.

```sh
dexcli visualize examples/campaign-discovery/operations.ts --flow TikTokCreateCampaignTypeScript --schema-version 2.0 --lint app --json --out /tmp/tiktok-create-campaign-fdg --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex development server and run `npm run test:integration` from the package directory. The test uses synthetic credentials and Go-recorded responses. It checks HTTP 503 recovery and a rate limit reported in an HTTP 200 body.
