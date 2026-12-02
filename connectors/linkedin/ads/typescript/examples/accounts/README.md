# LinkedIn Ads TypeScript examples

The Worker registers the account list and seven resource queries on the static `linkedin-ads` Dex Web connection. Optional branches are unwired and fail the Flow when selected. Configure OAuth using the [connector guide](../../../README.md).

From this package run `npm ci` and `npm run example:worker` with a running `dexcli dev` service and the project's `DEX_PROJECT_*` environment. Use a unique Flow ID and replace the sample IDs with resources from the connected ad account.

| Flow type | Sample input |
| --- | --- |
| `LinkedInAdsAccountsListTypeScript` | `{"pageSize":2}` |
| `LinkedInAdsListCampaignGroupsTypeScript` | `{"accountId":"507404993","status":"ACTIVE"}` |
| `LinkedInAdsListCampaignsTypeScript` | `{"accountId":"507404993","status":"ACTIVE"}` |
| `LinkedInAdsListCreativesTypeScript` | `{"accountId":"507404993","campaignId":"360035215"}` |
| `LinkedInAdsGetAdAccountTypeScript` | `{"id":"507404993"}` |
| `LinkedInAdsGetCampaignGroupTypeScript` | `{"accountId":"507404993","groupId":"603407684"}` |
| `LinkedInAdsGetCampaignTypeScript` | `{"accountId":"507404993","campaignId":"360035215"}` |
| `LinkedInAdsGetCreativeTypeScript` | `{"accountId":"507404993","creativeUrn":"urn:li:sponsoredCreative:119962155"}` |

Use `dexcli visualize examples/accounts/operations.ts --flow LinkedInAdsListCreativesTypeScript --lint app --json --open=false --out /tmp/linkedin-ads-creatives` to generate the creative finder graph. Run `npm run build` and link the local package with `ln -sfn ../.. node_modules/@superdurable/connector-linkedin-ads` before generating the graph.

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex service and run `npm run test:integration` to exercise all eight Flows with synthetic provider replies. A creative finder 503 is retried with the same campaign filter and Finder header.
