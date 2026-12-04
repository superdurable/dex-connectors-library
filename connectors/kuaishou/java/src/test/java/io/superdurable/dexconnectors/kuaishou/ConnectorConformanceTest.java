// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaishou;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/kuaishou/scenarios.json",
                "https://open.kuaishou.com",
                "kuaishou",
                "listUserVideos",
                "token456",
                "listUserVideos-missing-credentials",
                "listUserVideos-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        String scenarioName = scenario.required("name").asText();
        String appID = scenarioName.endsWith("-invalid-app-id") ? "invalid app" : "app123";
        KuaishouClient client =
                new KuaishouClient(
                        c -> new KuaishouClient.Credentials(appID, credentials.resolve(c)),
                        transport,
                        scenarioName.contains("-oversize") ? 16 : 262144,
                        "https://open.kuaishou.com",
                        20);
        return client.listUserVideos()
                .invoke(
                        call,
                        KuaishouClient.JSON.treeToValue(
                                scenario.required("input"), ListUserVideosInput.class));
    }
}
