// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.udesk;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/udesk/scenarios.json",
                "https://fixture.udesk.cn",
                "udesk",
                "listTicketStatuses",
                "REDACTED_ADMIN@example.invalid",
                "listTicketStatuses-defect",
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
        UdeskClient client =
                new UdeskClient(
                        "https://fixture.udesk.cn",
                        c ->
                                new UdeskClient.Credentials(
                                        credentials.resolve(c),
                                        new SecretString("REDACTED_API_TOKEN")),
                        transport,
                        limit);
        java.security.MessageDigest hash = java.security.MessageDigest.getInstance("SHA-256");
        hash.update(
                scenario.required("randomSeed")
                        .asText()
                        .getBytes(java.nio.charset.StandardCharsets.UTF_8));
        byte[] nonce = java.util.Arrays.copyOf(hash.digest(new byte[8]), 16);
        return new ListTicketStatusesQuery(
                        client,
                        java.time.Clock.fixed(
                                java.time.Instant.parse(scenario.required("fixedClock").asText()),
                                java.time.ZoneOffset.UTC),
                        () -> nonce)
                .invoke(
                        call,
                        UdeskClient.JSON.treeToValue(
                                scenario.required("input"), ListTicketStatusesInput.class));
    }
}
