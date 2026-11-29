// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netease;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/netease/scenarios.json",
                "https://open.yunxinapi.com",
                "netease",
                "getUserProfile",
                "test-app-secret",
                "missing-credentials",
                "getUserProfile-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        java.security.MessageDigest hash = java.security.MessageDigest.getInstance("SHA-256");
        hash.update(
                scenario.path("randomSeed")
                        .asText()
                        .getBytes(java.nio.charset.StandardCharsets.UTF_8));
        byte[] nonce = java.util.Arrays.copyOf(hash.digest(new byte[8]), 16);
        long seconds =
                java.time.Instant.parse(scenario.get("fixedClock").asText()).getEpochSecond();
        if (scenario.get("name").asText().endsWith("-oversized")) limit = 4;
        UserProfile.GetUserProfileOperation operation =
                new UserProfile.GetUserProfileOperation(
                        "https://open.yunxinapi.com",
                        callContext ->
                                new UserProfile.Credentials(
                                        new SecretString("test-app-key"),
                                        credentials.resolve(callContext)),
                        transport,
                        limit,
                        () -> nonce,
                        () -> seconds);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(scenario.get("input"), UserProfile.GetUserProfileInput.class));
    }

    @org.junit.jupiter.api.Test
    void rejectsInvalidEndpointBeforeDispatch() {
        for (String endpoint :
                java.util.Arrays.asList(
                        "https://user@open.yunxinapi.com",
                        "https://open.yunxinapi.com?secret=test")) {
            org.junit.jupiter.api.Assertions.assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            new UserProfile.GetUserProfileOperation(
                                    endpoint,
                                    call -> null,
                                    request -> {
                                        throw new AssertionError("unexpected dispatch");
                                    },
                                    262144));
        }
    }
}
