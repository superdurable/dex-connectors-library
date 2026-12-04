// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.agora;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/agora/scenarios.json",
                "https://api.agora.io",
                "agora",
                "listRunningAgents",
                "customer-secret",
                "listRunningAgents-defect",
                "listRunningAgents-oversized");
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
        AgentDirectory.ListRunningAgentsOperation operation =
                new AgentDirectory.ListRunningAgentsOperation(
                        "https://api.agora.io",
                        callContext ->
                                new AgentDirectory.Credentials(
                                        "1234567890abcdef1234567890abcdef",
                                        "customer-id",
                                        credentials.resolve(callContext)),
                        transport,
                        limit);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"),
                                AgentDirectory.ListRunningAgentsInput.class));
    }

    @org.junit.jupiter.api.Test
    void rejectsInvalidEndpointBeforeDispatch() {
        for (String endpoint :
                java.util.Arrays.asList(
                        "https://api.agora.io/x",
                        "https://api.agora.io/x/../",
                        "https://user@api.agora.io",
                        "https://api.agora.io?secret=test")) {
            org.junit.jupiter.api.Assertions.assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            new AgentDirectory.ListRunningAgentsOperation(
                                    endpoint,
                                    call -> null,
                                    request -> {
                                        throw new AssertionError("unexpected dispatch");
                                    },
                                    65536));
        }
    }
}
