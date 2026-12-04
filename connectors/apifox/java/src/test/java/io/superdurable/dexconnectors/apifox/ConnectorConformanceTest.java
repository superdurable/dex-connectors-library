// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.apifox;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/apifox/scenarios.json",
                "https://api.apifox.com",
                "apifox",
                "getProjectAPISummary",
                "test-secret",
                "getProjectAPISummary-missing-key",
                "getProjectAPISummary-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        ApifoxClient client =
                new ApifoxClient(credentials, "https://api.apifox.com", transport, limit);
        return client.getProjectAPISummary()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(
                                        scenario.get("input"), GetProjectAPISummaryInput.class));
    }
}
