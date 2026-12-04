// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.conformance.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;
import java.util.function.IntSupplier;

class ActionConnectorConformanceTest extends QueryScenarios {
    static final Set<String> OPERATIONS =
            new HashSet<>(
                    Arrays.asList(
                            "archiveProject",
                            "unarchiveProject",
                            "trashProject",
                            "pinMessage",
                            "unpinMessage",
                            "trashMessage",
                            "completeTodo",
                            "uncompleteTodo",
                            "trashTodo",
                            "trashTodoList",
                            "trashScheduleEntry",
                            "repositionTodo",
                            "repositionTodoList",
                            "updateProject",
                            "updateTodoList",
                            "updateMessage",
                            "publishMessage",
                            "grantProjectAccess",
                            "revokeProjectAccess",
                            "updateTodo",
                            "updateScheduleEntry",
                            "createProject",
                            "createTodoList",
                            "createTodo",
                            "createMessage",
                            "createScheduleEntry",
                            "enrollPerson"));
    private static final ObjectMapper JSON = new ObjectMapper();

    ActionConnectorConformanceTest() {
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
    protected boolean includesOperation(String name) {
        return OPERATIONS.contains(name);
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit) {
        throw new AssertionError("Unexpected Query");
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> token,
            ProviderHttpTransport transport,
            IntSupplier attempted,
            IntSupplier sent)
            throws Exception {
        String name = scenario.required("name").asText();
        ResourceActions actions =
                new ResourceActions(
                        current ->
                                new BasecampCredentials(
                                        "synthetic-client",
                                        new SecretString("synthetic-secret"),
                                        token.resolve(current),
                                        new SecretString(
                                                name.endsWith("-credential-missing")
                                                        ? ""
                                                        : "synthetic-refresh")),
                        "https://3.basecampapi.com",
                        transport,
                        name.endsWith("-ack-too-large") ? 16 : 1 << 20);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "archiveProject":
                MutationScenarios.replay(
                        actions.archiveProject(),
                        call,
                        JSON.treeToValue(input, GetProjectInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "unarchiveProject":
                MutationScenarios.replay(
                        actions.unarchiveProject(),
                        call,
                        JSON.treeToValue(input, GetProjectInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "trashProject":
                MutationScenarios.replay(
                        actions.trashProject(),
                        call,
                        JSON.treeToValue(input, GetProjectInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "pinMessage":
                MutationScenarios.replay(
                        actions.pinMessage(),
                        call,
                        JSON.treeToValue(input, GetMessageInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "unpinMessage":
                MutationScenarios.replay(
                        actions.unpinMessage(),
                        call,
                        JSON.treeToValue(input, GetMessageInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "trashMessage":
                MutationScenarios.replay(
                        actions.trashMessage(),
                        call,
                        JSON.treeToValue(input, GetMessageInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "completeTodo":
                MutationScenarios.replay(
                        actions.completeTodo(),
                        call,
                        JSON.treeToValue(input, GetTodoInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "uncompleteTodo":
                MutationScenarios.replay(
                        actions.uncompleteTodo(),
                        call,
                        JSON.treeToValue(input, GetTodoInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "trashTodo":
                MutationScenarios.replay(
                        actions.trashTodo(),
                        call,
                        JSON.treeToValue(input, GetTodoInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "trashTodoList":
                MutationScenarios.replay(
                        actions.trashTodoList(),
                        call,
                        JSON.treeToValue(input, GetTodoListInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "trashScheduleEntry":
                MutationScenarios.replay(
                        actions.trashScheduleEntry(),
                        call,
                        JSON.treeToValue(input, GetScheduleEntryInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "repositionTodo":
                MutationScenarios.replay(
                        actions.repositionTodo(),
                        call,
                        JSON.treeToValue(input, RepositionTodoInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "repositionTodoList":
                MutationScenarios.replay(
                        actions.repositionTodoList(),
                        call,
                        JSON.treeToValue(input, RepositionTodoListInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "updateProject":
                MutationScenarios.replay(
                        actions.updateProject(),
                        call,
                        JSON.treeToValue(input, UpdateProjectInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "updateTodoList":
                MutationScenarios.replay(
                        actions.updateTodoList(),
                        call,
                        JSON.treeToValue(input, UpdateTodoListInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "updateMessage":
                MutationScenarios.replay(
                        actions.updateMessage(),
                        call,
                        JSON.treeToValue(input, UpdateMessageInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "publishMessage":
                MutationScenarios.replay(
                        actions.publishMessage(),
                        call,
                        JSON.treeToValue(input, GetMessageInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "grantProjectAccess":
                MutationScenarios.replay(
                        actions.grantProjectAccess(),
                        call,
                        JSON.treeToValue(input, ProjectPersonAccessInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "revokeProjectAccess":
                MutationScenarios.replay(
                        actions.revokeProjectAccess(),
                        call,
                        JSON.treeToValue(input, ProjectPersonAccessInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "updateTodo":
                MutationScenarios.replay(
                        actions.updateTodo(),
                        call,
                        JSON.treeToValue(input, UpdateTodoInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "updateScheduleEntry":
                MutationScenarios.replay(
                        actions.updateScheduleEntry(),
                        call,
                        JSON.treeToValue(input, UpdateScheduleEntryInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "createProject":
                MutationScenarios.replay(
                        actions.createProject(),
                        call,
                        JSON.treeToValue(input, CreateProjectInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "createTodoList":
                MutationScenarios.replay(
                        actions.createTodoList(),
                        call,
                        JSON.treeToValue(input, CreateTodoListInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "createTodo":
                MutationScenarios.replay(
                        actions.createTodo(),
                        call,
                        JSON.treeToValue(input, CreateTodoInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "createMessage":
                MutationScenarios.replay(
                        actions.createMessage(),
                        call,
                        JSON.treeToValue(input, CreateMessageInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "createScheduleEntry":
                MutationScenarios.replay(
                        actions.createScheduleEntry(),
                        call,
                        JSON.treeToValue(input, CreateScheduleEntryInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            case "enrollPerson":
                MutationScenarios.replay(
                        actions.enrollPerson(),
                        call,
                        JSON.treeToValue(input, EnrollPersonInput.class),
                        scenario,
                        attempted,
                        sent);
                break;
            default:
                throw new AssertionError(name);
        }
        return true;
    }
}
