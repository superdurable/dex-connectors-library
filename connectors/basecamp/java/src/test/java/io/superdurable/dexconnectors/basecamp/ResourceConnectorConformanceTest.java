// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ResourceConnectorConformanceTest extends QueryScenarios {
    private static final Set<String> OPERATIONS =
            new HashSet<>(
                    Arrays.asList(
                            "listProjects",
                            "getProject",
                            "listTodos",
                            "getTodo",
                            "listPeople",
                            "listProjectPeople",
                            "getPerson",
                            "listTodoLists",
                            "getTodoList",
                            "listMessages",
                            "getMessage",
                            "listScheduleEntries",
                            "getScheduleEntry"));
    private static final ObjectMapper JSON = new ObjectMapper();

    ResourceConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/basecamp/scenarios.json",
                "https://3.basecampapi.com",
                "basecamp",
                OPERATIONS,
                "test-basecamp-token",
                "",
                "");
    }

    @Override
    protected boolean includesOperation(String operation) {
        return OPERATIONS.contains(operation);
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> token,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        ResourceQueries queries =
                new ResourceQueries(
                        current ->
                                new BasecampCredentials(
                                        "synthetic-client-id",
                                        new SecretString("synthetic-secret"),
                                        token.resolve(current),
                                        new SecretString("refresh-token")),
                        "https://3.basecampapi.com",
                        transport,
                        limit);
        JsonNode input = scenario.get("input");
        switch (scenario.get("operation").asText()) {
            case "listProjects":
                return queries.listProjects()
                        .invoke(call, JSON.treeToValue(input, ListProjectsInput.class));
            case "getProject":
                return queries.getProject()
                        .invoke(call, JSON.treeToValue(input, GetProjectInput.class));
            case "listTodos":
                return queries.listTodos()
                        .invoke(call, JSON.treeToValue(input, ListTodosInput.class));
            case "getTodo":
                return queries.getTodo().invoke(call, JSON.treeToValue(input, GetTodoInput.class));
            case "listPeople":
                return queries.listPeople()
                        .invoke(call, JSON.treeToValue(input, ListPeopleInput.class));
            case "listProjectPeople":
                return queries.listProjectPeople()
                        .invoke(call, JSON.treeToValue(input, ListProjectPeopleInput.class));
            case "getPerson":
                return queries.getPerson()
                        .invoke(call, JSON.treeToValue(input, GetPersonInput.class));
            case "listTodoLists":
                return queries.listTodoLists()
                        .invoke(call, JSON.treeToValue(input, ListTodoListsInput.class));
            case "getTodoList":
                return queries.getTodoList()
                        .invoke(call, JSON.treeToValue(input, GetTodoListInput.class));
            case "listMessages":
                return queries.listMessages()
                        .invoke(call, JSON.treeToValue(input, ListMessagesInput.class));
            case "getMessage":
                return queries.getMessage()
                        .invoke(call, JSON.treeToValue(input, GetMessageInput.class));
            case "listScheduleEntries":
                return queries.listScheduleEntries()
                        .invoke(call, JSON.treeToValue(input, ListScheduleEntriesInput.class));
            case "getScheduleEntry":
                return queries.getScheduleEntry()
                        .invoke(call, JSON.treeToValue(input, GetScheduleEntryInput.class));
            default:
                throw new AssertionError(scenario.get("operation"));
        }
    }
}
