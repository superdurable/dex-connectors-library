// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aweber;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/aweber/scenarios.json",
                "https://api.aweber.com",
                "aweber",
                "listAccounts",
                "test-aweber-token",
                "",
                "listAccounts-oversized");
    }

    @org.junit.jupiter.api.Test
    void rejectsUntrustedOrigin() {
        org.junit.jupiter.api.Assertions.assertThrows(
                IllegalArgumentException.class,
                () ->
                        new AccountDirectory.ListAccountsOperation(
                                call -> null,
                                "https://user@example.org/prefix",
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
        AccountDirectory.ListAccountsOperation operation =
                new AccountDirectory.ListAccountsOperation(
                        ignored ->
                                new AWeberCredentials(
                                        "synthetic-client-id",
                                        new SecretString("synthetic-client-secret"),
                                        new SecretString("test-aweber-token"),
                                        new SecretString("synthetic-refresh-token")),
                        "https://api.aweber.com",
                        transport,
                        scenario.path("name").asText().startsWith("listAccounts-oversized")
                                ? 16
                                : limit);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"), AccountDirectory.ListAccountsInput.class));
    }
}
