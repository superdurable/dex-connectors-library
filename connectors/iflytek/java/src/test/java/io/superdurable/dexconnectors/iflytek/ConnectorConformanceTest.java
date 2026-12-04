// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.iflytek;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/iflytek/scenarios.json",
                "https://iflytek.example",
                "iflytek",
                "createChatCompletion",
                "spark-test-password",
                "",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> keys,
            ProviderHttpTransport http,
            int limit)
            throws Exception {
        SparkChat.CreateChatCompletionOperation query =
                new SparkChat.CreateChatCompletionOperation(
                        "https://iflytek.example",
                        "lite",
                        512,
                        keys,
                        http,
                        scenario.path("name").asText().contains("-oversized") ? 16 : 131072);
        return query.invoke(
                call,
                SparkChat.JSON.treeToValue(scenario.get("input"), CreateChatCompletionInput.class));
    }
}
