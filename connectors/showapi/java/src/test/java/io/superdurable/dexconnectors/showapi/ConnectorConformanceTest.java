// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.showapi;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/showapi/scenarios.json",
                "https://route.showapi.com",
                "showapi",
                "lookupAreaCodes",
                "secretKey",
                "",
                "lookupAreaCodes-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        WeatherAreaLookup.LookupAreaCodesOperation operation =
                new WeatherAreaLookup.LookupAreaCodesOperation(
                        scenario.path("name").asText().endsWith("-invalid-key")
                                ? ignored -> new SecretString("")
                                : credentials,
                        "https://route.showapi.com",
                        transport,
                        scenario.path("name").asText().endsWith("-oversized") ? 8 : 1 << 20);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"),
                                WeatherAreaLookup.LookupAreaCodesInput.class));
    }
}
