// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xingyapi;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/xingyapi/scenarios.json",
                "https://api.xingyapi.com",
                "xingyapi",
                "getInstanceOnlineStatus",
                "test-secret",
                "getInstanceOnlineStatus-defect",
                "getInstanceOnlineStatus-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        XingyAPIClient client = new XingyAPIClient(credentials, transport, limit);
        return client.getInstanceOnlineStatus()
                .invoke(
                        call,
                        XingyAPIClient.JSON.treeToValue(
                                scenario.required("input"), GetInstanceOnlineStatusInput.class));
    }
}
