// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.upyun;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/upyun/scenarios.json",
                "https://v0.api.upyun.com",
                "upyun",
                "getServiceUsage",
                "password",
                "getServiceUsage-defect",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        UpyunClient client =
                new UpyunClient(
                        c -> new UpyunClient.Credentials("upyun", credentials.resolve(c)),
                        transport,
                        scenario.path("name").asText().endsWith("-oversized") ? 3 : 1024,
                        scenario.path("name").asText().endsWith("-gateway")
                                ? "https://v0.api.upyun.com/region/v1"
                                : "",
                        "bucket");
        return new GetServiceUsageQuery(
                        client, Clock.fixed(Instant.parse("2025-01-02T03:04:05Z"), ZoneOffset.UTC))
                .invoke(
                        call,
                        UpyunClient.JSON.treeToValue(
                                scenario.required("input"), GetServiceUsageInput.class));
    }
}
