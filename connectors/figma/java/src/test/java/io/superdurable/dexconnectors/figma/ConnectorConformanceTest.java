// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.figma;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/figma/scenarios.json",
                "https://api.figma.com",
                "figma",
                new HashSet<>(Arrays.asList("getFile", "getFileComments", "getFileNodes")),
                "test-secret-key",
                "getFile-missing-token",
                "getFileComments-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        FigmaClient client =
                new FigmaClient(credentials, "https://api.figma.com/v1", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getFile":
                return client.getFile()
                        .invoke(call, FigmaClient.JSON.treeToValue(input, GetFileInput.class));
            case "getFileComments":
                return client.getFileComments()
                        .invoke(
                                call,
                                FigmaClient.JSON.treeToValue(input, GetFileCommentsInput.class));
            case "getFileNodes":
                return client.getFileNodes()
                        .invoke(call, FigmaClient.JSON.treeToValue(input, GetFileNodesInput.class));
            default:
                throw new AssertionError("Unknown Figma operation");
        }
    }
}
