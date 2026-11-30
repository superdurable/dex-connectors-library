// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lianlianpay;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/lianlianpay/scenarios.json",
        "https://openapi.lianlianpay.com",
        "lianlianpay",
        "queryPaymentStatus",
        "",
        "queryPaymentStatus-defect",
        "queryPaymentStatus-oversized");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    LianLianPayClient client =
        new LianLianPayClient(
            "https://openapi.lianlianpay.com",
            c ->
                new LianLianPayCredentials(
                    "2020042200284052",
                    new SecretString(
                        scenario.path("name").asText().endsWith("-escaped-order")
                            ? SyntheticMerchantKey.pkcs1Pem()
                            : SyntheticMerchantKey.pem())),
            transport,
            limit,
            java.time.Clock.fixed(
                java.time.Instant.parse(scenario.required("fixedClock").asText()),
                java.time.ZoneOffset.UTC));
    JsonNode input = scenario.required("input");
    return client
        .queryPaymentStatus()
        .invoke(call, LianLianPayClient.JSON.treeToValue(input, QueryPaymentStatusInput.class));
  }
}
