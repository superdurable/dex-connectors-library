// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.emq;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/emq/scenarios.json",
                "https://platform.example.test",
                "emq",
                "listDeployments",
                "test-platform-secret",
                "listDeployments-missing-key",
                "listDeployments-oversize");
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
        if ("listDeployments-oversize".equals(scenario.path("name").asText())) limit = 64;
        DeploymentDirectory.ListDeploymentsOperation operation =
                new DeploymentDirectory.ListDeploymentsOperation(
                        "https://platform.example.test/public_api/v1",
                        callContext ->
                                new DeploymentDirectory.Credentials(
                                        new SecretString("test-platform-key"),
                                        credentials.resolve(callContext)),
                        transport,
                        limit);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"),
                                DeploymentDirectory.ListDeploymentsInput.class));
    }

    @org.junit.jupiter.api.Test
    void rejectsInvalidEndpointBeforeDispatch() {
        for (String endpoint :
                java.util.Arrays.asList(
                        "https://host/public_api/v1/",
                        "https://host/other",
                        "https://host/x/../public_api/v1",
                        "http://127.0.0.2/public_api/v1",
                        "https://user@host/public_api/v1",
                        "https://host/%70ublic_api/v1")) {
            org.junit.jupiter.api.Assertions.assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            new DeploymentDirectory.ListDeploymentsOperation(
                                    endpoint,
                                    call -> null,
                                    request -> {
                                        throw new AssertionError("unexpected dispatch");
                                    },
                                    65536));
        }
    }

    @org.junit.jupiter.api.Test
    void rejectsExcessiveResponseLimit() {
        org.junit.jupiter.api.Assertions.assertThrows(
                IllegalArgumentException.class,
                () ->
                        new DeploymentDirectory.ListDeploymentsOperation(
                                "https://host/public_api/v1",
                                call -> null,
                                request -> {
                                    throw new AssertionError("unexpected dispatch");
                                },
                                (16 << 20) + 1));
    }
}
