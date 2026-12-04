// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sfexpress;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/sfexpress/scenarios.json",
        "https://bspgw.sf-express.com",
        "sfexpress",
        "queryRoutes",
        "private checkword",
        "queryRoutes-defect",
        "queryRoutes-oversized");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    SFExpressClient client =
        new SFExpressClient(
            "https://bspgw.sf-express.com",
            c -> new SFExpressCredentials("customer-1", credentials.resolve(c)),
            transport,
            limit,
            java.time.Clock.fixed(
                java.time.Instant.ofEpochSecond(1731510000), java.time.ZoneOffset.UTC),
            nonces(scenario));
    JsonNode input = scenario.required("input");
    return client
        .queryRoutes()
        .invoke(call, SFExpressClient.JSON.treeToValue(input, QueryRoutesInput.class));
  }

  private static java.util.function.Supplier<byte[]> nonces(JsonNode scenario) {
    return () -> {
      try {
        java.security.MessageDigest digest = java.security.MessageDigest.getInstance("SHA-256");
        digest.update(
            scenario.path("randomSeed").asText().getBytes(java.nio.charset.StandardCharsets.UTF_8));
        return java.util.Arrays.copyOf(digest.digest(new byte[8]), 16);
      } catch (java.security.NoSuchAlgorithmException err) {
        throw new AssertionError(err);
      }
    };
  }
}
