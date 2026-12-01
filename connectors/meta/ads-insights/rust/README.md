# Meta Ads Insights for Rust

The crate provides five Queries and their operation-specific Step factories. Bind them to a Dex project using `Client::from_project`. The client resolves the token on every attempt. Requests default to 15 seconds and response bodies to 1 MiB.

| Operation | Factory | Result |
| --- | --- | --- |
| `getAd` | `new_get_ad_step` | Ad ID and name, configured status, and effective delivery status |
| `listAds` | `new_list_ads_step` | Ads in provider order and the next cursor |
| `listAdSets` | `new_list_ad_sets_step` | Ad sets in provider order and the next cursor |
| `listCampaigns` | `new_list_campaigns_step` | Campaigns in provider order and the next cursor |
| `getInsights` | `new_get_insights_step` | Performance metrics and the next cursor |

List queries take a numeric ad account ID without the `act_` prefix. Insights accepts an account ID with `act_` or a numeric ID for a campaign, ad set, or ad. Metric counts and spend stay in Meta's original decimal text. Set `after` to a previous cursor to fetch the next page. An empty cursor ends pagination. Omit `limit` or use zero for the provider page size. HTTP rate limits, transient Graph API errors, and transport failures follow the manifest retry policy.

## Run and verify

Add a Dex Web connection named `meta-ads-insights` and supply a Meta Marketing API token with `ads_read`. Set `DEX_CONNECTOR_CONFIG_FILE` to the connection file for a local project or supply the hosted project's `DEX_PROJECT_*` environment. Set `DEX_FLOW_SERVICE_ADDRESS` to the address of the Dex service. [Connection setup](../README.md)

Run a Worker from this package directory with `cargo run --example <example>`. Then start the corresponding Flow using an ID from your own Meta account.

| Example | Flow type | Start input |
| --- | --- | --- |
| [get_ad](examples/get_ad.rs) | `RustMetaAdsInsightsGetAd` | `{"adId":"123456789012345"}` |
| [list_ads](examples/list_ads.rs) | `RustMetaAdsInsightsListAds` | `{"accountId":"123456789012345","limit":25}` |
| [list_ad_sets](examples/list_ad_sets.rs) | `RustMetaAdsInsightsListAdSets` | `{"accountId":"123456789012345","limit":25}` |
| [list_campaigns](examples/list_campaigns.rs) | `RustMetaAdsInsightsListCampaigns` | `{"accountId":"123456789012345","limit":25}` |
| [get_insights](examples/get_insights.rs) | `RustMetaAdsInsightsGetInsights` | `{"objectId":"987654321012345","datePreset":"last_7d","limit":25}` |

Replay the Go recordings and exercise each Flow with a local HTTP fixture after starting `dexcli dev -open=false`.

```sh
cargo test --locked --test conformance
cargo test --locked --examples -- --ignored
```

In a development checkout with the unpublished connector SDK, run Cargo with
`--config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'`
to use the repository's SDK.

Generate strict FDG 2.0 graphs from this directory.

```sh
for pair in get_ad:GetAd list_ads:ListAds list_ad_sets:ListAdSets list_campaigns:ListCampaigns get_insights:GetInsights; do
  dexcli visualize "examples/${pair%:*}.rs" --language rust \
    --flow "RustMetaAdsInsights${pair#*:}" --schema-version 2.0 \
    --lint app --open=false --json --out "/tmp/meta-ads-rust-${pair%:*}"
done
```
