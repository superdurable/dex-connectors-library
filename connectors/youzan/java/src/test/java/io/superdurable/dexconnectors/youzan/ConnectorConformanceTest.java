// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youzan;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/youzan/scenarios.json",
        "https://open.youzanyun.com",
        "youzan",
        "getShopBasic",
        "sample-test-token",
        "getShopBasic-defect",
        "getShopBasic-oversized");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    YouzanClient client =
        new YouzanClient(
            "https://open.youzanyun.com",
            c -> new YouzanCredentials(credentials.resolve(c)),
            transport,
            limit);
    return client
        .getShopBasic()
        .invoke(
            call, new ObjectMapper().treeToValue(scenario.get("input"), GetShopBasicInput.class));
  }
}
