// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bocha;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/bocha/scenarios.json",
                "https://api.bochaai.com",
                "bocha",
                "searchWeb",
                "test-bocha-key",
                "searchWeb-defect",
                "searchWeb-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        BochaClient client = new BochaClient(credentials, transport, limit);
        return client.searchWeb()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), SearchWebInput.class));
    }
}
