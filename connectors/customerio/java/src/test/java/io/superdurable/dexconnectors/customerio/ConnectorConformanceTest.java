// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/customerio/scenarios.json",
                "https://api.customer.io",
                "customerio",
                new HashSet<>(
                        Arrays.asList(
                                "getCustomersByEmail",
                                "getCampaign",
                                "listCampaigns",
                                "getCampaignMetrics")),
                "sample-customerio-private-key",
                "listCampaigns-defect",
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
        CustomerioClient client =
                new CustomerioClient(credentials, "https://api.customer.io", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getCustomersByEmail":
                return client.getCustomersByEmail()
                        .invoke(
                                call,
                                CustomerioClient.JSON.treeToValue(
                                        input, GetCustomersByEmailInput.class));
            case "getCampaign":
                return client.getCampaign()
                        .invoke(
                                call,
                                CustomerioClient.JSON.treeToValue(input, GetCampaignInput.class));
            case "listCampaigns":
                return client.listCampaigns()
                        .invoke(
                                call,
                                CustomerioClient.JSON.treeToValue(input, ListCampaignsInput.class));
            case "getCampaignMetrics":
                return client.getCampaignMetrics()
                        .invoke(
                                call,
                                CustomerioClient.JSON.treeToValue(
                                        input, GetCampaignMetricsInput.class));
            default:
                throw new AssertionError("Unrecognized Customer.io query");
        }
    }
}
