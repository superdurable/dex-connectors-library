// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shixiseng;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/shixiseng/scenarios.json",
                "https://open.shixiseng.com",
                "shixiseng",
                "listIndustries",
                "merchant-secret",
                "listIndustries-defect",
                "listIndustries-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        ShixisengClient client =
                new ShixisengClient(
                        java.time.Clock.fixed(
                                java.time.Instant.ofEpochSecond(1731510000L),
                                java.time.ZoneOffset.UTC),
                        ctx ->
                                new ShixisengCredentials(
                                        new SecretString("merchant-id"), credentials.resolve(ctx)),
                        transport,
                        scenario.required("name").asText().endsWith("oversized") ? 16 : 1048576);
        return client.listIndustries()
                .invoke(
                        call,
                        ShixisengClient.JSON.treeToValue(
                                scenario.required("input"), ListIndustriesInput.class));
    }
}
