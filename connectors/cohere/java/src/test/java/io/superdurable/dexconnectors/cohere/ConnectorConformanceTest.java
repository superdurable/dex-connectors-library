// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cohere;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/cohere/scenarios.json",
                "https://fixture.cohere.com",
                "cohere",
                new HashSet<>(Arrays.asList("chat", "embed", "rerank")),
                "test-secret-key",
                "",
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
        String name = scenario.required("name").asText();
        CohereClient client =
                new CohereClient(
                        name.endsWith("-invalidKey")
                                ? ignored -> new SecretString("invalid\nkey")
                                : credentials,
                        "https://fixture.cohere.com",
                        transport,
                        name.endsWith("-smallLimit") ? 16 : limit);
        JsonNode input = scenario.required("input");
        switch (scenario.path("operation").asText()) {
            case "chat":
                return client.chat()
                        .invoke(call, CohereClient.JSON.treeToValue(input, ChatInput.class));
            case "embed":
                return client.embed()
                        .invoke(call, CohereClient.JSON.treeToValue(input, EmbedInput.class));
            case "rerank":
                return client.rerank()
                        .invoke(call, CohereClient.JSON.treeToValue(input, RerankInput.class));
            default:
                throw new AssertionError("unknown operation");
        }
    }
}
