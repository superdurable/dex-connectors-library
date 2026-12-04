// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;

@Tag("dex-dev")
class RecordFlowTest {

    @TempDir Path directory;

    @Test
    void retryListLeads() throws Exception {
        try (Fixture api = new Fixture("listLeads")) {
            LeadPage result =
                    read(
                            new ListLeadsFlow(api.client.listLeads()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListLeadsFlow.ListLeadsRequest.class),
                            LeadPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetLead() throws Exception {
        try (Fixture api = new Fixture("getLead")) {
            Lead result =
                    read(
                            new GetLeadFlow(api.client.getLead()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetLeadFlow.GetLeadRequest.class),
                            Lead.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListContacts() throws Exception {
        try (Fixture api = new Fixture("listContacts")) {
            ContactPage result =
                    read(
                            new ListContactsFlow(api.client.listContacts()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListContactsFlow.ListContactsRequest.class),
                            ContactPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetContact() throws Exception {
        try (Fixture api = new Fixture("getContact")) {
            Contact result =
                    read(
                            new GetContactFlow(api.client.getContact()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetContactFlow.GetContactRequest.class),
                            Contact.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListOpportunities() throws Exception {
        try (Fixture api = new Fixture("listOpportunities")) {
            OpportunityPage result =
                    read(
                            new ListOpportunitiesFlow(api.client.listOpportunities()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListOpportunitiesFlow.ListOpportunitiesRequest.class),
                            OpportunityPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetOpportunity() throws Exception {
        try (Fixture api = new Fixture("getOpportunity")) {
            Opportunity result =
                    read(
                            new GetOpportunityFlow(api.client.getOpportunity()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetOpportunityFlow.GetOpportunityRequest.class),
                            Opportunity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListTasks() throws Exception {
        try (Fixture api = new Fixture("listTasks")) {
            TaskPage result =
                    read(
                            new ListTasksFlow(api.client.listTasks()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListTasksFlow.ListTasksRequest.class),
                            TaskPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetTask() throws Exception {
        try (Fixture api = new Fixture("getTask")) {
            Task result =
                    read(
                            new GetTaskFlow(api.client.getTask()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetTaskFlow.GetTaskRequest.class),
                            Task.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListNotes() throws Exception {
        try (Fixture api = new Fixture("listNotes")) {
            NotePage result =
                    read(
                            new ListNotesFlow(api.client.listNotes()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListNotesFlow.ListNotesRequest.class),
                            NotePage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetNote() throws Exception {
        try (Fixture api = new Fixture("getNote")) {
            Note result =
                    read(
                            new GetNoteFlow(api.client.getNote()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetNoteFlow.GetNoteRequest.class),
                            Note.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListCalls() throws Exception {
        try (Fixture api = new Fixture("listCalls")) {
            CallPage result =
                    read(
                            new ListCallsFlow(api.client.listCalls()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListCallsFlow.ListCallsRequest.class),
                            CallPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetCall() throws Exception {
        try (Fixture api = new Fixture("getCall")) {
            CallActivity result =
                    read(
                            new GetCallFlow(api.client.getCall()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetCallFlow.GetCallRequest.class),
                            CallActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListEmails() throws Exception {
        try (Fixture api = new Fixture("listEmails")) {
            EmailPage result =
                    read(
                            new ListEmailsFlow(api.client.listEmails()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListEmailsFlow.ListEmailsRequest.class),
                            EmailPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetEmail() throws Exception {
        try (Fixture api = new Fixture("getEmail")) {
            EmailActivity result =
                    read(
                            new GetEmailFlow(api.client.getEmail()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetEmailFlow.GetEmailRequest.class),
                            EmailActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListSMS() throws Exception {
        try (Fixture api = new Fixture("listSMS")) {
            SMSPage result =
                    read(
                            new ListSMSFlow(api.client.listSMS()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListSMSFlow.ListSMSRequest.class),
                            SMSPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetSMS() throws Exception {
        try (Fixture api = new Fixture("getSMS")) {
            SMSActivity result =
                    read(
                            new GetSMSFlow(api.client.getSMS()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), GetSMSFlow.GetSMSRequest.class),
                            SMSActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryListMeetings() throws Exception {
        try (Fixture api = new Fixture("listMeetings")) {
            MeetingPage result =
                    read(
                            new ListMeetingsFlow(api.client.listMeetings()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    ListMeetingsFlow.ListMeetingsRequest.class),
                            MeetingPage.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryGetMeeting() throws Exception {
        try (Fixture api = new Fixture("getMeeting")) {
            MeetingActivity result =
                    read(
                            new GetMeetingFlow(api.client.getMeeting()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    GetMeetingFlow.GetMeetingRequest.class),
                            MeetingActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryDeleteLead() throws Exception {
        try (Fixture api = new Fixture("deleteLead")) {
            DeletedLead result =
                    read(
                            new DeleteLeadFlow(api.client.deleteLead()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    DeleteLeadFlow.DeleteLeadRequest.class),
                            DeletedLead.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryDeleteContact() throws Exception {
        try (Fixture api = new Fixture("deleteContact")) {
            DeletedContact result =
                    read(
                            new DeleteContactFlow(api.client.deleteContact()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    DeleteContactFlow.DeleteContactRequest.class),
                            DeletedContact.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryDeleteOpportunity() throws Exception {
        try (Fixture api = new Fixture("deleteOpportunity")) {
            DeletedOpportunity result =
                    read(
                            new DeleteOpportunityFlow(api.client.deleteOpportunity()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    DeleteOpportunityFlow.DeleteOpportunityRequest.class),
                            DeletedOpportunity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryDeleteTask() throws Exception {
        try (Fixture api = new Fixture("deleteTask")) {
            DeletedTask result =
                    read(
                            new DeleteTaskFlow(api.client.deleteTask()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    DeleteTaskFlow.DeleteTaskRequest.class),
                            DeletedTask.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryDeleteNote() throws Exception {
        try (Fixture api = new Fixture("deleteNote")) {
            DeletedNote result =
                    read(
                            new DeleteNoteFlow(api.client.deleteNote()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    DeleteNoteFlow.DeleteNoteRequest.class),
                            DeletedNote.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryDeleteCall() throws Exception {
        try (Fixture api = new Fixture("deleteCall")) {
            DeletedCall result =
                    read(
                            new DeleteCallFlow(api.client.deleteCall()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    DeleteCallFlow.DeleteCallRequest.class),
                            DeletedCall.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryDeleteEmail() throws Exception {
        try (Fixture api = new Fixture("deleteEmail")) {
            DeletedEmail result =
                    read(
                            new DeleteEmailFlow(api.client.deleteEmail()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    DeleteEmailFlow.DeleteEmailRequest.class),
                            DeletedEmail.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryDeleteSMS() throws Exception {
        try (Fixture api = new Fixture("deleteSMS")) {
            DeletedSMS result =
                    read(
                            new DeleteSMSFlow(api.client.deleteSMS()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    DeleteSMSFlow.DeleteSMSRequest.class),
                            DeletedSMS.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryDeleteMeeting() throws Exception {
        try (Fixture api = new Fixture("deleteMeeting")) {
            DeletedMeeting result =
                    read(
                            new DeleteMeetingFlow(api.client.deleteMeeting()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"),
                                    DeleteMeetingFlow.DeleteMeetingRequest.class),
                            DeletedMeeting.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryUpdateLead() throws Exception {
        try (Fixture api = new Fixture("updateLead")) {
            Lead result =
                    read(
                            new UpdateLeadFlow(api.client.updateLead()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), UpdateLeadInput.class),
                            Lead.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryUpdateContact() throws Exception {
        try (Fixture api = new Fixture("updateContact")) {
            Contact result =
                    read(
                            new UpdateContactFlow(api.client.updateContact()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), UpdateContactInput.class),
                            Contact.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryUpdateOpportunity() throws Exception {
        try (Fixture api = new Fixture("updateOpportunity")) {
            Opportunity result =
                    read(
                            new UpdateOpportunityFlow(api.client.updateOpportunity()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), UpdateOpportunityInput.class),
                            Opportunity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryUpdateTask() throws Exception {
        try (Fixture api = new Fixture("updateTask")) {
            Task result =
                    read(
                            new UpdateTaskFlow(api.client.updateTask()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), UpdateTaskInput.class),
                            Task.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryUpdateNote() throws Exception {
        try (Fixture api = new Fixture("updateNote")) {
            Note result =
                    read(
                            new UpdateNoteFlow(api.client.updateNote()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), UpdateNoteInput.class),
                            Note.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryUpdateCall() throws Exception {
        try (Fixture api = new Fixture("updateCall")) {
            CallActivity result =
                    read(
                            new UpdateCallFlow(api.client.updateCall()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), UpdateCallInput.class),
                            CallActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryUpdateEmailDraft() throws Exception {
        try (Fixture api = new Fixture("updateEmailDraft")) {
            EmailActivity result =
                    read(
                            new UpdateEmailDraftFlow(api.client.updateEmailDraft()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), UpdateEmailDraftInput.class),
                            EmailActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryUpdateSMSDraft() throws Exception {
        try (Fixture api = new Fixture("updateSMSDraft")) {
            SMSActivity result =
                    read(
                            new UpdateSMSDraftFlow(api.client.updateSMSDraft()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), UpdateSMSDraftInput.class),
                            SMSActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryUpdateMeeting() throws Exception {
        try (Fixture api = new Fixture("updateMeeting")) {
            MeetingActivity result =
                    read(
                            new UpdateMeetingFlow(api.client.updateMeeting()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), UpdateMeetingInput.class),
                            MeetingActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(3, api.sent.get());
        }
    }

    @Test
    void retryCreateLead() throws Exception {
        try (Fixture api = new Fixture("createLead")) {
            Lead result =
                    read(
                            new CreateLeadFlow(api.client.createLead()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), CreateLeadInput.class),
                            Lead.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryCreateContact() throws Exception {
        try (Fixture api = new Fixture("createContact")) {
            Contact result =
                    read(
                            new CreateContactFlow(api.client.createContact()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), CreateContactInput.class),
                            Contact.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryCreateOpportunity() throws Exception {
        try (Fixture api = new Fixture("createOpportunity")) {
            Opportunity result =
                    read(
                            new CreateOpportunityFlow(api.client.createOpportunity()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), CreateOpportunityInput.class),
                            Opportunity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryCreateTask() throws Exception {
        try (Fixture api = new Fixture("createTask")) {
            Task result =
                    read(
                            new CreateTaskFlow(api.client.createTask()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), CreateTaskInput.class),
                            Task.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryCreateNote() throws Exception {
        try (Fixture api = new Fixture("createNote")) {
            Note result =
                    read(
                            new CreateNoteFlow(api.client.createNote()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), CreateNoteInput.class),
                            Note.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryLogCall() throws Exception {
        try (Fixture api = new Fixture("logCall")) {
            CallActivity result =
                    read(
                            new LogCallFlow(api.client.logCall()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), LogCallInput.class),
                            CallActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryCreateEmail() throws Exception {
        try (Fixture api = new Fixture("createEmail")) {
            EmailActivity result =
                    read(
                            new CreateEmailFlow(api.client.createEmail()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), CreateEmailInput.class),
                            EmailActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retrySendEmailDraft() throws Exception {
        try (Fixture api = new Fixture("sendEmailDraft")) {
            EmailActivity result =
                    read(
                            new SendEmailDraftFlow(api.client.sendEmailDraft()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), SendEmailDraftInput.class),
                            EmailActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retryCreateSMS() throws Exception {
        try (Fixture api = new Fixture("createSMS")) {
            SMSActivity result =
                    read(
                            new CreateSMSFlow(api.client.createSMS()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), CreateSMSInput.class),
                            SMSActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    @Test
    void retrySendSMSDraft() throws Exception {
        try (Fixture api = new Fixture("sendSMSDraft")) {
            SMSActivity result =
                    read(
                            new SendSMSDraftFlow(api.client.sendSMSDraft()),
                            CloseClient.JSON.treeToValue(
                                    api.scenario.required("input"), SendSMSDraftInput.class),
                            SMSActivity.class);
            assertEquals(
                    api.scenario.at("/expected/output"),
                    CloseClient.JSON.readTree(CloseClient.JSON.writeValueAsBytes(result)));
            assertEquals(2, api.sent.get());
        }
    }

    private <I, O> O read(Flow<I> flow, I input, Class<O> output) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(Collections.<Flow<?>>singletonList(flow));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        directory.resolve("blobs").toString(), 16L << 20));
                Client client = new Client(registry, cache, new ClientOptions(address))) {
            FutureTask<Void> serving;
            O value;
            try (Worker worker =
                    new Worker(
                            registry,
                            cache,
                            WorkerOptions.newBuilder().serverAddress(address).build())) {
                serving =
                        new FutureTask<>(
                                () -> {
                                    worker.start();
                                    return null;
                                });
                new Thread(serving, "close-worker").start();
                worker.waitPullRegistered(Duration.ofSeconds(30));
                String flowId = "close-" + UUID.randomUUID();
                client.startFlow(flow, flowId, input);
                FlowResult result = client.waitForFlow(flowId, Duration.ofSeconds(30));
                assertEquals(FlowStatus.COMPLETED, result.getStatus(), result.getErrorMessage());
                value = result.getSingleOutput(output);
            }
            serving.get(30, TimeUnit.SECONDS);
            return value;
        }
    }

    static final class Fixture implements AutoCloseable {
        final java.util.concurrent.atomic.AtomicInteger sent =
                new java.util.concurrent.atomic.AtomicInteger();
        final com.sun.net.httpserver.HttpServer server;
        final CloseClient client;

        final JsonNode scenario;

        Fixture(String operation) throws Exception {
            String fixture =
                    System.getenv()
                            .getOrDefault(
                                    "CONNECTOR_CONFORMANCE_FIXTURE",
                                    "../../../conformance/connectors/close/scenarios.json");
            scenario =
                    java.util.stream.StreamSupport.stream(
                                    CloseClient.JSON
                                            .readTree(Paths.get(fixture).toFile())
                                            .required("scenarios")
                                            .spliterator(),
                                    false)
                            .filter(
                                    s -> {
                                        if (!operation.equals(s.path("operation").asText()))
                                            return false;
                                        if (operation.startsWith("send"))
                                            return (operation + "-read-after-unknown-sent")
                                                    .equals(s.path("name").asText());
                                        if (operation.startsWith("create")
                                                || operation.equals("logCall"))
                                            return (operation + "-resend-after-unknown")
                                                    .equals(s.path("name").asText());
                                        if (operation.startsWith("update"))
                                            return (operation + "-confirm-partial-update")
                                                    .equals(s.path("name").asText());
                                        if (operation.startsWith("delete"))
                                            return (operation + "-confirm-after-unknown-and-404")
                                                    .equals(s.path("name").asText());
                                        return Arrays.asList("listed", "found")
                                                .contains(s.at("/expected/branch").asText());
                                    })
                            .findFirst()
                            .get();
            server =
                    com.sun.net.httpserver.HttpServer.create(
                            new java.net.InetSocketAddress("127.0.0.1", 0), 0);
            String origin = "http://127.0.0.1:" + server.getAddress().getPort();
            client = CloseClient.fromProject(exampleProject(origin + "/api/v1"), "close");
            server.createContext("/api/v1", this::answer);
            server.start();
        }

        void answer(com.sun.net.httpserver.HttpExchange exchange) throws IOException {
            try {
                assertEquals(
                        "Basic dGVzdC1zZWNyZXQta2V5Og==",
                        exchange.getRequestHeaders().getFirst("Authorization"));
                int attempt = sent.incrementAndGet();
                boolean recordedAttempts = scenario.required("exchanges").size() > 1;
                JsonNode recorded =
                        scenario.required("exchanges").required(recordedAttempts ? attempt - 1 : 0);
                int status =
                        !recordedAttempts && attempt == 1
                                ? 503
                                : recorded.required("status").asInt();
                assertEquals(recorded.required("method").asText(), exchange.getRequestMethod());
                assertEquals(
                        recorded.required("path").asText(), exchange.getRequestURI().getPath());
                if (recorded.has("requestBody")) {
                    assertEquals(
                            "application/json",
                            exchange.getRequestHeaders().getFirst("Content-Type"));
                    assertEquals(
                            recorded.required("requestBody"),
                            CloseClient.JSON.readTree(exchange.getRequestBody()));
                }
                Map<String, List<String>> params = new TreeMap<>();
                String query = exchange.getRequestURI().getRawQuery();
                if (query != null) {
                    for (String pair : query.split("&")) {
                        String[] parts = pair.split("=", 2);
                        params.computeIfAbsent(parts[0], k -> new ArrayList<>()).add(parts[1]);
                    }
                }
                assertEquals(
                        recorded.has("query")
                                ? recorded.get("query")
                                : CloseClient.JSON.createObjectNode(),
                        CloseClient.JSON.valueToTree(params));
                String body = recorded.required("body").asText();
                byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
                exchange.sendResponseHeaders(status, bytes.length);
                exchange.getResponseBody().write(bytes);
            } finally {
                exchange.close();
            }
        }

        public void close() {
            server.stop(0);
        }
    }

    static LoadedProject exampleProject(String origin) throws IOException {
        InMemoryObjectStore objects = new InMemoryObjectStore();
        Scope scope = new Scope("close-directory", "preview");
        ObjectMapper json = new ObjectMapper();
        ObjectNode credentials = json.createObjectNode().put("api_key", "test-secret-key");
        ConnectionStore connections = new ConnectionStore(objects, scope);
        connections.replaceCredential(
                new ConnectionKey("close", "close"),
                0,
                new CredentialMaterial(credentials, null, "apiKey"));
        ConfigurationStore configs = new ConfigurationStore(objects, scope);
        ConnectionConfiguration entry =
                new ConnectionConfiguration(
                        "close",
                        "close",
                        "github.com/superdurable/dex-connectors-library/connectors/close/go",
                        "close",
                        json.createObjectNode()
                                .put("baseUrl", origin)
                                .put("timeout", 0)
                                .put("maxResponseBytes", 0));
        Configuration written =
                configs.writeConfiguration(
                                0, Configuration.newBuilder(scope, 1).addConnection(entry).build())
                        .getConfiguration();
        return ProjectConfigurationLoader.loadProjectFromObjectStore(
                objects, scope, configs.freezeConfiguration(written.getRevision()), null);
    }
}
