// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.enlvon;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/enlvon/scenarios.json",
                "https://enlvon.com",
                "enlvon",
                "searchPolicies",
                "enl_test-secret",
                "searchPolicies-missing-credentials",
                "searchPolicies-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        EnlvonClient client =
                new EnlvonClient(
                        credentials,
                        transport,
                        scenario.path("name").asText().equals("searchPolicies-oversize")
                                ? 5
                                : limit);
        return client.searchPolicies()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), SearchPoliciesInput.class));
    }
}
