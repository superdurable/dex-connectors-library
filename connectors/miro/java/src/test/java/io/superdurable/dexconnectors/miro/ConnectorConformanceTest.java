// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.util.Arrays;
import java.util.HashSet;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super("../../../conformance/connectors/miro/scenarios.json", "https://api.miro.com/v2",
                "miro", new HashSet<>(Arrays.asList("getBoard", "listBoards", "listBoardItems", "getBoardItem", "listBoardMembers")),
                "sample-miro-access-token", "", "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario,
            CredentialProvider<SecretString> credentials, ProviderHttpTransport transport,
            int limit) throws Exception {
        MiroClient client = new MiroClient(credentials, "https://api.miro.com/v2", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getBoard":
                return client.getBoard().invoke(
                        call, MiroClient.JSON.treeToValue(input, GetBoardInput.class));
            case "listBoards":
                return client.listBoards().invoke(
                        call, MiroClient.JSON.treeToValue(input, ListBoardsInput.class));
            case "listBoardItems":
                return client.listBoardItems().invoke(
                        call, MiroClient.JSON.treeToValue(input, ListBoardItemsInput.class));
            case "getBoardItem":
                return client.getBoardItem().invoke(
                        call, MiroClient.JSON.treeToValue(input, GetBoardItemInput.class));
            case "listBoardMembers":
                return client.listBoardMembers().invoke(
                        call, MiroClient.JSON.treeToValue(input, ListBoardMembersInput.class));
            default:
                throw new AssertionError("Unknown Miro operation");
        }
    }
}
