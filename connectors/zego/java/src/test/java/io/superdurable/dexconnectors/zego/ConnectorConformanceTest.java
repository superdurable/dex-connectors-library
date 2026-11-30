// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zego;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/zego/scenarios.json",
                "https://zim-api.zego.im",
                "zego",
                "getRoomUserCount",
                "test-secret",
                "getRoomUserCount-missing-secret",
                "getRoomUserCount-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        MessageDigest hash = MessageDigest.getInstance("SHA-256");
        hash.update(scenario.required("randomSeed").asText().getBytes(StandardCharsets.UTF_8));
        byte[] nonce = hash.digest(new byte[8]);
        String name = scenario.required("name").asText();
        String appId = name.endsWith("-invalid-app-id") ? "012345" : "12345";
        ZegoClient client =
                new ZegoClient(
                        c -> new ZegoClient.Credentials(appId, credentials.resolve(c)),
                        transport,
                        limit);
        return new GetRoomUserCountQuery(
                        client,
                        Clock.fixed(
                                Instant.parse(scenario.required("fixedClock").asText()),
                                ZoneOffset.UTC),
                        target -> {
                            if (name.endsWith("-nonce-failure"))
                                throw new IllegalStateException("synthetic entropy failure");
                            System.arraycopy(nonce, 0, target, 0, target.length);
                        })
                .invoke(
                        call,
                        ZegoClient.JSON.treeToValue(
                                scenario.required("input"), GetRoomUserCountInput.class));
    }
}
