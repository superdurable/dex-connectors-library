// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.getui;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    private final java.util.Map<ProviderHttpTransport, GetuiClient> clients =
            new java.util.WeakHashMap<>();

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/getui/scenarios.json",
                "https://restapi.getui.com",
                "getui",
                "getDailyPushReport",
                "test-mastersecret",
                "getDailyPushReport-defect",
                "getDailyPushReport-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        GetuiClient client =
                clients.computeIfAbsent(
                        transport,
                        http ->
                                new GetuiClient(
                                        c ->
                                                new GetuiClient.Credentials(
                                                        "test-app",
                                                        new SecretString("test-appkey"),
                                                        credentials.resolve(c)),
                                        http,
                                        limit));
        return new GetDailyPushReportQuery(
                        client,
                        Clock.fixed(
                                Instant.parse(scenario.required("fixedClock").asText()),
                                ZoneOffset.UTC))
                .invoke(
                        call,
                        GetuiClient.JSON.treeToValue(
                                scenario.required("input"), GetDailyPushReportInput.class));
    }
}
