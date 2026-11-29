// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.rongcloud;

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
                "../../../conformance/connectors/rongcloud/scenarios.json",
                "https://api.rong-api.com",
                "rongcloud",
                "checkUserOnline",
                "REDACTED_APP_SECRET",
                "checkUserOnline-missing-secret",
                "checkUserOnline-oversize");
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
        RongCloudClient client =
                new RongCloudClient(
                        c ->
                                new RongCloudClient.Credentials(
                                        "REDACTED_APP_KEY", credentials.resolve(c)),
                        transport,
                        limit,
                        "https://api.rong-api.com");
        return new CheckUserOnlineQuery(
                        client,
                        Clock.fixed(
                                Instant.parse(scenario.required("fixedClock").asText()),
                                ZoneOffset.UTC),
                        target -> System.arraycopy(nonce, 0, target, 0, target.length))
                .invoke(
                        call,
                        RongCloudClient.JSON.treeToValue(
                                scenario.required("input"), CheckUserOnlineInput.class));
    }
}
