// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.azuredevops;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../../conformance/connectors/microsoft/azure-devops/scenarios.json",
                "https://dev.azure.com/example",
                "azure-devops",
                new HashSet<>(Arrays.asList("getWorkItem", "listProjects", "queryWorkItems")),
                "test-token",
                "listProjects-defect",
                "listProjects-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        AzureDevOpsClient client =
                new AzureDevOpsClient(
                        credentials, "https://dev.azure.com/example", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getWorkItem":
                return client.getWorkItem()
                        .invoke(
                                call,
                                AzureDevOpsClient.JSON.treeToValue(input, GetWorkItemInput.class));
            case "listProjects":
                return client.listProjects()
                        .invoke(
                                call,
                                AzureDevOpsClient.JSON.treeToValue(input, ListProjectsInput.class));
            case "queryWorkItems":
                return client.queryWorkItems()
                        .invoke(
                                call,
                                AzureDevOpsClient.JSON.treeToValue(
                                        input, QueryWorkItemsInput.class));
            default:
                throw new AssertionError("Unknown Azure DevOps operation");
        }
    }
}
