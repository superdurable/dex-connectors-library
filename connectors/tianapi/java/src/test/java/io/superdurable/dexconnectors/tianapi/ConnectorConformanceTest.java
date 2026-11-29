// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianapi;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/tianapi/scenarios.json",
                "https://apis.tianapi.com",
                "tianapi",
                "getHolidayStatus",
                "test-secret",
                "getHolidayStatus-defect",
                "getHolidayStatus-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        TianAPIClient client =
                new TianAPIClient(credentials, "https://apis.tianapi.com", transport, limit);
        return client.getHolidayStatus()
                .invoke(
                        call,
                        new ObjectMapper()
                                .treeToValue(scenario.get("input"), GetHolidayStatusInput.class));
    }
}
