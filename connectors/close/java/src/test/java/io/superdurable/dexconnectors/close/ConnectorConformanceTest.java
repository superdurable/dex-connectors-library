// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    private static final Set<String> QUERIES = declaredQueries();

    private static Set<String> declaredQueries() {
        Set<String> ids = new HashSet<>();
        try (java.io.InputStream resource =
                ConnectorConformanceTest.class.getResourceAsStream(
                        "/META-INF/dex-connectors/close/dex-connector.json")) {
            for (JsonNode factory :
                    CloseClient.JSON
                            .readTree(Objects.requireNonNull(resource))
                            .required("factories"))
                if ("query".equals(factory.required("kind").asText()))
                    ids.add(factory.required("operationId").asText());
            return Collections.unmodifiableSet(ids);
        } catch (java.io.IOException error) {
            throw new IllegalStateException("Invalid Close package metadata", error);
        }
    }

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/close/scenarios.json",
                "https://api.close.com",
                "close",
                QUERIES,
                "test-secret-key",
                "getLead-missing-key",
                "getLead-oversize");
    }

    @Override
    protected boolean isMutationScenario(String operation) {
        return !QUERIES.contains(operation);
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        CloseClient client =
                new CloseClient(credentials, "https://api.close.com/api/v1", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "listLeads":
                return client.listLeads()
                        .invoke(call, CloseClient.JSON.treeToValue(input, ListLeadsInput.class));
            case "getLead":
                return client.getLead()
                        .invoke(call, CloseClient.JSON.treeToValue(input, GetLeadInput.class));
            case "listContacts":
                return client.listContacts()
                        .invoke(call, CloseClient.JSON.treeToValue(input, ListContactsInput.class));
            case "getContact":
                return client.getContact()
                        .invoke(call, CloseClient.JSON.treeToValue(input, GetContactInput.class));
            case "listOpportunities":
                return client.listOpportunities()
                        .invoke(
                                call,
                                CloseClient.JSON.treeToValue(input, ListOpportunitiesInput.class));
            case "getOpportunity":
                return client.getOpportunity()
                        .invoke(
                                call,
                                CloseClient.JSON.treeToValue(input, GetOpportunityInput.class));
            case "listTasks":
                return client.listTasks()
                        .invoke(call, CloseClient.JSON.treeToValue(input, ListTasksInput.class));
            case "getTask":
                return client.getTask()
                        .invoke(call, CloseClient.JSON.treeToValue(input, GetTaskInput.class));
            case "listNotes":
                return client.listNotes()
                        .invoke(call, CloseClient.JSON.treeToValue(input, ListNotesInput.class));
            case "getNote":
                return client.getNote()
                        .invoke(call, CloseClient.JSON.treeToValue(input, GetNoteInput.class));
            case "listCalls":
                return client.listCalls()
                        .invoke(call, CloseClient.JSON.treeToValue(input, ListCallsInput.class));
            case "getCall":
                return client.getCall()
                        .invoke(call, CloseClient.JSON.treeToValue(input, GetCallInput.class));
            case "listEmails":
                return client.listEmails()
                        .invoke(call, CloseClient.JSON.treeToValue(input, ListEmailsInput.class));
            case "getEmail":
                return client.getEmail()
                        .invoke(call, CloseClient.JSON.treeToValue(input, GetEmailInput.class));
            case "listSMS":
                return client.listSMS()
                        .invoke(call, CloseClient.JSON.treeToValue(input, ListSMSInput.class));
            case "getSMS":
                return client.getSMS()
                        .invoke(call, CloseClient.JSON.treeToValue(input, GetSMSInput.class));
            case "listMeetings":
                return client.listMeetings()
                        .invoke(call, CloseClient.JSON.treeToValue(input, ListMeetingsInput.class));
            case "getMeeting":
                return client.getMeeting()
                        .invoke(call, CloseClient.JSON.treeToValue(input, GetMeetingInput.class));
            default:
                throw new AssertionError("Unrecognized Close query");
        }
    }
}
