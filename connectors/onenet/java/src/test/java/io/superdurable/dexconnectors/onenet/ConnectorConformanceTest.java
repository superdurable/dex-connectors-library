// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onenet;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/onenet/scenarios.json",
        "https://iot-api.heclouds.com",
        "onenet",
        "queryDeviceDetail",
        "dGVzdC1hY2Nlc3Mta2V5",
        "",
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
    OneNetClient client =
        new OneNetClient(
            "https://iot-api.heclouds.com",
            c -> new OneNetCredentials("130037", credentials.resolve(c), "demo123"),
            transport,
            scenario.path("name").asText().equals("queryDeviceDetail-oversized") ? 5 : limit,
            java.time.Clock.fixed(
                java.time.Instant.parse(scenario.path("fixedClock").asText("2026-01-01T00:00:00Z")),
                java.time.ZoneOffset.UTC));
    JsonNode input = scenario.required("input");
    return client
        .queryDeviceDetail()
        .invoke(call, OneNetClient.JSON.treeToValue(input, QueryDeviceDetailInput.class));
  }
}
