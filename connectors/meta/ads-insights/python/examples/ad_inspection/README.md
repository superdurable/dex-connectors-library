# Meta Ads Insights Python examples

The Worker registers five read-only Flows on the static `meta-ads-insights` connection. Each Flow persists its result and returns it on completion. Optional branches are unwired and fail the Flow when selected. Configure the secret `user_access_token` in Dex Web Connections. [Meta Ads Insights connection setup](../../../README.md)

| Flow type | Example start input |
| --- | --- |
| [MetaAdsInsightsAdInspectionPython](flow.py) | `{"adId":"123456789012345"}` |
| [MetaAdsInsightsListAdsPython](list_ads.py) | `{"accountId":"123456789012345","limit":25}` |
| [MetaAdsInsightsListAdSetsPython](list_ad_sets.py) | `{"accountId":"123456789012345","limit":25}` |
| [MetaAdsInsightsListCampaignsPython](list_campaigns.py) | `{"accountId":"123456789012345","limit":25}` |
| [MetaAdsInsightsGetInsightsPython](get_insights.py) | `{"objectId":"987654321012345","datePreset":"last_7d","limit":25}` |

From `connectors/meta/ads-insights/python`, run `uv run python -m examples.ad_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev -open=false` service. Start the selected Flow in Dex Web with a unique Flow ID. For live reads, use IDs from your ad account. List operations take the numeric account ID without the `act_` prefix. Insights accepts a numeric object ID or an account ID with `act_`. Omit `after` for the first page and pass the returned cursor for the next. Omit `limit` or set it to zero to use Meta's default.

Run the Go replay and test all five Flows against local Dex and a Meta HTTP fixture.

```sh
uv run --locked pytest -q
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run --locked pytest examples/ad_inspection/integration_test.py -q
```

Run `uv sync --locked` before generating FDG 2.0.

```sh
for pair in flow:AdInspection list_ads:ListAds list_ad_sets:ListAdSets list_campaigns:ListCampaigns get_insights:GetInsights; do
  dexcli visualize "examples/ad_inspection/${pair%:*}.py" --language python \
    --flow "MetaAdsInsights${pair#*:}Python" --python .venv/bin/python \
    --schema-version 2.0 --lint app --open=false --json --out "/tmp/meta-ads-python-${pair%:*}"
done
```
