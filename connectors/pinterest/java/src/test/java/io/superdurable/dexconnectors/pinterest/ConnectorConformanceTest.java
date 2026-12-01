// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pinterest;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/pinterest/scenarios.json",
                "http://127.0.0.1:12345",
                "pinterest",
                new HashSet<>(
                        Arrays.asList(
                                "getBoard",
                                "getPin",
                                "listBoards",
                                "listBoardPins",
                                "listBoardSections",
                                "listBoardSectionPins",
                                "listPins")),
                "test-pinterest-token",
                "",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> keys,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        PinterestClient client =
                new PinterestClient(
                        c ->
                                new PinterestCredentials(
                                        "test-client",
                                        new SecretString("test-secret"),
                                        keys.resolve(c),
                                        new SecretString("test-secret")),
                        "http://127.0.0.1:12345",
                        transport,
                        scenario.path("name").asText().startsWith("listPins-oversized")
                                ? 16
                                : limit);
        JsonNode input = scenario.required("input");
        switch (scenario.get("operation").asText()) {
            case "getBoard":
                return client.getBoard()
                        .invoke(call, PinterestClient.JSON.treeToValue(input, GetBoardInput.class));
            case "getPin":
                return client.getPin()
                        .invoke(call, PinterestClient.JSON.treeToValue(input, GetPinInput.class));
            case "listBoards":
                return client.listBoards()
                        .invoke(
                                call,
                                PinterestClient.JSON.treeToValue(input, ListBoardsInput.class));
            case "listBoardPins":
                return client.listBoardPins()
                        .invoke(
                                call,
                                PinterestClient.JSON.treeToValue(input, ListBoardPinsInput.class));
            case "listBoardSections":
                return client.listBoardSections()
                        .invoke(
                                call,
                                PinterestClient.JSON.treeToValue(
                                        input, ListBoardSectionsInput.class));
            case "listBoardSectionPins":
                return client.listBoardSectionPins()
                        .invoke(
                                call,
                                PinterestClient.JSON.treeToValue(
                                        input, ListBoardSectionPinsInput.class));
            case "listPins":
                return client.listPins()
                        .invoke(call, PinterestClient.JSON.treeToValue(input, ListPinsInput.class));
            default:
                throw new AssertionError("Unknown Pinterest query");
        }
    }
}
