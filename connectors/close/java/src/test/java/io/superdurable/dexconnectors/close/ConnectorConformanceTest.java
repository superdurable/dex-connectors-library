// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    private static final Set<String> OPERATIONS = declaredOperations();

    private static Set<String> declaredOperations() {
        Set<String> ids = new HashSet<>();
        try (java.io.InputStream resource =
                ConnectorConformanceTest.class.getResourceAsStream(
                        "/META-INF/dex-connectors/close/dex-connector.json")) {
            for (JsonNode factory :
                    CloseClient.JSON
                            .readTree(Objects.requireNonNull(resource))
                            .required("factories"))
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
                OPERATIONS,
                "test-secret-key",
                "getLead-missing-key",
                "getLead-oversize");
    }

    @Override
    protected boolean isMutationScenario(String operation) {
        return !OPERATIONS.contains(operation);
    }

    @Override
    protected boolean replayMutation(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            java.util.function.IntSupplier attempted,
            java.util.function.IntSupplier sent)
            throws Exception {
        CloseClient client =
                new CloseClient(credentials, "https://api.close.com/api/v1", transport, 4 << 20);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "updateLead":
                MutationScenarios.replay(
                        client.updateLead(),
                        call,
                        CloseClient.JSON.treeToValue(input, UpdateLeadInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateContact":
                MutationScenarios.replay(
                        client.updateContact(),
                        call,
                        CloseClient.JSON.treeToValue(input, UpdateContactInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateOpportunity":
                MutationScenarios.replay(
                        client.updateOpportunity(),
                        call,
                        CloseClient.JSON.treeToValue(input, UpdateOpportunityInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateTask":
                MutationScenarios.replay(
                        client.updateTask(),
                        call,
                        CloseClient.JSON.treeToValue(input, UpdateTaskInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateNote":
                MutationScenarios.replay(
                        client.updateNote(),
                        call,
                        CloseClient.JSON.treeToValue(input, UpdateNoteInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateCall":
                MutationScenarios.replay(
                        client.updateCall(),
                        call,
                        CloseClient.JSON.treeToValue(input, UpdateCallInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateEmailDraft":
                MutationScenarios.replay(
                        client.updateEmailDraft(),
                        call,
                        CloseClient.JSON.treeToValue(input, UpdateEmailDraftInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateSMSDraft":
                MutationScenarios.replay(
                        client.updateSMSDraft(),
                        call,
                        CloseClient.JSON.treeToValue(input, UpdateSMSDraftInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "updateMeeting":
                MutationScenarios.replay(
                        client.updateMeeting(),
                        call,
                        CloseClient.JSON.treeToValue(input, UpdateMeetingInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createLead":
                MutationScenarios.replay(
                        client.createLead(),
                        call,
                        CloseClient.JSON.treeToValue(input, CreateLeadInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createContact":
                MutationScenarios.replay(
                        client.createContact(),
                        call,
                        CloseClient.JSON.treeToValue(input, CreateContactInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createOpportunity":
                MutationScenarios.replay(
                        client.createOpportunity(),
                        call,
                        CloseClient.JSON.treeToValue(input, CreateOpportunityInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createTask":
                MutationScenarios.replay(
                        client.createTask(),
                        call,
                        CloseClient.JSON.treeToValue(input, CreateTaskInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createNote":
                MutationScenarios.replay(
                        client.createNote(),
                        call,
                        CloseClient.JSON.treeToValue(input, CreateNoteInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "logCall":
                MutationScenarios.replay(
                        client.logCall(),
                        call,
                        CloseClient.JSON.treeToValue(input, LogCallInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createEmail":
                MutationScenarios.replay(
                        client.createEmail(),
                        call,
                        CloseClient.JSON.treeToValue(input, CreateEmailInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "sendEmailDraft":
                MutationScenarios.replay(
                        client.sendEmailDraft(),
                        call,
                        CloseClient.JSON.treeToValue(input, SendEmailDraftInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "createSMS":
                MutationScenarios.replay(
                        client.createSMS(),
                        call,
                        CloseClient.JSON.treeToValue(input, CreateSMSInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "sendSMSDraft":
                MutationScenarios.replay(
                        client.sendSMSDraft(),
                        call,
                        CloseClient.JSON.treeToValue(input, SendSMSDraftInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteLead":
                MutationScenarios.replay(
                        client.deleteLead(),
                        call,
                        CloseClient.JSON.treeToValue(input, DeleteLeadInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteContact":
                MutationScenarios.replay(
                        client.deleteContact(),
                        call,
                        CloseClient.JSON.treeToValue(input, DeleteContactInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteOpportunity":
                MutationScenarios.replay(
                        client.deleteOpportunity(),
                        call,
                        CloseClient.JSON.treeToValue(input, DeleteOpportunityInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteTask":
                MutationScenarios.replay(
                        client.deleteTask(),
                        call,
                        CloseClient.JSON.treeToValue(input, DeleteTaskInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteNote":
                MutationScenarios.replay(
                        client.deleteNote(),
                        call,
                        CloseClient.JSON.treeToValue(input, DeleteNoteInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteCall":
                MutationScenarios.replay(
                        client.deleteCall(),
                        call,
                        CloseClient.JSON.treeToValue(input, DeleteCallInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteEmail":
                MutationScenarios.replay(
                        client.deleteEmail(),
                        call,
                        CloseClient.JSON.treeToValue(input, DeleteEmailInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteSMS":
                MutationScenarios.replay(
                        client.deleteSMS(),
                        call,
                        CloseClient.JSON.treeToValue(input, DeleteSMSInput.class),
                        scenario,
                        attempted,
                        sent);
                return true;
            case "deleteMeeting":
                MutationScenarios.replay(
                        client.deleteMeeting(),
                        call,
                        CloseClient.JSON.treeToValue(input, DeleteMeetingInput.class),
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
