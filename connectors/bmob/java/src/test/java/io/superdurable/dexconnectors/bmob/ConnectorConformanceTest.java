// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bmob;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/bmob/scenarios.json",
                "https://bmob.example",
                "bmob",
                "countClassObjects",
                "test-bmob-app",
                "countClassObjects-defect",
                "countClassObjects-oversized");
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
        ClassCount.CountClassObjectsOperation operation =
                new ClassCount.CountClassObjectsOperation(
                        callContext ->
                                new ClassCount.Credentials(
                                        credentials.resolve(callContext),
                                        new SecretString("test-bmob-rest-key")),
                        "https://bmob.example",
                        transport,
                        limit);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"), ClassCount.CountClassObjectsInput.class));
    }
}
