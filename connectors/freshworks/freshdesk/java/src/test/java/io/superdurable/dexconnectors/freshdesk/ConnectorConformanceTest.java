// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;
import java.util.function.IntSupplier;

class ConnectorConformanceTest extends QueryScenarios {
    static final String TOKEN = "freshdeskTestKey0123456789";
    static final String FIXTURE =
            "../../../../conformance/connectors/freshworks/freshdesk/scenarios.json";
    private static final String ENDPOINT = "https://support.freshdesk.com/api/v2";
    private static final Set<String> OPERATIONS =
            new HashSet<>(
                    Arrays.asList(
                            "getTicket",
                            "searchTickets",
                            "updateTicket",
                            "createTicket",
                            "addNote"));

    ConnectorConformanceTest() {
        super(FIXTURE, ENDPOINT, "freshdesk", OPERATIONS, TOKEN, "", "");
    }

    @Override
    protected boolean includesOperation(String operation) {
        return OPERATIONS.contains(operation);
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> token,
            ProviderHttpTransport transport,
            IntSupplier attempted,
            IntSupplier sent)
            throws Exception {
        FreshdeskClient client = new FreshdeskClient(ENDPOINT, 0, token, transport);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "createTicket":
                MutationScenarios.replay(
                        client.createTicket(),
                        call,
                        FreshdeskClient.JSON.treeToValue(input, CreateTicketInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateTicket":
                MutationScenarios.replay(
                        client.updateTicket(),
                        call,
                        FreshdeskClient.JSON.treeToValue(input, UpdateTicketInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "addNote":
                MutationScenarios.replay(
                        client.addNote(),
                        call,
                        FreshdeskClient.JSON.treeToValue(input, AddNoteInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            default:
                return false;
        }
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> token,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        FreshdeskClient client = new FreshdeskClient(ENDPOINT, limit, token, transport);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getTicket":
                return client.getTicket()
                        .invoke(
                                call,
                                FreshdeskClient.JSON.treeToValue(input, GetTicketInput.class));
            case "searchTickets":
                return client.searchTickets()
                        .invoke(
                                call,
                                FreshdeskClient.JSON.treeToValue(input, SearchTicketsInput.class));
            default:
                throw new AssertionError("Unexpected Freshdesk query");
        }
    }
}
