// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lingxing;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/lingxing/scenarios.json",
        "https://openapi.lingxing.com",
        "lingxing",
        "listStores",
        "REDACTED_APP_SECRET",
        "listStores-defect",
        "");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    LingxingClient client =
        new LingxingClient(
            "https://openapi.lingxing.com",
            c ->
                new LingxingCredentials(
                    new SecretString("REDACTED-APP-ID1"), credentials.resolve(c)),
            transport,
            limit,
            java.time.Clock.fixed(
                java.time.Instant.parse(scenario.path("fixedClock").asText("2026-11-12T10:00:00Z")),
                java.time.ZoneOffset.UTC));
    JsonNode input = scenario.required("input");
    return client
        .listStores()
        .invoke(call, LingxingClient.JSON.treeToValue(input, ListStoresInput.class));
  }
}
