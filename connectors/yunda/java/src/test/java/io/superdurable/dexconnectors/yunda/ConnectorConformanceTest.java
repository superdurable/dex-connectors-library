// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.yunda;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/yunda/scenarios.json",
        "https://openapi.yundaex.com",
        "yunda",
        "getWaybillBalance",
        "REDACTED_APP_SECRET",
        "getWaybillBalance-defect",
        "getWaybillBalance-oversized");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    YundaClient client =
        new YundaClient(
            c ->
                new YundaCredentials(
                    new SecretString("999999"),
                    credentials.resolve(c),
                    new SecretString(
                        scenario
                                .required("name")
                                .asText()
                                .equals("getWaybillBalance-escaped-partner")
                            ? "合伙人<&>🚚 A"
                            : "REDACTED_PARTNER_ID"),
                    new SecretString("REDACTED_BAIMA_SECRET")),
            transport,
            limit,
            java.time.Clock.fixed(
                java.time.Instant.ofEpochMilli(1731510000000L), java.time.ZoneOffset.UTC));
    JsonNode input = scenario.required("input");
    return client
        .getWaybillBalance()
        .invoke(call, YundaClient.JSON.treeToValue(input, GetWaybillBalanceInput.class));
  }
}
