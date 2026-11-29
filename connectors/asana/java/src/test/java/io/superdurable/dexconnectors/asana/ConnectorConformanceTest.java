// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.MutationScenarios;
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
                new HashSet<>(
                        Arrays.asList(
                                "getTask", "listTasks", "updateTask", "createTask", "addComment")),
                "asana-access-token",
                "",
                "");
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            java.util.function.IntSupplier attempted,
            java.util.function.IntSupplier sent)
            throws Exception {
        AsanaClient client =
                new AsanaClient(credentials, "https://app.asana.com/api/1.0", transport, 4194304);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "updateTask":
                MutationScenarios.replay(
                        client.updateTask(),
                        call,
                        AsanaClient.JSON.treeToValue(input, UpdateTaskInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createTask":
                MutationScenarios.replay(
                        client.createTask(),
                        call,
                        AsanaClient.JSON.treeToValue(input, CreateTaskInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "addComment":
                MutationScenarios.replay(
                        client.addComment(),
                        call,
                        AsanaClient.JSON.treeToValue(input, AddCommentInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            default:
                return false;
        }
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
