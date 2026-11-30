// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;
import java.util.function.IntSupplier;

class ConnectorConformanceTest extends QueryScenarios {
    static final String ORIGIN = "https://sandbox.plaid.com";

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/plaid/scenarios.json",
                ORIGIN,
                "plaid",
                new HashSet<>(Arrays.asList("getAccounts", "getItem", "removeItem")),
                "",
                "",
                "");
    }

    private PlaidClient client(JsonNode scenario, ProviderHttpTransport http) {
        String name = scenario.required("name").asText();
        return new PlaidClient(
                call ->
                        name.endsWith("-missing-credentials")
                                ? null
                                : new PlaidClient.Credentials(
                                        new SecretString("sample-plaid-client-id"),
                                        new SecretString("sample-plaid-secret"),
                                        new SecretString("sample-plaid-access-token")),
                http,
                name.endsWith("-over-limit") ? 12 : 1048576,
                ORIGIN);
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credential,
            ProviderHttpTransport http,
            IntSupplier attempted,
            IntSupplier sent)
            throws Exception {
        if (!scenario.required("operation").asText().equals("removeItem")) return false;
        MutationScenarios.replay(
                client(scenario, http).removeItem(),
                call,
                PlaidClient.JSON.treeToValue(scenario.required("input"), RemoveItemInput.class),
                scenario,
                attempted,
                sent);
        return true;
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credential,
            ProviderHttpTransport http,
            int limit)
            throws Exception {
        PlaidClient client = client(scenario, http);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getItem":
                return client.getItem()
                        .invoke(call, PlaidClient.JSON.treeToValue(input, GetItemInput.class));
            case "getAccounts":
                return client.getAccounts()
                        .invoke(call, PlaidClient.JSON.treeToValue(input, GetAccountsInput.class));
            default:
                throw new AssertionError("unknown Plaid query");
        }
    }
}
