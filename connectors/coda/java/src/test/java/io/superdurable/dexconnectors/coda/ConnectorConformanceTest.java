// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/coda/scenarios.json",
                "https://coda.io",
                "coda",
                new HashSet<>(
                        Arrays.asList(
                                "listDocs",
                                "getDoc",
                                "listTables",
                                "getTable",
                                "listColumns",
                                "listRows",
                                "getRow")),
                "test-token",
                "getDoc-missing-token",
                "listColumns-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        CodaClient client =
                new CodaClient(credentials, "https://coda.io/apis/v1", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "listDocs":
                return client.listDocs()
                        .invoke(call, CodaClient.JSON.treeToValue(input, ListDocsInput.class));
            case "getDoc":
                return client.getDoc()
                        .invoke(call, CodaClient.JSON.treeToValue(input, GetDocInput.class));
            case "listTables":
                return client.listTables()
                        .invoke(call, CodaClient.JSON.treeToValue(input, ListTablesInput.class));
            case "getTable":
                return client.getTable()
                        .invoke(call, CodaClient.JSON.treeToValue(input, GetTableInput.class));
            case "listColumns":
                return client.listColumns()
                        .invoke(call, CodaClient.JSON.treeToValue(input, ListColumnsInput.class));
            case "listRows":
                return client.listRows()
                        .invoke(call, CodaClient.JSON.treeToValue(input, ListRowsInput.class));
            case "getRow":
                return client.getRow()
                        .invoke(call, CodaClient.JSON.treeToValue(input, GetRowInput.class));
            default:
                throw new AssertionError("Unknown Coda operation");
        }
    }
}
