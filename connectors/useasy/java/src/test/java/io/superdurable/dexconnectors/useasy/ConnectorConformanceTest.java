// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.useasy;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/useasy/scenarios.json",
        "https://openapi.useasy.cn",
        "useasy",
        "listAgents",
        "private-test-key",
        "listAgents-defect",
        "listAgents-oversized");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    UseasyClient client =
        new UseasyClient(
            "https://openapi.useasy.cn",
            c -> new UseasyCredentials(new SecretString("1011"), credentials.resolve(c)),
            transport,
            limit,
            java.time.Clock.fixed(
                java.time.Instant.ofEpochSecond(1731510000), java.time.ZoneOffset.UTC),
            () -> 123456);
    JsonNode input = scenario.required("input");
    return client
        .listAgents()
        .invoke(call, UseasyClient.JSON.treeToValue(input, ListAgentsInput.class));
  }
}
