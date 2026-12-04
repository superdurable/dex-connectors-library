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
        new java.util.HashSet<>(
            java.util.Arrays.asList(
                "listRecords",
                "getRecord",
                "deleteRecord",
                "createRecord",
                "upsertRecords",
                "updateRecords")),
        "patTESTtoken.0123456789abcdef",
        "",
        "");
  }

  @Override
  protected boolean includesOperation(String operation) {
    return "listRecords".equals(operation)
        || "getRecord".equals(operation)
        || "deleteRecord".equals(operation)
        || "createRecord".equals(operation)
        || "upsertRecords".equals(operation)
        || "updateRecords".equals(operation);
  }

  @Override
  protected boolean replayMutation(
      Call call,
      JsonNode scenario,
      CredentialProvider<SecretString> credentials,
      ProviderHttpTransport transport,
      java.util.function.IntSupplier attempted,
      java.util.function.IntSupplier sent)
      throws Exception {
    String op = scenario.required("operation").asText();
    if ("listRecords".equals(op) || "getRecord".equals(op)) return false;
    AirtableClient client =
        new AirtableClient(
            "https://api.airtable.com",
            c -> new AirtableCredentials(credentials.resolve(c)),
            transport,
            1 << 20);
    if ("createRecord".equals(op)) {
      io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
          client.createRecord(),
          call,
          AirtableClient.JSON.treeToValue(scenario.required("input"), CreateRecordInput.class),
          scenario,
          attempted,
          sent);
    } else if ("upsertRecords".equals(op)) {
      io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
          client.upsertRecords(),
          call,
          AirtableClient.JSON.treeToValue(scenario.required("input"), UpsertRecordsInput.class),
          scenario,
          attempted,
          sent);
    } else if ("updateRecords".equals(op)) {
      io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
          client.updateRecords(),
          call,
          AirtableClient.JSON.treeToValue(scenario.required("input"), UpdateRecordsInput.class),
          scenario,
          attempted,
          sent);
    } else {
      io.superdurable.dexconnectors.conformance.MutationScenarios.replay(
          client.deleteRecord(),
          call,
          AirtableClient.JSON.treeToValue(scenario.required("input"), DeleteRecordInput.class),
          scenario,
          attempted,
          sent);
    }
    return true;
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
    if ("listRecords".equals(scenario.required("operation").asText()))
      return client
          .listRecords()
          .invoke(call, AirtableClient.JSON.treeToValue(input, ListRecordsInput.class));
    return client
        .getRecord()
        .invoke(call, AirtableClient.JSON.treeToValue(input, GetRecordInput.class));
  }
}
