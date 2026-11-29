// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easyapi;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/easyapi/scenarios.json",
                "https://fapiao-api.easyapi.com",
                "easyapi",
                "queryShop",
                "private-secret",
                "queryShop-missing-credentials",
                "queryShop-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        EasyAPIClient client =
                new EasyAPIClient(
                        "https://fapiao-api.easyapi.com",
                        ctx ->
                                new EasyAPICredentials(
                                        new SecretString("test-key"), credentials.resolve(ctx)),
                        transport,
                        scenario.required("name").asText().endsWith("oversize") ? 5 : limit);
        return client.queryShop()
                .invoke(
                        call,
                        EasyAPIClient.JSON.treeToValue(
                                scenario.required("input"), QueryShopInput.class));
    }
}
