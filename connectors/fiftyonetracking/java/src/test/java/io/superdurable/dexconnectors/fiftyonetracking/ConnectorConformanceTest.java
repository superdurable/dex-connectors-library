// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fiftyonetracking;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/fiftyonetracking/scenarios.json",
                "https://api.51tracking.com",
                "fiftyonetracking",
                "getShipmentStatusCounts",
                "secretTestKey",
                "getShipmentStatusCounts-defect",
                "getShipmentStatusCounts-oversized");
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
        ShipmentOverview.GetShipmentStatusCountsOperation operation =
                new ShipmentOverview.GetShipmentStatusCountsOperation(
                        credentials, transport, limit);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"),
                                ShipmentOverview.GetShipmentStatusCountsInput.class));
    }
}
