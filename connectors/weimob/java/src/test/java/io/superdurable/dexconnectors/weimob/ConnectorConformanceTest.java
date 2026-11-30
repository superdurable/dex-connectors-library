// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.weimob;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/weimob/scenarios.json",
        "https://dopen.weimob.com",
        "weimob",
        "getStoreBasic",
        "REDACTED_CLIENT_SECRET",
        "getStoreBasic-defect",
        "getStoreBasic-oversized");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    WeimobClient client =
        new WeimobClient(
            "https://dopen.weimob.com",
            c ->
                new WeimobCredentials(
                    "example-client-id",
                    credentials.resolve(c),
                    scenario.path("name").asText().equals("getStoreBasic-defect")
                        ? "bad-shop"
                        : "400019"),
            transport,
            scenario.path("name").asText().equals("getStoreBasic-oversized") ? 5 : limit);
    JsonNode input = scenario.required("input");
    return client
        .getStoreBasic()
        .invoke(call, WeimobClient.JSON.treeToValue(input, GetStoreBasicInput.class));
  }
}
