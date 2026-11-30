// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tuya;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/tuya/scenarios.json",
        "https://openapi.tuyacn.com",
        "tuya",
        "getDeviceDetails",
        "sample-client-secret",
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
    TuyaClient client =
        new TuyaClient(
            "https://openapi.tuyacn.com",
            c -> new TuyaCredentials(new SecretString("sample-client-id"), credentials.resolve(c)),
            transport,
            scenario.path("name").asText().equals("getDeviceDetails-oversize") ? 8 : limit,
            java.time.Clock.fixed(
                java.time.Instant.parse(scenario.path("fixedClock").asText("2026-01-01T00:00:00Z")),
                java.time.ZoneOffset.UTC),
            nonces(scenario));
    JsonNode input = scenario.required("input");
    return client
        .getDeviceDetails()
        .invoke(call, TuyaClient.JSON.treeToValue(input, GetDeviceDetailsInput.class));
  }

  private static java.util.function.Supplier<byte[]> nonces(JsonNode scenario) {
    java.util.Iterator<JsonNode> exchanges = scenario.required("exchanges").elements();
    return () -> {
      String nonce =
          exchanges.next().required("requestHeaders").required("Nonce").get(0).textValue();
      byte[] bytes = new byte[16];
      for (int i = 0; i < 16; i++)
        bytes[i] = (byte) Integer.parseInt(nonce.substring(i * 2, i * 2 + 2), 16);
      return bytes;
    };
  }
}
