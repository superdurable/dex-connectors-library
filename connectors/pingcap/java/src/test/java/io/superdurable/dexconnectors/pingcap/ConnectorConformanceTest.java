// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingcap;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.Instant;

class ConnectorConformanceTest extends QueryScenarios {
    private static final String ORIGIN = "https://api.tidbcloud.com";

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/pingcap/scenarios.json",
                ORIGIN,
                "pingcap",
                "listProjects",
                "",
                "",
                "");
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
        String origin = ORIGIN;
        PingCAPClient client =
                new PingCAPClient(
                        callInfo ->
                                new PingCAPClient.Credentials(
                                        new SecretString("test-public-key"),
                                        new SecretString("test-private-key")),
                        transport,
                        name.endsWith("-oversized") ? 16 : 262144,
                        origin);
        RecordedNonce nonce = new RecordedNonce(scenario.path("randomSeed").asText(""));
        return new ListProjectsOperation(
                        client,
                        () ->
                                Instant.parse(
                                        scenario.path("fixedClock").asText("2026-11-12T10:00:00Z")),
                        nonce::next)
                .invoke(
                        call,
                        PingCAPClient.JSON.treeToValue(
                                scenario.required("input"), ListProjectsInput.class));
    }
}
