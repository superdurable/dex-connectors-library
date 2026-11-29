// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lixinger;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/lixinger/scenarios.json",
                "https://open.lixinger.com",
                "lixinger",
                "listStockCompanies",
                "private-test-token",
                "listStockCompanies-missingToken",
                "listStockCompanies-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        LixingerClient client = new LixingerClient(credentials, transport, limit);
        return client.listStockCompanies()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), ListStockCompaniesInput.class));
    }
}
