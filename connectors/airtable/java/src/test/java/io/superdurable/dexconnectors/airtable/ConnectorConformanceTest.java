// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/airtable/scenarios.json",
        "https://api.airtable.com",
        "airtable",
        "getRecord",
        "patTESTtoken.0123456789abcdef",
        "",
        "");
  }

  @Override
  protected boolean includesOperation(String operation) {
    return "getRecord".equals(operation);
  }

  @Override
  protected QueryAttempt<?> invokeScenario(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      int limit)
      throws Exception {
    AirtableClient client =
        new AirtableClient(
            "https://api.airtable.com",
            c -> new AirtableCredentials(credentials.resolve(c)),
            transport,
            limit);
    JsonNode input = scenario.required("input");
    return client
        .getRecord()
        .invoke(call, AirtableClient.JSON.treeToValue(input, GetRecordInput.class));
  }
}
