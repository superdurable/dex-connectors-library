// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihu;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/zhihu/scenarios.json",
                "https://developer.zhihu.com",
                "zhihu",
                "listQuotas",
                "secretTestToken",
                "listQuotas-defect",
                "listQuotas-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        if (scenario.path("name").asText().endsWith("-smallLimit")) limit = 16;
        QuotaList.ListQuotasOperation operation =
                new QuotaList.ListQuotasOperation(
                        credentials,
                        "https://developer.zhihu.com",
                        transport,
                        limit,
                        java.time.Clock.fixed(
                                java.time.Instant.parse(scenario.path("fixedClock").asText()),
                                java.time.ZoneOffset.UTC));
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(scenario.get("input"), QuotaList.ListQuotasInput.class));
    }
}
