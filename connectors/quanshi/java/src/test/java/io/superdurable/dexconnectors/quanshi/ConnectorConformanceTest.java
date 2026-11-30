// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.quanshi;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/quanshi/scenarios.json",
                "https://openapi.quanshicloud.com",
                "quanshi",
                "listRooms",
                "REDACTED_APP_ID",
                "listRooms-defect",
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
        QuanshiClient client =
                new QuanshiClient(
                        c ->
                                new QuanshiClient.Credentials(
                                        credentials.resolve(c),
                                        new SecretString("REDACTED_APP_SECRET")),
                        transport,
                        limit);
        java.security.MessageDigest hash = java.security.MessageDigest.getInstance("SHA-256");
        hash.update(
                scenario.required("randomSeed")
                        .asText()
                        .getBytes(java.nio.charset.StandardCharsets.UTF_8));
        byte[] nonce = java.util.Arrays.copyOf(hash.digest(new byte[8]), 16);
        return new ListRoomsQuery(
                        client,
                        java.time.Clock.fixed(
                                java.time.Instant.parse(scenario.required("fixedClock").asText()),
                                java.time.ZoneOffset.UTC),
                        () -> nonce)
                .invoke(
                        call,
                        QuanshiClient.JSON.treeToValue(
                                scenario.required("input"), ListRoomsInput.class));
    }
}
