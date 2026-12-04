// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.polyv;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/polyv/scenarios.json",
                "https://api.polyv.net",
                "polyv",
                "listChannels",
                "test-polyv-secret",
                "listChannels-defect",
                "listChannels-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        PolyvClient client =
                new PolyvClient(
                        c ->
                                new PolyvClient.Credentials(
                                        scenario.path("name").asText().endsWith("-encoded-account")
                                                ? "app*~+&=/id"
                                                : "testappid",
                                        scenario.path("name").asText().endsWith("-reflection")
                                                ? new SecretString("987654321")
                                                : credentials.resolve(c)),
                        transport,
                        scenario.path("name").asText().endsWith("-oversized") ? 8 : limit,
                        java.time.Clock.fixed(
                                java.time.Instant.parse(
                                        scenario.required("fixedClock").textValue()),
                                java.time.ZoneOffset.UTC));
        return client.listChannels()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), ListChannelsInput.class));
    }
}
