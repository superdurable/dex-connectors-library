// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../../conformance/connectors/doist/todoist/scenarios.json",
        "https://api.todoist.com",
        "todoist",
        new java.util.HashSet<>(
            java.util.Arrays.asList(
                "getTask",
                "listTasks",
                "deleteTask",
                "closeTask",
                "reopenTask",
                "updateTaskContent",
                "createTask")),
        "todoist-test-token-never-persist",
        "",
        "");
  }

  @Override
  protected boolean includesOperation(String op) {
    return "getTask".equals(op)
        || "listTasks".equals(op)
        || "deleteTask".equals(op)
        || "updateTaskContent".equals(op)
        || "createTask".equals(op)
        || "closeTask".equals(op)
        || "reopenTask".equals(op);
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
    String operation = scenario.required("operation").asText();
    TodoistClient client =
        new TodoistClient(
            "https://api.todoist.com/api/v1",
            c -> new TodoistCredentials(credentials.resolve(c)),
            transport,
            1 << 20);
    switch (operation) {
      case "deleteTask":
        io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
            client.deleteTask(),
            call,
            TodoistClient.JSON.treeToValue(scenario.required("input"), DeleteTaskInput.class),
            scenario,
            attempted,
            sent);
        return true;
      case "closeTask":
        io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
            client.closeTask(),
            call,
            TodoistClient.JSON.treeToValue(scenario.required("input"), CloseTaskInput.class),
            scenario,
            attempted,
            sent);
        return true;
      case "updateTaskContent":
        io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
            client.updateTaskContent(),
            call,
            TodoistClient.JSON.treeToValue(
                scenario.required("input"), UpdateTaskContentInput.class),
            scenario,
            attempted,
            sent);
        return true;
      case "createTask":
        io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
            client.createTask(),
            call,
            TodoistClient.JSON.treeToValue(scenario.required("input"), CreateTaskInput.class),
            scenario,
            attempted,
            sent);
        return true;
      case "reopenTask":
        io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
            client.reopenTask(),
            call,
            TodoistClient.JSON.treeToValue(scenario.required("input"), ReopenTaskInput.class),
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
    TodoistClient client =
        new TodoistClient(
            "https://api.todoist.com/api/v1",
            c -> new TodoistCredentials(credentials.resolve(c)),
            transport,
            limit);
    JsonNode input = scenario.required("input");
    switch (scenario.required("operation").asText()) {
      case "getTask":
        return client
            .getTask()
            .invoke(call, TodoistClient.JSON.treeToValue(input, GetTaskInput.class));
      case "listTasks":
        return client
            .listTasks()
            .invoke(call, TodoistClient.JSON.treeToValue(input, ListTasksInput.class));
      default:
        throw new AssertionError("Unknown Todoist query");
    }
  }
}
