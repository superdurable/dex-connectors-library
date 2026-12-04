// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the resource Flows bound to the named Resend connection. */
public final class ResendWorker {
    private ResendWorker() {}

    /** Serve the project connection or use an explicitly supplied RESEND_API_KEY. */
    public static void main(String[] args) throws Exception {
        String token = System.getenv("RESEND_API_KEY");
        if (token != null) {
            SecretString key = new SecretString(token);
            serve(new ResendClient(call -> key));
            return;
        }
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(ResendClient.fromProject(storage.load(), "resend"));
        }
    }

    private static void serve(ResendClient client) throws Exception {
        Registry registry = new Registry(flows(client));
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("resend-worker").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static java.util.List<Flow<?>> flows(ResendClient client) {
        return Arrays.<Flow<?>>asList(
                new GetEmailFlow(client.getEmail()),
                new ListEmailsFlow(client.listEmails()),
                new GetTemplateFlow(client.getTemplate()),
                new ListTemplatesFlow(client.listTemplates()),
                new GetWebhookFlow(client.getWebhook()),
                new ListWebhooksFlow(client.listWebhooks()),
                new GetWebhookEventFlow(client.getWebhookEvent()),
                new ListWebhookEventsFlow(client.listWebhookEvents()),
                new ListWebhookEventAttemptsFlow(client.listWebhookEventAttempts()),
                new GetInboxFlow(client.getInbox()),
                new ListInboxesFlow(client.listInboxes()),
                new GetInboxThreadFlow(client.getInboxThread()),
                new ListInboxLabelsFlow(client.listInboxLabels()),
                new GetInboxAgentFlow(client.getInboxAgent()),
                new GetAutomationFlow(client.getAutomation()),
                new ListAutomationsFlow(client.listAutomations()),
                new GetAutomationRunFlow(client.getAutomationRun()),
                new ListAutomationRunsFlow(client.listAutomationRuns()),
                new GetContactImportFlow(client.getContactImport()),
                new ListContactImportsFlow(client.listContactImports()),
                new ListContactSegmentsFlow(client.listContactSegments()),
                new ListSegmentContactsFlow(client.listSegmentContacts()),
                new GetContactTopicsFlow(client.getContactTopics()),
                new GetSuppressionFlow(client.getSuppression()),
                new ListSuppressionsFlow(client.listSuppressions()),
                new GetReceivedEmailFlow(client.getReceivedEmail()),
                new ListReceivedEmailsFlow(client.listReceivedEmails()),
                new GetEmailAttachmentFlow(client.getEmailAttachment()),
                new ListEmailAttachmentsFlow(client.listEmailAttachments()),
                new GetReceivedEmailAttachmentFlow(client.getReceivedEmailAttachment()),
                new ListReceivedEmailAttachmentsFlow(client.listReceivedEmailAttachments()),
                new GetDomainClaimFlow(client.getDomainClaim()),
                new ListInboxThreadsFlow(client.listInboxThreads()),
                new SearchInboxThreadsFlow(client.searchInboxThreads()),
                new ListInboxThreadEmailsFlow(client.listInboxThreadEmails()),
                new GetInboxThreadEmailFlow(client.getInboxThreadEmail()),
                new ListInboxDraftsFlow(client.listInboxDrafts()),
                new GetInboxDraftFlow(client.getInboxDraft()),
                new ListBroadcastRecipientsFlow(client.listBroadcastRecipients()),
                new GetContactPropertyFlow(client.getContactProperty()),
                new ListContactPropertiesFlow(client.listContactProperties()),
                new GetEventFlow(client.getEvent()),
                new ListEventsFlow(client.listEvents()),
                new GetUsageFlow(client.getUsage()),
                new GetEmailMetricsFlow(client.getEmailMetrics()),
                new DeleteContactFlow(client.deleteContact()),
                new DeleteDomainFlow(client.deleteDomain()),
                new DeleteTopicFlow(client.deleteTopic()),
                new DeleteSegmentFlow(client.deleteSegment()),
                new DeleteContactPropertyFlow(client.deleteContactProperty()),
                new DeleteBroadcastFlow(client.deleteBroadcast()),
                new DeleteTemplateFlow(client.deleteTemplate()),
                new DeleteSuppressionFlow(client.deleteSuppression()),
                new DeleteWebhookFlow(client.deleteWebhook()),
                new DeleteEventFlow(client.deleteEvent()),
                new DeleteAutomationFlow(client.deleteAutomation()),
                new DeleteInboxFlow(client.deleteInbox()),
                new DeleteInboxLabelFlow(client.deleteInboxLabel()),
                new DeleteInboxThreadFlow(client.deleteInboxThread()),
                new DeleteInboxDraftFlow(client.deleteInboxDraft()),
                new StopAutomationFlow(client.stopAutomation()),
                new PublishTemplateFlow(client.publishTemplate()),
                new CancelBroadcastFlow(client.cancelBroadcast()),
                new VerifyDomainFlow(client.verifyDomain()),
                new CancelScheduledEmailFlow(client.cancelScheduledEmail()),
                new VerifyDomainClaimFlow(client.verifyDomainClaim()),
                new AddContactToSegmentFlow(client.addContactToSegment()),
                new RemoveContactFromSegmentFlow(client.removeContactFromSegment()),
                new UpdateContactFlow(client.updateContact()),
                new UpdateDomainFlow(client.updateDomain()),
                new UpdateSegmentFlow(client.updateSegment()),
                new UpdateTopicFlow(client.updateTopic()),
                new UpdateInboxLabelFlow(client.updateInboxLabel()),
                new UpdateInboxFlow(client.updateInbox()),
                new UpdateInboxThreadFlow(client.updateInboxThread()),
                new AddInboxThreadLabelsFlow(client.addInboxThreadLabels()),
                new SetInboxThreadLabelsFlow(client.setInboxThreadLabels()),
                new RemoveInboxThreadLabelFlow(client.removeInboxThreadLabel()),
                new UpdateInboxAgentFlow(client.updateInboxAgent()),
                new UpdateBroadcastFlow(client.updateBroadcast()),
                new UpdateWebhookFlow(client.updateWebhook()),
                new UpdateInboxDraftFlow(client.updateInboxDraft()),
                new UpdateEventFlow(client.updateEvent()),
                new UpdateScheduledEmailFlow(client.updateScheduledEmail()),
                new UpdateContactPropertyFlow(client.updateContactProperty()),
                new UpdateContactTopicsFlow(client.updateContactTopics()),
                new SendEmailFlow(client.sendEmail()),
                new SendBatchEmailsFlow(client.sendBatchEmails()),
                new UpdateTemplateFlow(client.updateTemplate()),
                new UpdateAutomationFlow(client.updateAutomation()),
                new BatchRemoveSuppressionsFlow(client.batchRemoveSuppressions()),
                new ReplyInboxThreadEmailFlow(client.replyInboxThreadEmail()),
                new ForwardInboxThreadEmailFlow(client.forwardInboxThreadEmail()),
                new CreateInboxDraftFlow(client.createInboxDraft()),
                new DuplicateTemplateFlow(client.duplicateTemplate()),
                new DuplicateAutomationFlow(client.duplicateAutomation()),
                new DuplicateBroadcastFlow(client.duplicateBroadcast()),
                new ReplayWebhookEventFlow(client.replayWebhookEvent()),
                new SendEventFlow(client.sendEvent()),
                new CreateDomainFlow(client.createDomain()),
                new CreateDomainClaimFlow(client.createDomainClaim()),
                new CreateInboxLabelFlow(client.createInboxLabel()),
                new CreateSegmentFlow(client.createSegment()),
                new CreateTopicFlow(client.createTopic()),
                new CreateContactPropertyFlow(client.createContactProperty()),
                new CreateWebhookFlow(client.createWebhook()),
                new CreateEventFlow(client.createEvent()),
                new CreateBroadcastFlow(client.createBroadcast()),
                new CreateTemplateFlow(client.createTemplate()),
                new CreateAutomationFlow(client.createAutomation()),
                new CreateContactFlow(client.createContact()),
                new CreateInboxFlow(client.createInbox()),
                new CreateSuppressionFlow(client.createSuppression()),
                new BatchAddSuppressionsFlow(client.batchAddSuppressions()),
                new SendBroadcastFlow(client.sendBroadcast()),
                new SendInboxDraftFlow(client.sendInboxDraft()),
                new GetLogFlow(client.getLog()),
                new ListLogsFlow(client.listLogs()),
                new ListBroadcastClickedLinksFlow(client.listBroadcastClickedLinks()),
                new GetContactFlow(client.getContact()),
                new ListContactsFlow(client.listContacts()),
                new GetDomainFlow(client.getDomain()),
                new ListDomainsFlow(client.listDomains()),
                new GetSegmentFlow(client.getSegment()),
                new ListSegmentsFlow(client.listSegments()),
                new GetTopicFlow(client.getTopic()),
                new ListTopicsFlow(client.listTopics()),
                new GetBroadcastFlow(client.getBroadcast()),
                new ListBroadcastsFlow(client.listBroadcasts()));
    }
}
