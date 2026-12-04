// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/webflow/scenarios.json",
                "https://api.webflow.com",
                "webflow",
                new HashSet<>(
                        Arrays.asList(
                                "listCollections",
                                "getCollection",
                                "listCollectionItems",
                                "getCollectionItem",
                                "listLiveCollectionItems",
                                "getLiveCollectionItem")),
                "test-token",
                "getCollection-missing-token",
                "listCollectionItems-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        WebflowClient client =
                new WebflowClient(credentials, "https://api.webflow.com/v2", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "listCollections":
                return client.listCollections()
                        .invoke(
                                call,
                                WebflowClient.JSON.treeToValue(input, ListCollectionsInput.class));
            case "getCollection":
                return client.getCollection()
                        .invoke(
                                call,
                                WebflowClient.JSON.treeToValue(input, GetCollectionInput.class));
            case "listCollectionItems":
                return client.listCollectionItems()
                        .invoke(
                                call,
                                WebflowClient.JSON.treeToValue(
                                        input, ListCollectionItemsInput.class));
            case "getCollectionItem":
                return client.getCollectionItem()
                        .invoke(
                                call,
                                WebflowClient.JSON.treeToValue(
                                        input, GetCollectionItemInput.class));
            case "listLiveCollectionItems":
                return client.listLiveCollectionItems()
                        .invoke(
                                call,
                                WebflowClient.JSON.treeToValue(
                                        input, ListCollectionItemsInput.class));
            case "getLiveCollectionItem":
                return client.getLiveCollectionItem()
                        .invoke(
                                call,
                                WebflowClient.JSON.treeToValue(
                                        input, GetCollectionItemInput.class));
            default:
                throw new AssertionError("Unknown Webflow operation");
        }
    }
}
