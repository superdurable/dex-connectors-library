// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.contentful;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/contentful/scenarios.json",
                "https://cdn.contentful.com",
                "contentful",
                new HashSet<>(
                        Arrays.asList(
                                "getEntry",
                                "listEntries",
                                "getAsset",
                                "listAssets",
                                "getContentType",
                                "listContentTypes",
                                "getSpace",
                                "listLocales")),
                "test-token",
                "getSpace-missing-token",
                "listAssets-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        ContentfulClient client =
                new ContentfulClient(credentials, "https://cdn.contentful.com", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getEntry":
                return client.getEntry()
                        .invoke(
                                call,
                                ContentfulClient.JSON.treeToValue(input, GetEntryInput.class));
            case "listEntries":
                return client.listEntries()
                        .invoke(
                                call,
                                ContentfulClient.JSON.treeToValue(input, ListEntriesInput.class));
            case "getAsset":
                return client.getAsset()
                        .invoke(
                                call,
                                ContentfulClient.JSON.treeToValue(input, GetAssetInput.class));
            case "listAssets":
                return client.listAssets()
                        .invoke(
                                call,
                                ContentfulClient.JSON.treeToValue(
                                        input, ContentfulPageInput.class));
            case "getContentType":
                return client.getContentType()
                        .invoke(
                                call,
                                ContentfulClient.JSON.treeToValue(
                                        input, GetContentTypeInput.class));
            case "listContentTypes":
                return client.listContentTypes()
                        .invoke(
                                call,
                                ContentfulClient.JSON.treeToValue(
                                        input, ContentfulPageInput.class));
            case "getSpace":
                return client.getSpace()
                        .invoke(
                                call,
                                ContentfulClient.JSON.treeToValue(input, GetSpaceInput.class));
            case "listLocales":
                return client.listLocales()
                        .invoke(
                                call,
                                ContentfulClient.JSON.treeToValue(
                                        input, ContentfulPageInput.class));
            default:
                throw new AssertionError("Unknown Contentful operation");
        }
    }
}
