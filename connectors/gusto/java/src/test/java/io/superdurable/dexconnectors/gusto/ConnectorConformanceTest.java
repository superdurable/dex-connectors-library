// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gusto;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/gusto/scenarios.json",
                "https://api.gusto.com",
                "gusto",
                new HashSet<>(Arrays.asList("getEmployee", "listEmployees")),
                "test-gusto-token",
                "getEmployee-missing-token",
                "listEmployees-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        GustoClient client =
                new GustoClient(
                        attempt ->
                                new GustoCredentials(
                                        "synthetic-client-id",
                                        new SecretString("synthetic-client-secret"),
                                        credentials.resolve(attempt),
                                        new SecretString("synthetic-refresh-token")),
                        "https://api.gusto.com",
                        "https://dex.example/callback",
                        transport,
                        limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getEmployee":
                return client.getEmployee()
                        .invoke(call, GustoClient.JSON.treeToValue(input, GetEmployeeInput.class));
            case "listEmployees":
                return client.listEmployees()
                        .invoke(
                                call,
                                GustoClient.JSON.treeToValue(input, ListEmployeesInput.class));
            default:
                throw new AssertionError("Unknown Gusto operation");
        }
    }
}
