// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tiankechat;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/tiankechat/scenarios.json",
                "https://chat.open-code.cn",
                "tiankechat",
                "listKnowledgeEntries",
                "tks_REDACTED_APP_SECRET",
                "listKnowledgeEntries-missing-credentials",
                "listKnowledgeEntries-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        MessageDigest hash = MessageDigest.getInstance("SHA-256");
        hash.update(scenario.required("randomSeed").asText().getBytes(StandardCharsets.UTF_8));
        byte[] nonce = hash.digest(new byte[8]);
        String scenarioName = scenario.required("name").asText();
        String appId = scenarioName.endsWith("-short-app-id") ? "ap_" : "ap_REDACTED_APP_ID";
        if (scenarioName.endsWith("-oversize")) limit = 4;
        TiankeChatClient client =
                new TiankeChatClient(
                        c -> new TiankeChatClient.Credentials(appId, credentials.resolve(c)),
                        transport,
                        limit,
                        "https://chat.open-code.cn");
        return new ListKnowledgeEntriesQuery(
                        client,
                        Clock.fixed(
                                Instant.parse(scenario.required("fixedClock").asText()),
                                ZoneOffset.UTC),
                        target -> {
                            if (scenarioName.endsWith("-nonce-unavailable"))
                                throw new IllegalStateException("test entropy unavailable");
                            System.arraycopy(nonce, 0, target, 0, target.length);
                        })
                .invoke(
                        call,
                        TiankeChatClient.JSON.treeToValue(
                                scenario.required("input"), ListKnowledgeEntriesInput.class));
    }
}
