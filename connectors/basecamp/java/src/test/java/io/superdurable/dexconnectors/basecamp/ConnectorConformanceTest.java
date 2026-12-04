// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/basecamp/scenarios.json",
                "https://launchpad.37signals.com",
                "basecamp",
                "listAccounts",
                "test-basecamp-token",
                "",
                "listAccounts-oversized");
    }

    @Override
    protected boolean includesOperation(String operation) {
        return "listAccounts".equals(operation);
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
                                new BasecampCredentials(
                                        "synthetic-client-id",
                                        new SecretString("synthetic-client-secret"),
                                        new SecretString("test-basecamp-token"),
                                        new SecretString("synthetic-refresh-token")),
                        "https://launchpad.37signals.com",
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
