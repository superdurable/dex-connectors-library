// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.metaadsinsights;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.util.Arrays;
import java.util.HashSet;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super("../../../../conformance/connectors/meta/ads-insights/scenarios.json", "https://graph.facebook.com/v25.0",
                "meta-ads-insights", new HashSet<>(Arrays.asList("getAd", "listAds", "listAdSets", "listCampaigns", "getInsights")),
                "test-marketing-token", "", "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario,
            CredentialProvider<SecretString> credentials, ProviderHttpTransport transport,
            int limit) throws Exception {
        MetaAdsInsightsClient client = new MetaAdsInsightsClient(credentials, "https://graph.facebook.com/v25.0", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getAd":
                return client.getAd().invoke(
                        call, MetaAdsInsightsClient.JSON.treeToValue(input, GetAdInput.class));
            case "listAds":
                return client.listAds().invoke(
                        call, MetaAdsInsightsClient.JSON.treeToValue(input, ListMarketingObjectsInput.class));
            case "listAdSets":
                return client.listAdSets().invoke(
                        call, MetaAdsInsightsClient.JSON.treeToValue(input, ListMarketingObjectsInput.class));
            case "listCampaigns":
                return client.listCampaigns().invoke(
                        call, MetaAdsInsightsClient.JSON.treeToValue(input, ListMarketingObjectsInput.class));
            case "getInsights":
                return client.getInsights().invoke(
                        call, MetaAdsInsightsClient.JSON.treeToValue(input, GetInsightsInput.class));
            default:
                throw new AssertionError("Unknown Meta Ads Insights operation");
        }
    }
}
