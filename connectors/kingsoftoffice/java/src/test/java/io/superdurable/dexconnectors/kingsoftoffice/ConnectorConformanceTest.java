// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/kingsoftoffice/scenarios.json",
        "https://openapi.wps.cn",
        "kingsoftoffice",
        "listFolderFiles",
        "sk098765",
        "listFolderFiles-invalid-credentials",
        "listFolderFiles-oversize");
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    WpsClient client =
        new WpsClient(
            "https://openapi.wps.cn",
            c -> new WpsCredentials("AK123456", credentials.resolve(c)),
            transport,
            scenario.path("name").asText().equals("listFolderFiles-oversize") ? 5 : limit,
            100,
            false);
    JsonNode input = scenario.required("input");
    return client
        .listFolderFiles()
        .invoke(call, WpsClient.JSON.treeToValue(input, ListFolderFilesInput.class));
  }
}
