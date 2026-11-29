// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihuiya;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/zhihuiya/scenarios.json",
                "https://connect.zhihuiya.com",
                "zhihuiya",
                "getPatentValuation",
                "sk-private",
                "",
                "getPatentValuation-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        String name = scenario.required("name").asText();
        ZhihuiyaClient client =
                new ZhihuiyaClient(
                        name.endsWith("-bad-key")
                                ? ignored -> new SecretString("invalid-prefix")
                                : credentials,
                        transport,
                        name.endsWith("-oversized") ? 16 : limit);
        return client.getPatentValuation()
                .invoke(
                        call,
                        ZhihuiyaClient.JSON.treeToValue(
                                scenario.required("input"), GetPatentValuationInput.class));
    }
}
