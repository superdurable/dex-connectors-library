// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import type { Connection } from '@superdurable/connector-resend';
import { GetEmailFlow } from './get-email.js';
import { ListEmailsFlow } from './list-emails.js';
import { GetTopicFlow } from './get-topic.js';
import { ListTopicsFlow } from './list-topics.js';
import { GetSegmentFlow } from './get-segment.js';
import { ListSegmentsFlow } from './list-segments.js';
import { ListSegmentContactsFlow } from './list-segment-contacts.js';
import { ListContactSegmentsFlow } from './list-contact-segments.js';
import { GetContactTopicsFlow } from './get-contact-topics.js';
import { GetBroadcastFlow } from './get-broadcast.js';
import { ListBroadcastsFlow } from './list-broadcasts.js';
import { GetContactFlow } from './get-contact.js';
import { ListContactsFlow } from './list-contacts.js';
import { GetDomainFlow } from './get-domain.js';
import { ListDomainsFlow } from './list-domains.js';
import { GetTemplateFlow } from './get-template.js';
import { ListTemplatesFlow } from './list-templates.js';
import { ListSuppressionsFlow } from './list-suppressions.js';
import { GetSuppressionFlow } from './get-suppression.js';
import { GetWebhookFlow } from './get-webhook.js';
import { ListWebhooksFlow } from './list-webhooks.js';
import { ListWebhookEventsFlow } from './list-webhook-events.js';
import { GetWebhookEventFlow } from './get-webhook-event.js';
import { GetAutomationFlow } from './get-automation.js';
import { ListAutomationsFlow } from './list-automations.js';
import { ListAutomationRunsFlow } from './list-automation-runs.js';
import { GetAutomationRunFlow } from './get-automation-run.js';
import { GetInboxAgentFlow } from './get-inbox-agent.js';
import { ListInboxLabelsFlow } from './list-inbox-labels.js';
import { GetInboxThreadFlow } from './get-inbox-thread.js';
import { GetDomainClaimFlow } from './get-domain-claim.js';

import { ListEmailAttachmentsFlow } from './list-email-attachments.js';
import { GetEmailAttachmentFlow } from './get-email-attachment.js';
import { ListReceivedEmailsFlow } from './list-received-emails.js';
import { GetReceivedEmailFlow } from './get-received-email.js';
import { ListReceivedEmailAttachmentsFlow } from './list-received-email-attachments.js';
import { GetReceivedEmailAttachmentFlow } from './get-received-email-attachment.js';
import { ListContactImportsFlow } from './list-contact-imports.js';
import { GetContactImportFlow } from './get-contact-import.js';
import { ListBroadcastClickedLinksFlow } from './list-broadcast-clicked-links.js';
import { ListLogsFlow } from './list-logs.js';
import { ListInboxThreadsFlow } from './list-inbox-threads.js';
import { SearchInboxThreadsFlow } from './search-inbox-threads.js';
import { ListInboxThreadEmailsFlow } from './list-inbox-thread-emails.js';
import { GetInboxThreadEmailFlow } from './get-inbox-thread-email.js';
import { ListInboxDraftsFlow } from './list-inbox-drafts.js';
import { GetInboxDraftFlow } from './get-inbox-draft.js';
import { ListBroadcastRecipientsFlow } from './list-broadcast-recipients.js';
import { GetContactPropertyFlow } from './get-contact-property.js';
import { ListContactPropertiesFlow } from './list-contact-properties.js';
import { GetEventFlow } from './get-event.js';
import { ListEventsFlow } from './list-events.js';
import { GetUsageFlow } from './get-usage.js';
import { GetEmailMetricsFlow } from './get-email-metrics.js';
import { DeleteContactFlow } from './delete-contact.js';
import { DeleteDomainFlow } from './delete-domain.js';
import { DeleteTopicFlow } from './delete-topic.js';
import { DeleteSegmentFlow } from './delete-segment.js';
import { DeleteContactPropertyFlow } from './delete-contact-property.js';
import { DeleteBroadcastFlow } from './delete-broadcast.js';
import { DeleteTemplateFlow } from './delete-template.js';
import { DeleteSuppressionFlow } from './delete-suppression.js';
import { DeleteWebhookFlow } from './delete-webhook.js';
import { DeleteEventFlow } from './delete-event.js';
import { DeleteAutomationFlow } from './delete-automation.js';
import { DeleteInboxFlow } from './delete-inbox.js';
import { DeleteInboxLabelFlow } from './delete-inbox-label.js';
import { DeleteInboxThreadFlow } from './delete-inbox-thread.js';
import { DeleteInboxDraftFlow } from './delete-inbox-draft.js';
import { StopAutomationFlow } from './stop-automation.js';
import { PublishTemplateFlow } from './publish-template.js';
import { CancelBroadcastFlow } from './cancel-broadcast.js';
import { VerifyDomainFlow } from './verify-domain.js';
import { CancelScheduledEmailFlow } from './cancel-scheduled-email.js';
import { VerifyDomainClaimFlow } from './verify-domain-claim.js';
import { AddContactToSegmentFlow } from './add-contact-to-segment.js';
import { RemoveContactFromSegmentFlow } from './remove-contact-from-segment.js';
import { UpdateContactFlow } from './update-contact.js';
import { UpdateDomainFlow } from './update-domain.js';
import { UpdateSegmentFlow } from './update-segment.js';
import { UpdateTopicFlow } from './update-topic.js';
import { UpdateInboxLabelFlow } from './update-inbox-label.js';
import { UpdateInboxFlow } from './update-inbox.js';
import { UpdateInboxThreadFlow } from './update-inbox-thread.js';
import { AddInboxThreadLabelsFlow } from './add-inbox-thread-labels.js';
import { SetInboxThreadLabelsFlow } from './set-inbox-thread-labels.js';
import { RemoveInboxThreadLabelFlow } from './remove-inbox-thread-label.js';
import { UpdateInboxAgentFlow } from './update-inbox-agent.js';
import { UpdateBroadcastFlow } from './update-broadcast.js';
import { UpdateWebhookFlow } from './update-webhook.js';
import { UpdateInboxDraftFlow } from './update-inbox-draft.js';
import { SendBatchEmailsFlow } from './send-batch-emails.js';
import { UpdateEventFlow } from './update-event.js';
import { UpdateScheduledEmailFlow } from './update-scheduled-email.js';
import { UpdateContactPropertyFlow } from './update-contact-property.js';
import { UpdateContactTopicsFlow } from './update-contact-topics.js';
import { UpdateTemplateFlow } from './update-template.js';
import { UpdateAutomationFlow } from './update-automation.js';
import { BatchRemoveSuppressionsFlow } from './batch-remove-suppressions.js';
import { ReplyInboxThreadEmailFlow } from './reply-inbox-thread-email.js';
import { ForwardInboxThreadEmailFlow } from './forward-inbox-thread-email.js';
import { CreateInboxDraftFlow } from './create-inbox-draft.js';
import { SendInboxDraftFlow } from './send-inbox-draft.js';
import { DuplicateAutomationFlow } from './duplicate-automation.js';
import { DuplicateBroadcastFlow } from './duplicate-broadcast.js';
import { DuplicateTemplateFlow } from './duplicate-template.js';
import { ReplayWebhookEventFlow } from './replay-webhook-event.js';
import { SendEventFlow } from './send-event.js';
import { CreateContactFlow } from './create-contact.js';
import { CreateInboxFlow } from './create-inbox.js';
import { CreateSuppressionFlow } from './create-suppression.js';
import { BatchAddSuppressionsFlow } from './batch-add-suppressions.js';
import { SendBroadcastFlow } from './send-broadcast.js';
import { CreateDomainFlow } from './create-domain.js';
import { CreateDomainClaimFlow } from './create-domain-claim.js';
import { CreateInboxLabelFlow } from './create-inbox-label.js';
import { CreateSegmentFlow } from './create-segment.js';
import { CreateTopicFlow } from './create-topic.js';
import { CreateContactPropertyFlow } from './create-contact-property.js';
import { CreateWebhookFlow } from './create-webhook.js';
import { CreateEventFlow } from './create-event.js';
import { CreateBroadcastFlow } from './create-broadcast.js';
import { CreateTemplateFlow } from './create-template.js';
import { CreateAutomationFlow } from './create-automation.js';
import { GetLogFlow } from './get-log.js';
import { ListWebhookEventAttemptsFlow } from './list-webhook-event-attempts.js';
import { GetInboxFlow } from './get-inbox.js';
import { ListInboxesFlow } from './list-inboxes.js';

/** Bind the runnable resource Flows to a named Resend connection. */
export function resourceFlows(connection: Connection) {
  return {
    listEmailAttachments: new ListEmailAttachmentsFlow(connection),
    getEmailAttachment: new GetEmailAttachmentFlow(connection),
    listReceivedEmails: new ListReceivedEmailsFlow(connection),
    getReceivedEmail: new GetReceivedEmailFlow(connection),
    listReceivedEmailAttachments: new ListReceivedEmailAttachmentsFlow(connection),
    getReceivedEmailAttachment: new GetReceivedEmailAttachmentFlow(connection),
    listContactImports: new ListContactImportsFlow(connection),
    getContactImport: new GetContactImportFlow(connection),
    listBroadcastClickedLinks: new ListBroadcastClickedLinksFlow(connection),
    listLogs: new ListLogsFlow(connection),
    listInboxThreads: new ListInboxThreadsFlow(connection),
    searchInboxThreads: new SearchInboxThreadsFlow(connection),
    listInboxThreadEmails: new ListInboxThreadEmailsFlow(connection),
    getInboxThreadEmail: new GetInboxThreadEmailFlow(connection),
    listInboxDrafts: new ListInboxDraftsFlow(connection),
    getInboxDraft: new GetInboxDraftFlow(connection),
    listBroadcastRecipients: new ListBroadcastRecipientsFlow(connection),
    getContactProperty: new GetContactPropertyFlow(connection),
    listContactProperties: new ListContactPropertiesFlow(connection),
    getEvent: new GetEventFlow(connection),
    listEvents: new ListEventsFlow(connection),
    getUsage: new GetUsageFlow(connection),
    getEmailMetrics: new GetEmailMetricsFlow(connection),
    deleteContact: new DeleteContactFlow(connection),
    deleteDomain: new DeleteDomainFlow(connection),
    deleteTopic: new DeleteTopicFlow(connection),
    deleteSegment: new DeleteSegmentFlow(connection),
    deleteContactProperty: new DeleteContactPropertyFlow(connection),
    deleteBroadcast: new DeleteBroadcastFlow(connection),
    deleteTemplate: new DeleteTemplateFlow(connection),
    deleteSuppression: new DeleteSuppressionFlow(connection),
    deleteWebhook: new DeleteWebhookFlow(connection),
    deleteEvent: new DeleteEventFlow(connection),
    deleteAutomation: new DeleteAutomationFlow(connection),
    deleteInbox: new DeleteInboxFlow(connection),
    deleteInboxLabel: new DeleteInboxLabelFlow(connection),
    deleteInboxThread: new DeleteInboxThreadFlow(connection),
    deleteInboxDraft: new DeleteInboxDraftFlow(connection),
    stopAutomation: new StopAutomationFlow(connection),
    publishTemplate: new PublishTemplateFlow(connection),
    cancelBroadcast: new CancelBroadcastFlow(connection),
    verifyDomain: new VerifyDomainFlow(connection),
    cancelScheduledEmail: new CancelScheduledEmailFlow(connection),
    verifyDomainClaim: new VerifyDomainClaimFlow(connection),
    addContactToSegment: new AddContactToSegmentFlow(connection),
    removeContactFromSegment: new RemoveContactFromSegmentFlow(connection),
    updateContact: new UpdateContactFlow(connection),
    updateDomain: new UpdateDomainFlow(connection),
    updateSegment: new UpdateSegmentFlow(connection),
    updateTopic: new UpdateTopicFlow(connection),
    updateInboxLabel: new UpdateInboxLabelFlow(connection),
    updateInbox: new UpdateInboxFlow(connection),
    updateInboxThread: new UpdateInboxThreadFlow(connection),
    addInboxThreadLabels: new AddInboxThreadLabelsFlow(connection),
    setInboxThreadLabels: new SetInboxThreadLabelsFlow(connection),
    removeInboxThreadLabel: new RemoveInboxThreadLabelFlow(connection),
    updateInboxAgent: new UpdateInboxAgentFlow(connection),
    updateBroadcast: new UpdateBroadcastFlow(connection),
    updateWebhook: new UpdateWebhookFlow(connection),
    updateInboxDraft: new UpdateInboxDraftFlow(connection),
    sendBatchEmails: new SendBatchEmailsFlow(connection),
    updateEvent: new UpdateEventFlow(connection),
    updateScheduledEmail: new UpdateScheduledEmailFlow(connection),
    updateContactProperty: new UpdateContactPropertyFlow(connection),
    updateContactTopics: new UpdateContactTopicsFlow(connection),
    updateTemplate: new UpdateTemplateFlow(connection),
    updateAutomation: new UpdateAutomationFlow(connection),
    batchRemoveSuppressions: new BatchRemoveSuppressionsFlow(connection),
    replyInboxThreadEmail: new ReplyInboxThreadEmailFlow(connection),
    forwardInboxThreadEmail: new ForwardInboxThreadEmailFlow(connection),
    createInboxDraft: new CreateInboxDraftFlow(connection),
    sendInboxDraft: new SendInboxDraftFlow(connection),
    duplicateAutomation: new DuplicateAutomationFlow(connection),
    duplicateBroadcast: new DuplicateBroadcastFlow(connection),
    duplicateTemplate: new DuplicateTemplateFlow(connection),
    replayWebhookEvent: new ReplayWebhookEventFlow(connection),
    sendEvent: new SendEventFlow(connection),
    createContact: new CreateContactFlow(connection),
    createInbox: new CreateInboxFlow(connection),
    createSuppression: new CreateSuppressionFlow(connection),
    batchAddSuppressions: new BatchAddSuppressionsFlow(connection),
    sendBroadcast: new SendBroadcastFlow(connection),
    createDomain: new CreateDomainFlow(connection),
    createDomainClaim: new CreateDomainClaimFlow(connection),
    createInboxLabel: new CreateInboxLabelFlow(connection),
    createSegment: new CreateSegmentFlow(connection),
    createTopic: new CreateTopicFlow(connection),
    createContactProperty: new CreateContactPropertyFlow(connection),
    createWebhook: new CreateWebhookFlow(connection),
    createEvent: new CreateEventFlow(connection),
    createBroadcast: new CreateBroadcastFlow(connection),
    createTemplate: new CreateTemplateFlow(connection),
    createAutomation: new CreateAutomationFlow(connection),
    getLog: new GetLogFlow(connection),
    listWebhookEventAttempts: new ListWebhookEventAttemptsFlow(connection),
    getInbox: new GetInboxFlow(connection),
    listInboxes: new ListInboxesFlow(connection),
    getEmail: new GetEmailFlow(connection),
    listEmails: new ListEmailsFlow(connection),
    getTopic: new GetTopicFlow(connection),
    listTopics: new ListTopicsFlow(connection),
    getSegment: new GetSegmentFlow(connection),
    listSegments: new ListSegmentsFlow(connection),
    listSegmentContacts: new ListSegmentContactsFlow(connection),
    listContactSegments: new ListContactSegmentsFlow(connection),
    getContactTopics: new GetContactTopicsFlow(connection),
    getBroadcast: new GetBroadcastFlow(connection),
    listBroadcasts: new ListBroadcastsFlow(connection),
    getContact: new GetContactFlow(connection),
    listContacts: new ListContactsFlow(connection),
    getDomain: new GetDomainFlow(connection),
    listDomains: new ListDomainsFlow(connection),
    getTemplate: new GetTemplateFlow(connection),
    listTemplates: new ListTemplatesFlow(connection),
    listSuppressions: new ListSuppressionsFlow(connection),
    getSuppression: new GetSuppressionFlow(connection),
    getWebhook: new GetWebhookFlow(connection),
    listWebhooks: new ListWebhooksFlow(connection),
    listWebhookEvents: new ListWebhookEventsFlow(connection),
    getWebhookEvent: new GetWebhookEventFlow(connection),
    getAutomation: new GetAutomationFlow(connection),
    listAutomations: new ListAutomationsFlow(connection),
    listAutomationRuns: new ListAutomationRunsFlow(connection),
    getAutomationRun: new GetAutomationRunFlow(connection),
    getInboxAgent: new GetInboxAgentFlow(connection),
    listInboxLabels: new ListInboxLabelsFlow(connection),
    getInboxThread: new GetInboxThreadFlow(connection),
    getDomainClaim: new GetDomainClaimFlow(connection),
  };
}
