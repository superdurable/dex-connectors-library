// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.submail;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/submail/scenarios.json",
                "https://api-v4.mysubmail.com",
                "submail",
                "getSMSBalance",
                "test-app-key",
                "getSMSBalance-defect",
                "getSMSBalance-oversized");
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
        boolean encoded = scenarioName.equals("getSMSBalance-encoded-form");
        SubmailClient client =
                new SubmailClient(
                        "https://api-v4.mysubmail.com",
                        ctx ->
                                new SubmailCredentials(
                                        encoded ? "app+20%" : "test-app-id",
                                        encoded
                                                ? new SecretString("test&key+中文=")
                                                : credentials.resolve(ctx)),
                        transport,
                        scenarioName.startsWith("getSMSBalance-oversized") ? 16 : 4096);
        return client.getSMSBalance()
                .invoke(
                        call,
                        SubmailClient.JSON.treeToValue(
                                scenario.required("input"), GetSMSBalanceInput.class));
    }
}
