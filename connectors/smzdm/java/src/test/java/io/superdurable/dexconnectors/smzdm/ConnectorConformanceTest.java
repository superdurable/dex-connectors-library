// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.smzdm;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/smzdm/scenarios.json",
                "https://openapi.smzdm.com",
                "smzdm",
                "searchProducts",
                "123456789",
                "searchProducts-defect",
                "searchProducts-oversized");
    }

    @org.junit.jupiter.api.Test
    void rejectsUntrustedOrigin() {
        org.junit.jupiter.api.Assertions.assertThrows(
                IllegalArgumentException.class,
                () ->
                        new ProductDirectory.SearchProductsOperation(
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
        ProductDirectory.SearchProductsOperation operation =
                new ProductDirectory.SearchProductsOperation(
                        ignored ->
                                new ProductDirectory.Credentials(
                                        credentials.resolve(call), new SecretString("88888888")),
                        "https://openapi.smzdm.com",
                        transport,
                        limit,
                        scenario.path("name").asText().equals("searchProducts-customSource")
                                ? "官方 + App"
                                : "dex",
                        java.time.Clock.fixed(
                                java.time.Instant.ofEpochSecond(1731510000L),
                                java.time.ZoneOffset.UTC));
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"), ProductDirectory.SearchProductsInput.class));
    }
}
