// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/greenhouse/scenarios.json",
                "http://127.0.0.1:12345/v3",
                "greenhouse",
                new HashSet<>(Arrays.asList("getCandidate", "listCandidates")),
                "sample-access-token",
                "getCandidate-missing-token",
                "listCandidates-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        GreenhouseClient client =
                new GreenhouseClient(
                        attempt ->
                                new GreenhouseCredentials(
                                        "synthetic-client-id",
                                        new SecretString(
                                                "getCandidate-shared-credential"
                                                                .equals(
                                                                        scenario.path("name")
                                                                                .asText())
                                                        ? ""
                                                        : "synthetic-client-secret"),
                                        credentials.resolve(attempt)),
                        "http://127.0.0.1:12345/v3",
                        transport,
                        "listCandidates-server-before-body-limit"
                                        .equals(scenario.path("name").asText())
                                ? 16
                                : limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getCandidate":
                return client.getCandidate()
                        .invoke(
                                call,
                                GreenhouseClient.JSON.treeToValue(input, GetCandidateInput.class));
            case "listCandidates":
                return client.listCandidates()
                        .invoke(
                                call,
                                GreenhouseClient.JSON.treeToValue(
                                        input, ListCandidatesInput.class));
            default:
                throw new AssertionError("Unknown Greenhouse operation");
        }
    }
}
