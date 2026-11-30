// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftcloud;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/kingsoftcloud/scenarios.json",
        "https://iam.api.ksyun.com",
        "kingsoftcloud",
        "listUsers",
        "test-secret-access-key",
        "invalid-credentials",
        "listUsers-oversized");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    KingsoftCloudClient client =
        new KingsoftCloudClient(
            "https://iam.api.ksyun.com",
            c ->
                new KingsoftCloudCredentials(
                    new SecretString("test-access-key-id"), credentials.resolve(c)),
            transport,
            limit,
            "cn-beijing-6",
            "iam",
            java.time.Clock.fixed(
                java.time.Instant.parse("2021-08-12T02:47:36Z"), java.time.ZoneOffset.UTC));
    JsonNode input = scenario.required("input");
    return client
        .listUsers()
        .invoke(call, KingsoftCloudClient.JSON.treeToValue(input, ListUsersInput.class));
  }
}
