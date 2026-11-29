// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/asana/scenarios.json",
                "https://app.asana.com/api/1.0",
                "asana",
                new HashSet<>(Arrays.asList("getTask", "listTasks")),
                "asana-access-token",
                "",
                "");
    }

    @Override
    protected boolean isMutationScenario(String operation) {
        return Arrays.asList("createTask", "updateTask", "addComment").contains(operation);
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        AsanaClient client =
                new AsanaClient(credentials, "https://app.asana.com/api/1.0", transport, 4194304);
        JsonNode input = scenario.required("input");
        switch (scenario.path("operation").asText()) {
            case "getTask":
                return client.getTask()
                        .invoke(call, AsanaClient.JSON.treeToValue(input, GetTaskInput.class));
            case "listTasks":
                return client.listTasks()
                        .invoke(call, AsanaClient.JSON.treeToValue(input, ListTasksInput.class));
            default:
                throw new AssertionError("unknown operation");
        }
    }
}
