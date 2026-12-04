// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zohocrm;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.sdk.Call;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.QueryAttempt;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;
import java.util.Arrays;
import java.util.HashSet;
import java.util.function.IntSupplier;

class ConnectorConformanceTest extends QueryScenarios {
    private static final String ORIGIN = "https://www.zohoapis.com/crm/v8";

    ConnectorConformanceTest() {
        super("../../../../conformance/connectors/zoho/crm/scenarios.json", ORIGIN, "zoho-crm",
                new HashSet<>(Arrays.asList("findRecords", "getRecord", "listModifiedRecords", "listModuleFields", "upsertRecord", "updateRecord")),
                "synthetic-access", "", "");
    }

    @Override protected boolean replayMutation(Call call, JsonNode scenario,
            CredentialProvider<SecretString> credentials, ProviderHttpTransport transport,
            IntSupplier attempted, IntSupplier sent) throws Exception {
        switch (scenario.required("operation").asText()) {
            case "upsertRecord":
                MutationScenarios.replay(client(credentials, transport, ZohoCrmClient.DEFAULT_LIMIT).upsertRecord(),
                        call, RecordResults.JSON.treeToValue(scenario.required("input"), UpsertRecordInput.class),
                        scenario, attempted, sent);
                return true;
            case "updateRecord":
                MutationScenarios.replay(client(credentials, transport, ZohoCrmClient.DEFAULT_LIMIT).updateRecord(),
                        call, RecordResults.JSON.treeToValue(scenario.required("input"), UpdateRecordInput.class),
                        scenario, attempted, sent);
                return true;
            default:
                return false;
        }
    }

    @Override protected QueryAttempt<?> invokeScenario(Call call, JsonNode scenario,
            CredentialProvider<SecretString> credentials, ProviderHttpTransport transport, int limit)
            throws Exception {
        ZohoCrmClient client = client(credentials, transport, limit);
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

    private static ZohoCrmClient client(CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport, long limit) {
        return new ZohoCrmClient(
                call -> new ZohoCredentials("zoho-us-oauth", credentials.resolve(call),
                        new SecretString(""), "", new SecretString(""), "https://www.zohoapis.com"),
                limit, "", transport, request -> { throw new AssertionError("Unexpected token exchange"); });
    }
}
