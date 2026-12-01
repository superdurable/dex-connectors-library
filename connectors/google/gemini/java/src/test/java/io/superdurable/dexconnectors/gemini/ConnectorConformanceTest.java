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
      new HashSet<>(
          Arrays.asList(
              "generateContent",
              "listFileSearchStores",
              "getFileSearchStore",
              "createFileSearchStore",
              "deleteFileSearchStore"));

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
  protected boolean replayMutation(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      java.util.function.IntSupplier attempted,
      java.util.function.IntSupplier sent)
      throws Exception {
    GeminiClient client = new GeminiClient("", credentials, transport, 1 << 20);
    String op = scenario.required("operation").asText();
    JsonNode input = scenario.required("input");
    if (op.equals("createFileSearchStore"))
      io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
          client.createFileSearchStore(),
          call,
          GeminiClient.JSON.treeToValue(input, CreateFileSearchStoreInput.class),
          scenario,
          attempted,
          sent);
    else if (op.equals("deleteFileSearchStore"))
      io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
          client.deleteFileSearchStore(),
          call,
          GeminiClient.JSON.treeToValue(input, DeleteFileSearchStoreInput.class),
          scenario,
          attempted,
          sent);
    else return false;
    return true;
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
    if (scenario.required("operation").asText().equals("generateContent"))
      return client
          .generateContent()
          .invoke(call, GeminiClient.JSON.treeToValue(input, GenerateContentRequest.class));
    if (scenario.required("operation").asText().equals("listFileSearchStores"))
      return client
          .listFileSearchStores()
          .invoke(call, GeminiClient.JSON.treeToValue(input, ListFileSearchStoresInput.class));
    return client
        .getFileSearchStore()
        .invoke(call, GeminiClient.JSON.treeToValue(input, GetFileSearchStoreInput.class));
  }
}
