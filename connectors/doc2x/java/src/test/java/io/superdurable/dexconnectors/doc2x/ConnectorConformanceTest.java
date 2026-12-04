// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.doc2x;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/doc2x/scenarios.json",
                "https://v2.doc2x.noedgeai.com",
                "doc2x",
                "getParseStatus",
                "test-secret",
                "getParseStatus-missing-key",
                "getParseStatus-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        Doc2XClient client =
                new Doc2XClient(credentials, "https://v2.doc2x.noedgeai.com", transport, limit);
        return client.getParseStatus()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), GetParseStatusInput.class));
    }
}
