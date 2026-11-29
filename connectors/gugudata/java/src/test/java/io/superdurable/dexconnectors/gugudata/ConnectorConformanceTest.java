// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gugudata;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/gugudata/scenarios.json",
                "https://api.gugudata.com",
                "gugudata",
                "segmentText",
                "test-gugudata-app-key",
                "segmentText-missing-credentials",
                "segmentText-oversize");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        GuGuDataClient client =
                new GuGuDataClient(
                        credentials,
                        "https://api.gugudata.com",
                        transport,
                        scenario.path("name").asText().endsWith("-oversize") ? 8 : limit);
        return client.segmentText()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), SegmentTextInput.class));
    }
}
