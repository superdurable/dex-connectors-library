// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.douyin;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/douyin/scenarios.json",
                "https://open.douyin.com",
                "douyin",
                "getBehaviorSummary",
                "test-client-secret",
                "getBehaviorSummary-missing-secret",
                "getBehaviorSummary-token-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        String name = scenario.required("name").textValue();
        String time =
                name.endsWith("before-ten")
                        ? "01:59:59"
                        : name.endsWith("at-ten") ? "02:00:00" : "04:00:00";
        DouyinClient client =
                new DouyinClient(
                        c -> new DouyinClient.Credentials("tt-test-app", credentials.resolve(c)),
                        transport,
                        name.endsWith("token-oversize") ? 8 : 1048576,
                        Clock.fixed(Instant.parse("2026-11-16T" + time + "Z"), ZoneOffset.UTC));
        return client.getBehaviorSummary()
                .invoke(
                        call,
                        DouyinClient.JSON.treeToValue(
                                scenario.required("input"), GetBehaviorSummaryInput.class));
    }
}
