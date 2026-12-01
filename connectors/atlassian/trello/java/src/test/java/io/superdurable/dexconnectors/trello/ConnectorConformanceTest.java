// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;

class ConnectorConformanceTest extends QueryScenarios {
    static final String API_KEY = "0123456789abcdef0123456789abcdef";
    static final String TOKEN = "ATTAtrelloTestToken0123456789abcdef";
    static final String FIXTURE =
            "../../../../conformance/connectors/atlassian/trello/scenarios.json";
    private static final String ENDPOINT = "https://api.trello.com/1";
    private static final Set<String> OPERATIONS =
            new HashSet<>(Arrays.asList("getCard", "listCards"));

    ConnectorConformanceTest() {
        super(FIXTURE, ENDPOINT, "trello", OPERATIONS, API_KEY, "", "");
    }

    @Override
    protected boolean includesOperation(String operation) {
        return OPERATIONS.contains(operation);
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> apiKey,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        TrelloClient client =
                new TrelloClient(
                        ENDPOINT,
                        limit,
                        credentialCall ->
                                new TrelloCredentials(
                                        apiKey.resolve(credentialCall), new SecretString(TOKEN)),
                        transport);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getCard":
                return client.getCard()
                        .invoke(call, TrelloClient.JSON.treeToValue(input, GetCardInput.class));
            case "listCards":
                return client.listCards()
                        .invoke(call, TrelloClient.JSON.treeToValue(input, ListCardsInput.class));
            default:
                throw new IllegalArgumentException("Unknown Trello query");
        }
    }
}
