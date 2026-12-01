// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.util.Arrays;
import java.util.HashSet;

class ConnectorConformanceTest extends QueryScenarios {
    private static final String ORIGIN = "https://www.zohoapis.com/crm/v8";

    ConnectorConformanceTest() {
        super("../../../../conformance/connectors/zoho/crm/scenarios.json", ORIGIN, "zoho-crm",
                new HashSet<>(Arrays.asList("findRecords", "getRecord", "listModifiedRecords", "listModuleFields")),
                "synthetic-access", "", "");
    }

    @Override protected boolean isMutationScenario(String operation) {
        return "upsertRecord".equals(operation) || "updateRecord".equals(operation);
    }

    @Override protected boolean includesOperation(String operation) {
        return !isMutationScenario(operation);
    }

    @Override protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario,
            CredentialProvider<SecretString> credentials, ProviderHttpTransport transport, int limit)
            throws Exception {
        ZohoCrmClient client = new ZohoCrmClient(
                ignored -> new ZohoCredentials("zoho-us-oauth", credentials.resolve(call),
                        new SecretString(""), "", new SecretString(""), "https://www.zohoapis.com"),
                limit, "", transport, request -> { throw new AssertionError("Unexpected token exchange"); });
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "findRecords":
                return client.findRecords().invoke(call, RecordResults.JSON.treeToValue(input, FindRecordsInput.class));
            case "getRecord":
                return client.getRecord().invoke(call, RecordResults.JSON.treeToValue(input, GetRecordInput.class));
            case "listModifiedRecords":
                return client.listModifiedRecords().invoke(call, RecordResults.JSON.treeToValue(input, ListModifiedRecordsInput.class));
            case "listModuleFields":
                return client.listModuleFields().invoke(call, RecordResults.JSON.treeToValue(input, ListModuleFieldsInput.class));
            default:
                throw new AssertionError("Unexpected Zoho CRM operation");
        }
    }
}
