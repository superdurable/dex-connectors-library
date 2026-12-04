// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshbooks;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/freshbooks/scenarios.json",
                "https://api.freshbooks.com",
                "freshbooks",
                new HashSet<>(Arrays.asList("getInvoice", "listInvoices")),
                "test-freshbooks-token",
                "getInvoice-missing-token",
                "listInvoices-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        FreshBooksClient client =
                new FreshBooksClient(
                        attempt ->
                                new FreshBooksCredentials(
                                        "synthetic-client-id",
                                        new SecretString("synthetic-client-secret"),
                                        credentials.resolve(attempt),
                                        new SecretString("synthetic-refresh-token")),
                        "https://api.freshbooks.com",
                        "https://dex.example/callback",
                        transport,
                        limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getInvoice":
                return client.getInvoice()
                        .invoke(
                                call,
                                FreshBooksClient.JSON.treeToValue(input, GetInvoiceInput.class));
            case "listInvoices":
                return client.listInvoices()
                        .invoke(
                                call,
                                FreshBooksClient.JSON.treeToValue(input, ListInvoicesInput.class));
            default:
                throw new AssertionError("Unknown FreshBooks operation");
        }
    }
}
