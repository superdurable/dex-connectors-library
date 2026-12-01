// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
  private static final Set<String> OPERATIONS =
      new HashSet<>(Arrays.asList("listFileSearchStores", "getFileSearchStore"));

  ConnectorConformanceTest() {
    super(
        "../../../../conformance/connectors/google/gemini/scenarios.json",
        "https://generativelanguage.googleapis.com",
        "gemini",
        OPERATIONS,
        "AIzaSENTINEL-test-key_0123456789",
        "",
        "");
  }

  @Override
  protected boolean includesOperation(String op) {
    return OPERATIONS.contains(op);
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    GeminiClient client = new GeminiClient("", credentials, transport, limit);
    JsonNode input = scenario.required("input");
    if (scenario.required("operation").asText().equals("listFileSearchStores"))
      return client
          .listFileSearchStores()
          .invoke(call, GeminiClient.JSON.treeToValue(input, ListFileSearchStoresInput.class));
    return client
        .getFileSearchStore()
        .invoke(call, GeminiClient.JSON.treeToValue(input, GetFileSearchStoreInput.class));
  }
}
