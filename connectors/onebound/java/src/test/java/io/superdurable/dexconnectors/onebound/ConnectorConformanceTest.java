// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.onebound;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/onebound/scenarios.json",
                "https://api-gw.onebound.cn",
                "onebound",
                "searchProducts",
                "testKey",
                "",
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
                                        credentials.resolve(call),
                                        new SecretString(
                                                scenario.path("name")
                                                                .asText()
                                                                .equals(
                                                                        "searchProducts-prehashedSecret")
                                                        ? "0123456789abcdef0123456789abcdef"
                                                        : "testSecret")),
                        "https://api-gw.onebound.cn",
                        transport,
                        limit,
                        java.time.Clock.fixed(
                                java.time.Instant.parse(scenario.get("fixedClock").asText()),
                                java.time.ZoneOffset.UTC));
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"), ProductDirectory.SearchProductsInput.class));
    }
}
