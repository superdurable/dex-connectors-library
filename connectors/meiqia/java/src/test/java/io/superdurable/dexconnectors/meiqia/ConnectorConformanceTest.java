// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meiqia;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/meiqia/scenarios.json",
                "https://api.meiqia.com",
                "meiqia",
                "getConversation",
                "private-token",
                "getConversation-missing-token",
                "getConversation-oversized");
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
        MeiqiaClient client = new MeiqiaClient(token, transport, limit);
        return client.getConversation()
                .invoke(
                        call,
                        MeiqiaClient.JSON.treeToValue(
                                scenario.required("input"), GetConversationInput.class));
    }
}
