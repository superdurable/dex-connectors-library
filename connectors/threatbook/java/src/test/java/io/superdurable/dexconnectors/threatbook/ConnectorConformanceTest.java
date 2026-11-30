// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.threatbook;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/threatbook/scenarios.json",
        "https://api.threatbook.cn",
        "threatbook",
        "checkIPReputation",
        "test-secret",
        "checkIPReputation-defect",
        "checkIPReputation-oversized");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    ThreatBookClient client =
        new ThreatBookClient(
            c -> new ThreatBookCredentials(credentials.resolve(c)), transport, limit);
    JsonNode input = scenario.required("input");
    return client
        .checkIPReputation()
        .invoke(call, ThreatBookClient.JSON.treeToValue(input, CheckIPReputationInput.class));
  }
}
