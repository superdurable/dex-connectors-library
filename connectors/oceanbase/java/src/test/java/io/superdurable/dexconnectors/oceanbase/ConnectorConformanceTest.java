// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.Instant;

class ConnectorConformanceTest extends QueryScenarios {
    private static final String ORIGIN = "https://api-cloud-cn.oceanbase.com";

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/oceanbase/scenarios.json",
                ORIGIN,
                "oceanbase",
                "listInstances",
                "",
                "",
                "");
    }

    private final ThreadLocal<String> site = new ThreadLocal<>();

    @Override
    protected String requestOrigin(String path) {
        return site.get();
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> ignored,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        String name = scenario.required("name").asText();
        String origin = name.contains("international") ? "https://api-cloud.oceanbase.com" : ORIGIN;
        site.set(origin);
        try {
            OceanBaseClient client =
                    new OceanBaseClient(
                            callInfo ->
                                    new OceanBaseClient.Credentials(
                                            new SecretString("REDACTED_OCEANBASE_ACCESS_KEY"),
                                            new SecretString("REDACTED_OCEANBASE_SECRET"),
                                            new SecretString("REDACTED_PROJECT_ID")),
                            transport,
                            name.endsWith("-oversized") ? 16 : 1048576,
                            origin);
            RecordedNonce nonce = new RecordedNonce(scenario.path("randomSeed").asText(""));
            return new ListInstancesOperation(
                            client,
                            () ->
                                    Instant.parse(
                                            scenario.path("fixedClock")
                                                    .asText("2026-11-12T10:00:00Z")),
                            nonce::next)
                    .invoke(
                            call,
                            OceanBaseClient.JSON.treeToValue(
                                    scenario.required("input"), ListInstancesInput.class));
        } finally {
            site.remove();
        }
    }
}
