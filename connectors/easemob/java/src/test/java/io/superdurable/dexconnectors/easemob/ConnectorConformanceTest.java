// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easemob;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/easemob/scenarios.json",
                "https://easemob.example",
                "easemob",
                "getUserDetail",
                "client-secret",
                "",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> keys,
            ProviderHttpTransport http,
            int limit)
            throws Exception {
        String name = scenario.path("name").asText();
        UserLookup.GetUserDetailOperation query =
                new UserLookup.GetUserDetailOperation(
                        "https://easemob.example",
                        c ->
                                new UserLookup.Credentials(
                                        name.equals("getUserDetail-missing-credentials")
                                                ? ""
                                                : "demo#chat",
                                        "client-id",
                                        keys.resolve(c)),
                        http,
                        name.equals("getUserDetail-oversize-user") ? 120 : 65536);
        return query.invoke(
                call, UserLookup.JSON.treeToValue(scenario.get("input"), GetUserDetailInput.class));
    }
}
