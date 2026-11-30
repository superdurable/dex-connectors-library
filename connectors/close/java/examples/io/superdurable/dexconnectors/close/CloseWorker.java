// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve the read-only Close query on the named close connection. */
public final class CloseWorker {
    private CloseWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(CloseClient.fromProject(storage.load(), "close"));
        }
    }

    private static void serve(CloseClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        java.util.Arrays.<Flow<?>>asList(
                                new ListLeadsFlow(client.listLeads()),
                                new DeleteLeadFlow(client.deleteLead()),
                                new DeleteContactFlow(client.deleteContact()),
                                new DeleteOpportunityFlow(client.deleteOpportunity()),
                                new DeleteTaskFlow(client.deleteTask()),
                                new DeleteNoteFlow(client.deleteNote()),
                                new DeleteCallFlow(client.deleteCall()),
                                new DeleteEmailFlow(client.deleteEmail()),
                                new DeleteSMSFlow(client.deleteSMS()),
                                new DeleteMeetingFlow(client.deleteMeeting()),
                                new UpdateLeadFlow(client.updateLead()),
                                new UpdateContactFlow(client.updateContact()),
                                new UpdateOpportunityFlow(client.updateOpportunity()),
                                new UpdateTaskFlow(client.updateTask()),
                                new UpdateNoteFlow(client.updateNote()),
                                new UpdateCallFlow(client.updateCall()),
                                new UpdateEmailDraftFlow(client.updateEmailDraft()),
                                new UpdateSMSDraftFlow(client.updateSMSDraft()),
                                new UpdateMeetingFlow(client.updateMeeting()),
                                new CreateLeadFlow(client.createLead()),
                                new CreateContactFlow(client.createContact()),
                                new CreateOpportunityFlow(client.createOpportunity()),
                                new CreateTaskFlow(client.createTask()),
                                new CreateNoteFlow(client.createNote()),
                                new LogCallFlow(client.logCall()),
                                new CreateEmailFlow(client.createEmail()),
                                new SendEmailDraftFlow(client.sendEmailDraft()),
                                new CreateSMSFlow(client.createSMS()),
                                new SendSMSDraftFlow(client.sendSMSDraft()),
                                new GetLeadFlow(client.getLead()),
                                new ListContactsFlow(client.listContacts()),
                                new GetContactFlow(client.getContact()),
                                new ListOpportunitiesFlow(client.listOpportunities()),
                                new GetOpportunityFlow(client.getOpportunity()),
                                new ListTasksFlow(client.listTasks()),
                                new GetTaskFlow(client.getTask()),
                                new ListNotesFlow(client.listNotes()),
                                new GetNoteFlow(client.getNote()),
                                new ListCallsFlow(client.listCalls()),
                                new GetCallFlow(client.getCall()),
                                new ListEmailsFlow(client.listEmails()),
                                new GetEmailFlow(client.getEmail()),
                                new ListSMSFlow(client.listSMS()),
                                new GetSMSFlow(client.getSMS()),
                                new ListMeetingsFlow(client.listMeetings()),
                                new GetMeetingFlow(client.getMeeting())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("close-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }
}
