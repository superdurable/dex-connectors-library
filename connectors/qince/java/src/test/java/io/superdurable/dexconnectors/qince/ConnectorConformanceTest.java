// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qince;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/qince/scenarios.json",
                "https://openapi.region2.qince.com",
                "qince",
                "listDepartments",
                "",
                "",
                "listDepartments-oversized");
    }

    @org.junit.jupiter.api.Test
    void rejectsUntrustedOrigin() {
        org.junit.jupiter.api.Assertions.assertThrows(
                IllegalArgumentException.class,
                () ->
                        new DepartmentDirectory.ListDepartmentsOperation(
                                call -> null,
                                "https://example.org/prefix",
                                request -> {
                                    throw new AssertionError();
                                },
                                2097152));
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        DepartmentDirectory.ListDepartmentsOperation operation =
                new DepartmentDirectory.ListDepartmentsOperation(
                        ignored ->
                                new DepartmentDirectory.Credentials(
                                        scenario.path("name")
                                                        .asText()
                                                        .equals("listDepartments-defect")
                                                ? ""
                                                : "8519670967275282420",
                                        new SecretString("2EV5i30kYI6r7Hz817")),
                        "https://openapi.region2.qince.com",
                        transport,
                        limit,
                        () -> 1731510000000L,
                        () -> "11111111111111111111111111111111");
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"),
                                DepartmentDirectory.ListDepartmentsInput.class));
    }
}
