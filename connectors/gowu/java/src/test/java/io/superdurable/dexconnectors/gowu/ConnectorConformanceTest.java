// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gowu;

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
                "../../../conformance/connectors/gowu/scenarios.json",
                "https://api.gowu.net",
                "gowu",
                "getAccessClient",
                "REDACTED_GOWU_SECRET",
                "getAccessClient-defect",
                "getAccessClient-oversize");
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
        String appKey =
                scenarioName.endsWith("-wide-key")
                        ? String.join("", java.util.Collections.nCopies(43, "界"))
                        : "REDACTED_GOWU_APP_KEY";
        GowuClient client =
                new GowuClient(
                        c -> new GowuClient.Credentials(appKey, credentials.resolve(c)),
                        transport,
                        limit,
                        "https://api.gowu.net");
        return new GetAccessClientQuery(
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
                        GowuClient.JSON.treeToValue(
                                scenario.required("input"), GetAccessClientInput.class));
    }
}
