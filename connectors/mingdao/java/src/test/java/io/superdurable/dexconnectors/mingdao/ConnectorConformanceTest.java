// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mingdao;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/mingdao/scenarios.json",
                "https://api.mingdao.com",
                "mingdao",
                "listWorksheets",
                "app-secret",
                "listWorksheets-defect",
                "listWorksheets-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        WorksheetDirectory.ListWorksheetsOperation operation =
                new WorksheetDirectory.ListWorksheetsOperation(
                        attempt ->
                                new WorksheetDirectory.Credentials(
                                        credentials.resolve(attempt),
                                        new SecretString("sign-secret")),
                        transport,
                        limit);
        return operation.invoke(
                call,
                new ObjectMapper()
                        .treeToValue(
                                scenario.get("input"),
                                WorksheetDirectory.ListWorksheetsInput.class));
    }
}
