// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shoplazza;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/shoplazza/scenarios.json",
                "https://sample.myshoplaza.com",
                "shoplazza",
                "getShop",
                "test-shoplazza-token",
                "getShop-defect",
                "getShop-smallLimit-success");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        ShoplazzaClient client =
                new ShoplazzaClient(
                        credentials,
                        "sample.myshoplaza.com",
                        transport,
                        scenario.required("name").asText().contains("smallLimit") ? 16 : 262144);
        return client.getShop()
                .invoke(
                        call,
                        ShoplazzaClient.JSON.treeToValue(
                                scenario.required("input"), GetShopInput.class));
    }

    @org.junit.jupiter.api.Test
    void requiresTheStoreSystemHostname() {
        for (String domain :
                java.util.Arrays.asList(
                        "",
                        "Store.myshoplaza.com",
                        "a.b.myshoplaza.com",
                        "-shop.myshoplaza.com",
                        "store.example",
                        "https://store.myshoplaza.com",
                        "store.myshoplaza.com/")) {
            org.junit.jupiter.api.Assertions.assertThrows(
                    IllegalArgumentException.class,
                    () -> new ShoplazzaClient(domain, call -> new SecretString("unused")));
        }
    }
}
