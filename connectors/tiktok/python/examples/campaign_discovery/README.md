# Python campaign discovery example

The Worker runs `TikTokCampaignDiscoveryPython` through the static `tiktok-business` connection and stores the selected campaign page. Configure the secret `access_token` as described in the [connector README](../../README.md). From `connectors/tiktok/python`, run `uv run python -m examples.campaign_discovery.worker` with the project `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start the Flow with a unique ID and input `{"advertiserId":"1845123456789012344"}` (replace with your Ads Manager account ID). Optional branches are unwired. `integration_test.py` runs the same Flow against real Dex and a local provider fixture.

## Advertising resource Flows

The same Worker registers the Flows below. Start each with the matching typed input and a unique Flow ID. Use a test advertiser and disposable resources when exercising live writes. [Sample inputs and outputs](../../../../../conformance/connectors/tiktok/scenarios.json)

| Flow | Input type |
| --- | --- |
| `TikTokCreateAdPython` | `CreateAdInput` |
| `TikTokUpdateAdPython` | `UpdateAdInput` |
| `TikTokCreateAdgroupPython` | `CreateAdgroupInput` |
| `TikTokUpdateAdgroupPython` | `UpdateAdgroupInput` |
| `TikTokCreateCampaignPython` | `CreateCampaignInput` |
| `TikTokUpdateCampaignPython` | `UpdateCampaignInput` |
| `TikTokUpdateCampaignStatusPython` | `UpdateCampaignStatusInput` |
| `TikTokUpdateAdgroupStatusPython` | `UpdateAdgroupStatusInput` |
| `TikTokUpdateAdStatusPython` | `UpdateAdStatusInput` |
| `TikTokListAdgroupsPython` | `ListAdgroupsInput` |
| `TikTokListAdsPython` | `ListAdsInput` |

Generate a strict Flow graph from the package directory. Replace the Flow name to check another operation.

```sh
dexcli visualize examples/campaign_discovery/operations.py --flow TikTokCreateCampaignPython --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/tiktok-create-campaign-fdg --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex development server and run `uv run pytest examples/campaign_discovery/resource_integration_test.py` from the package directory. The test uses synthetic credentials and Go-recorded responses. It checks HTTP 503 recovery and a rate limit reported in an HTTP 200 body.
