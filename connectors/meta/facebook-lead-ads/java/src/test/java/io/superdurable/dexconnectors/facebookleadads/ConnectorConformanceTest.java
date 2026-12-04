// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../../conformance/connectors/meta/facebook-lead-ads/scenarios.json",
                "https://graph.facebook.com/v25.0",
                "facebook-lead-ads",
                new HashSet<>(Arrays.asList("getLead", "listLeadForms", "listLeads")),
                "test-page-token",
                "",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        String name = scenario.required("name").asText();
        FacebookLeadAdsClient client =
                new FacebookLeadAdsClient(
                        name.endsWith("-invalidKey")
                                ? ignored -> new SecretString("invalid\nkey")
                                : credentials,
                        "https://graph.facebook.com/v25.0",
                        transport,
                        name.endsWith("-smallLimit") ? 16 : limit);
        JsonNode input = scenario.required("input");
        switch (scenario.path("operation").asText()) {
            case "getLead":
                return client.getLead()
                        .invoke(
                                call,
                                FacebookLeadAdsClient.JSON.treeToValue(input, GetLeadInput.class));
            case "listLeadForms":
                return client.listLeadForms()
                        .invoke(
                                call,
                                FacebookLeadAdsClient.JSON.treeToValue(
                                        input, ListLeadFormsInput.class));
            case "listLeads":
                return client.listLeads()
                        .invoke(
                                call,
                                FacebookLeadAdsClient.JSON.treeToValue(
                                        input, ListLeadsInput.class));
            default:
                throw new AssertionError("unknown operation");
        }
    }
}
