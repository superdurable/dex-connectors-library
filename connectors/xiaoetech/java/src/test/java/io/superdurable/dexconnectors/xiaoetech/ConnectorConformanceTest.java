// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xiaoetech;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/xiaoetech/scenarios.json",
        "https://api.xiaoe-tech.com",
        "xiaoetech",
        "listRootGoodsCategories",
        "REDACTED_SECRET_KEY",
        "listRootGoodsCategories-defect",
        "listRootGoodsCategories-oversized");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    XiaoeTechClient client =
        new XiaoeTechClient(
            "https://api.xiaoe-tech.com",
            c ->
                new XiaoeTechCredentials(
                    "xop-test",
                    credentials.resolve(c),
                    scenario.path("name").asText().equals("listRootGoodsCategories-defect")
                        ? ""
                        : "app-test"),
            transport,
            limit);
    JsonNode input = scenario.required("input");
    return client
        .listRootGoodsCategories()
        .invoke(call, XiaoeTechClient.JSON.treeToValue(input, ListRootGoodsCategoriesInput.class));
  }
}
