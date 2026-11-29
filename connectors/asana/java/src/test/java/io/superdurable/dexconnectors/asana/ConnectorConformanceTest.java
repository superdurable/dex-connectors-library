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
                new HashSet<>(Arrays.asList("getTask", "listTasks", "updateTask")),
                "asana-access-token",
                "",
                "");
    }

    @Override
    protected boolean isMutationScenario(String operation) {
        return Arrays.asList("createTask", "addComment").contains(operation);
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
            case "updateTask":
                UpdateTaskInput update = AsanaClient.JSON.treeToValue(input, UpdateTaskInput.class);
                Mutation<UpdateTaskInput, UpdateTaskOutput> operation = client.updateTask();
                String key = operation.idempotencyKey(call.getId(), update);
                org.junit.jupiter.api.Assertions.assertEquals(
                        scenario.required("idempotencyKey").asText(), key);
                MutationAttempt<UpdateTaskOutput> result =
                        operation.invoke(RecordedMutationCall.withProviderKey(call, key), update);
                org.junit.jupiter.api.Assertions.assertNotEquals(
                        MutationAttempt.Kind.UNCERTAIN, result.getKind());
                if (result.getKind() == MutationAttempt.Kind.RETRY)
                    return QueryAttempt.retry(result.getFailure(), result.getRetryAfter());
                if (!result.getReceipt().getCallId().isEmpty())
                    org.junit.jupiter.api.Assertions.assertEquals(
                            key, result.getReceipt().getIdempotencyKey());
                return QueryAttempt.branch(
                        result.getBranch(),
                        result.getValue(),
                        result.getReceipt(),
                        result.getFailure());
            default:
                throw new AssertionError("unknown operation");
        }
    }
}
