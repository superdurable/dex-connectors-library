// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
  ConnectorConformanceTest() {
    super(
        "../../../conformance/connectors/deel/scenarios.json",
        "https://api-staging.letsdeel.com/rest",
        "deel",
        new java.util.HashSet<>(
            java.util.Arrays.asList(
                "getContract",
                "listContracts",
                "listContractTasks",
                "listContractAmendments",
                "listTerminationReasons")),
        "sample-deel-api-token",
        "getContract-missingToken",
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
    DeelClient client =
        new DeelClient(
            "https://api-staging.letsdeel.com/rest",
            c -> new DeelCredentials(credentials.resolve(c)),
            transport,
            limit);
    JsonNode input = scenario.required("input");
    switch (scenario.required("operation").asText()) {
      case "getContract":
        return client
            .getContract()
            .invoke(call, DeelClient.JSON.treeToValue(input, GetContractInput.class));
      case "listContracts":
        return client
            .listContracts()
            .invoke(call, DeelClient.JSON.treeToValue(input, ListContractsInput.class));
      case "listContractTasks":
        return client
            .listContractTasks()
            .invoke(call, DeelClient.JSON.treeToValue(input, ListContractTasksInput.class));
      case "listContractAmendments":
        return client
            .listContractAmendments()
            .invoke(call, DeelClient.JSON.treeToValue(input, ListContractAmendmentsInput.class));
      case "listTerminationReasons":
        return client
            .listTerminationReasons()
            .invoke(call, DeelClient.JSON.treeToValue(input, ListTerminationReasonsInput.class));
      default:
        throw new AssertionError("Unknown Deel query");
    }
  }
}
