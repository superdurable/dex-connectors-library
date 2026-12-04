// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiyuesuo;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/qiyuesuo/scenarios.json",
        "https://openapi.qiyuesuo.com",
        "qiyuesuo",
        "listContracts",
        "app-secret",
        "listContracts-defect",
        "listContracts-oversized");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    QiyuesuoClient client =
        new QiyuesuoClient(
            "https://openapi.qiyuesuo.com",
            c -> new QiyuesuoCredentials(new SecretString("app-token"), credentials.resolve(c)),
            transport,
            limit,
            java.time.Clock.fixed(
                java.time.Instant.ofEpochSecond(1731510000), java.time.ZoneOffset.UTC),
            () -> "254775d7-3c7c-4e9d-9880-1d4c5fb3dbd0");
    JsonNode input = scenario.required("input");
    return client
        .listContracts()
        .invoke(call, QiyuesuoClient.JSON.treeToValue(input, ListContractsInput.class));
  }
}
