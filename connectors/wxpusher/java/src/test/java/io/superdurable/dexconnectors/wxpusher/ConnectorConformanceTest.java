// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wxpusher;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/wxpusher/scenarios.json",
                "https://wxpusher.zjiecode.com",
                "wxpusher",
                "getSubscriberCount",
                "AT_dummy",
                "getSubscriberCount-defect",
                "getSubscriberCount-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        if (scenario.path("name").asText().endsWith("-smallLimit")) limit = 16;
        SubscriberCount.GetSubscriberCountOperation operation =
                new SubscriberCount.GetSubscriberCountOperation(credentials, transport, limit);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"),
                                SubscriberCount.GetSubscriberCountInput.class));
    }
}
