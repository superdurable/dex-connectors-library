// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.variflight;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/variflight/scenarios.json",
        "https://open-al.variflight.com",
        "variflight",
        "getFlightStatus",
        "test-secret",
        "getFlightStatus-missing-key",
        "getFlightStatus-oversize");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    VariFlightClient client =
        new VariFlightClient(
            ignored ->
                new VariFlightCredentials(
                    new SecretString("test-app"), new SecretString("test-secret")),
            transport,
            limit);
    return client
        .getFlightStatus()
        .invoke(
            call,
            new ObjectMapper().treeToValue(scenario.get("input"), GetFlightStatusInput.class));
  }
}
