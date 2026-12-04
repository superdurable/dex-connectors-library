// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fastgpt;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/fastgpt/scenarios.json",
                "https://cloud.fastgpt.cn",
                "fastgpt",
                "getDatasetDetails",
                "private-test-key",
                "getDatasetDetails-missing-key",
                "getDatasetDetails-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        FastGPTClient client =
                new FastGPTClient(
                        credentials,
                        "https://cloud.fastgpt.cn",
                        transport,
                        scenario.path("name").asText().endsWith("-oversize") ? 8 : limit);
        return client.getDatasetDetails()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), GetDatasetDetailsInput.class));
    }
}
