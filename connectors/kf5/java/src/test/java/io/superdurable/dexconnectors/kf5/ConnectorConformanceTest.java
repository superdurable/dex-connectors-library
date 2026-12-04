// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kf5;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/kf5/scenarios.json",
                "https://sample.kf5.com",
                "kf5",
                "getTicket",
                "private-token",
                "getTicket-missing-token",
                "getTicket-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        String name = scenario.required("name").asText();
        CredentialProvider<SecretString> token =
                ctx ->
                        name.endsWith("-bad-token")
                                ? new SecretString("invalid token")
                                : credentials.resolve(ctx);
        KF5Client client =
                new KF5Client(
                        ctx ->
                                new KF5Credentials(
                                        name.endsWith("-invalid-tenant") ? "a.b" : "sample",
                                        new SecretString(
                                                name.endsWith("-invalid-email")
                                                        ? "x@y@z"
                                                        : "agent@example.com"),
                                        token.resolve(ctx)),
                        transport,
                        limit);
        return client.getTicket()
                .invoke(
                        call,
                        KF5Client.JSON.treeToValue(
                                scenario.required("input"), GetTicketInput.class));
    }
}
