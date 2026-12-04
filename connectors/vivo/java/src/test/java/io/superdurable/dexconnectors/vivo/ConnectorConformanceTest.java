// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.vivo;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.time.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/vivo/scenarios.json",
                "https://developer-api.vivo.com.cn",
                "vivo",
                "getOnlineVersion",
                "test-secret",
                "",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        VivoClient client =
                new VivoClient(
                        c ->
                                new VivoClient.Credentials(
                                        new SecretString("test-account"), credentials.resolve(c)),
                        transport,
                        limit);
        return new GetOnlineVersionQuery(
                        client, Clock.fixed(Instant.ofEpochMilli(1731510000000L), ZoneOffset.UTC))
                .invoke(
                        call,
                        VivoClient.JSON.treeToValue(
                                scenario.required("input"), GetOnlineVersionInput.class));
    }
}
