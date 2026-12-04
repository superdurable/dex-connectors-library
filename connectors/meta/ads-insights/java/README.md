# Meta Ads Insights connector for Java

The Worker registers all five read-only Flows on the static `meta-ads-insights` connection. Configure a Meta Marketing API token with `ads_read` in Dex Web Connections. The client resolves it on every attempt. Requests default to 15 seconds and response bodies to 1 MiB. [Java Worker](examples/io/superdurable/dexconnectors/metaadsinsights/MetaAdsInsightsWorker.java) · [Connection setup](../README.md)

| Flow type | Example start input |
| --- | --- |
| [JavaMetaAdsInsightsGetAd](examples/io/superdurable/dexconnectors/metaadsinsights/GetAdFlow.java) | `{"adId":"123456789012345"}` |
| [JavaMetaAdsInsightsListAds](examples/io/superdurable/dexconnectors/metaadsinsights/ListAdsFlow.java) | `{"accountId":"123456789012345","limit":25,"after":""}` |
| [JavaMetaAdsInsightsListAdSets](examples/io/superdurable/dexconnectors/metaadsinsights/ListAdSetsFlow.java) | `{"accountId":"123456789012345","limit":25,"after":""}` |
| [JavaMetaAdsInsightsListCampaigns](examples/io/superdurable/dexconnectors/metaadsinsights/ListCampaignsFlow.java) | `{"accountId":"123456789012345","limit":25,"after":""}` |
| [JavaMetaAdsInsightsGetInsights](examples/io/superdurable/dexconnectors/metaadsinsights/GetInsightsFlow.java) | `{"objectId":"987654321012345","datePreset":"last_7d","limit":25,"after":""}` |

The account lists take a numeric account ID without the `act_` prefix. Insights accepts that prefix for an ad account, or a numeric campaign, ad set, or ad ID. Leave `after` blank for the first page and pass the returned cursor for the next. Omit `limit` or set it to zero to use Meta's default. Insights keeps impressions, clicks, and spend as decimal text.

Bind the queries using `MetaAdsInsightsClient` and the typed `MetaAdsInsightsSteps` factories. The examples return each successful result and fail on other terminal branches. Transport failures, rate limits, and transient Graph API responses retry under the manifest policy.

## Run and verify

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its server address. From this directory, build the package, replay all Go scenarios, and run the five example Flows against a local Meta HTTP fixture.

```sh
./gradlew --include-build ../../../../sdkjava build dexDevTest
```

To run the Worker with a Meta connection, supply the hosted project's configuration in the Worker environment. [Java SDK configuration](../../../../sdkjava/README.md)

```sh
./gradlew --include-build ../../../../sdkjava metaAdsInsightsWorker
```

Generate FDG 2.0 and run application lint for each Flow.

```sh
for flow in GetAd ListAds ListAdSets ListCampaigns GetInsights; do
  dexcli visualize "examples/io/superdurable/dexconnectors/metaadsinsights/${flow}Flow.java" \
    --language java --flow "JavaMetaAdsInsights${flow}" --schema-version 2.0 \
    --lint app --open=false --json --out "/tmp/meta-ads-java-${flow}"
done
```
