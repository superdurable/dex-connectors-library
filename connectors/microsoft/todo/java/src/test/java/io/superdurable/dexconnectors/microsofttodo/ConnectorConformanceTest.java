// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.util.Arrays;
import java.util.HashSet;

class ConnectorConformanceTest extends QueryScenarios {
  static final String FIXTURE = "../../../../conformance/connectors/microsoft/todo/scenarios.json";

  ConnectorConformanceTest() {
    super(FIXTURE, TodoClient.ORIGIN + TodoClient.VERSION_PATH, "microsoft-todo",
        new HashSet<>(Arrays.asList("listTaskLists", "listTasks", "getTaskList", "getTask",
            "listLinkedResources", "getLinkedResource")),
        "sample-access-token", "listTaskLists-defect", "");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario,
      CredentialProvider<SecretString> credential, ProviderHttpTransport requests, int limit) throws Exception {
    TodoClient client = new TodoClient(limit, request -> new TodoCredentials(credential.resolve(request),
        new SecretString("sample-refresh-token"), "sample-client-id", new SecretString("sample-client-secret")),
        requests, requests);
    JsonNode input = scenario.required("input");
    switch (scenario.required("operation").asText()) {
      case "listTaskLists": return client.listTaskLists().invoke(call, TodoClient.JSON.treeToValue(input, ListTaskListsInput.class));
      case "listTasks": return client.listTasks().invoke(call, TodoClient.JSON.treeToValue(input, ListTasksInput.class));
      case "getTaskList": return client.getTaskList().invoke(call, TodoClient.JSON.treeToValue(input, GetTaskListInput.class));
      case "getTask": return client.getTask().invoke(call, TodoClient.JSON.treeToValue(input, GetTaskInput.class));
      case "listLinkedResources": return client.listLinkedResources().invoke(call, TodoClient.JSON.treeToValue(input, ListLinkedResourcesInput.class));
      case "getLinkedResource": return client.getLinkedResource().invoke(call, TodoClient.JSON.treeToValue(input, GetLinkedResourceInput.class));
      default: throw new IllegalArgumentException("Unknown Microsoft To Do operation");
    }
  }
}
