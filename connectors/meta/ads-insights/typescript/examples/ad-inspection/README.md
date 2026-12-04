# Meta Ads Insights TypeScript examples

The Worker registers five read-only Flows on the static `meta-ads-insights` connection. Each Flow persists its result and returns it on completion. Optional branches are unwired and fail the Flow when selected. Configure the secret `user_access_token` in Dex Web Connections. [Meta Ads Insights connection setup](../../../README.md)

| Flow type | Example start input |
| --- | --- |
| [MetaAdsInsightsAdInspectionTypeScript](flow.ts) | `{"adId":"123456789012345"}` |
| [MetaAdsInsightsListAdsTypeScript](list-ads.ts) | `{"accountId":"123456789012345","limit":25}` |
| [MetaAdsInsightsListAdSetsTypeScript](list-ad-sets.ts) | `{"accountId":"123456789012345","limit":25}` |
| [MetaAdsInsightsListCampaignsTypeScript](list-campaigns.ts) | `{"accountId":"123456789012345","limit":25}` |
| [MetaAdsInsightsGetInsightsTypeScript](get-insights.ts) | `{"objectId":"987654321012345","datePreset":"last_7d","limit":25}` |

From `connectors/meta/ads-insights/typescript`, run `npm run example:worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev -open=false` service. Start the selected Flow in Dex Web with a unique Flow ID. For live reads, use IDs from your ad account. List operations take the numeric account ID without the `act_` prefix. Insights accepts a numeric object ID or an account ID with `act_`. Omit `after` for the first page and pass the returned cursor for the next. Omit `limit` or set it to zero to use Meta's default.

Run the Go replay and test all five Flows against local Dex and a Meta HTTP fixture.

```sh
npm ci
npm run check
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 npm run test:integration
```

Link the local package into `node_modules` so Dex CLI resolves its generated factory descriptor.

```sh
ln -s ../.. node_modules/@superdurable/connector-meta-ads-insights
for pair in flow:AdInspection list-ads:ListAds list-ad-sets:ListAdSets list-campaigns:ListCampaigns get-insights:GetInsights; do
  dexcli visualize "examples/ad-inspection/${pair%:*}.ts" --language typescript \
    --flow "MetaAdsInsights${pair#*:}TypeScript" --typescript-compiler node_modules/typescript \
    --schema-version 2.0 --lint app --open=false --json --out "/tmp/meta-ads-typescript-${pair%:*}"
done
```
