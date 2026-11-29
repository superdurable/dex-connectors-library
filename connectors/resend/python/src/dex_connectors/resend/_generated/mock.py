# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AccountUsage, AccountUsageEmails, Automation, AutomationConnection, AutomationPage, AutomationReference, AutomationRun, AutomationRunPage, AutomationStatus, AutomationStep, BatchAddSuppressionsInput, BatchRemoveSuppressionsInput, Broadcast, BroadcastClickedLink, BroadcastClickedLinkPage, BroadcastPage, BroadcastRecipient, BroadcastRecipientPage, BroadcastReference, CancelBroadcastInput, CancelScheduledEmailInput, ChangeInboxThreadLabelsInput, Contact, ContactImport, ContactImportCounts, ContactImportPage, ContactPage, ContactProperty, ContactPropertyPage, ContactPropertyReference, ContactReference, ContactSegmentInput, ContactSegmentReference, ContactTopic, ContactTopicPage, ContactTopicSubscription, CreateAutomationInput, CreateBroadcastInput, CreateContactInput, CreateContactPropertyInput, CreateDomainClaimInput, CreateDomainInput, CreateEventInput, CreateInboxDraftInput, CreateInboxInput, CreateInboxLabelInput, CreateSegmentInput, CreateSuppressionInput, CreateTemplateInput, CreateTopicInput, CreateWebhookInput, DeleteAutomationInput, DeleteBroadcastInput, DeleteContactInput, DeleteContactPropertyInput, DeleteDomainInput, DeleteEventInput, DeleteInboxDraftInput, DeleteInboxInput, DeleteInboxLabelInput, DeleteInboxThreadInput, DeleteSegmentInput, DeleteSuppressionInput, DeleteTemplateInput, DeleteTopicInput, DeleteWebhookInput, DeletedAutomation, DeletedBroadcast, DeletedContact, DeletedContactProperty, DeletedDomain, DeletedEvent, DeletedInbox, DeletedInboxDraft, DeletedInboxLabel, DeletedInboxThread, DeletedSegment, DeletedSuppression, DeletedTemplate, DeletedTopic, DeletedWebhook, Domain, DomainClaim, DomainClaimRecord, DomainPage, DomainReference, DuplicateAutomationInput, DuplicateBroadcastInput, DuplicateTemplateInput, Email, EmailAttachment, EmailAttachmentPage, EmailMetrics, EmailPage, EmailReference, Event, EventPage, EventReference, EventSendReference, ForwardInboxThreadEmailInput, GetAutomationInput, GetAutomationRunInput, GetBroadcastInput, GetContactImportInput, GetContactInput, GetContactPropertyInput, GetContactTopicsInput, GetDomainClaimInput, GetDomainInput, GetEmailAttachmentInput, GetEmailInput, GetEmailMetricsInput, GetEventInput, GetInboxAgentInput, GetInboxDraftInput, GetInboxInput, GetInboxThreadEmailInput, GetInboxThreadInput, GetLogInput, GetReceivedEmailAttachmentInput, GetReceivedEmailInput, GetSegmentInput, GetSuppressionInput, GetTemplateInput, GetTopicInput, GetUsageInput, GetWebhookEventInput, GetWebhookInput, Inbox, InboxAgentReference, InboxAgentSettings, InboxDraft, InboxDraftPage, InboxDraftReference, InboxLabel, InboxLabelList, InboxLabelReference, InboxPage, InboxReference, InboxThread, InboxThreadEmail, InboxThreadEmailPage, InboxThreadLabelList, InboxThreadPage, InboxThreadReference, ListAutomationRunsInput, ListAutomationsInput, ListBroadcastClickedLinksInput, ListBroadcastRecipientsInput, ListBroadcastsInput, ListContactImportsInput, ListContactPropertiesInput, ListContactSegmentsInput, ListContactsInput, ListDomainsInput, ListEmailAttachmentsInput, ListEmailsInput, ListEventsInput, ListInboxDraftsInput, ListInboxLabelsInput, ListInboxThreadEmailsInput, ListInboxThreadsInput, ListInboxesInput, ListLogsInput, ListReceivedEmailAttachmentsInput, ListReceivedEmailsInput, ListSegmentContactsInput, ListSegmentsInput, ListSuppressionsInput, ListTemplatesInput, ListTopicsInput, ListWebhookEventAttemptsInput, ListWebhookEventsInput, ListWebhooksInput, PublishTemplateInput, ReceivedEmail, ReceivedEmailPage, RemoveInboxThreadLabelInput, RemovedContactSegment, RemovedSuppressionBatch, ReplayWebhookEventInput, ReplyInboxThreadEmailInput, RequestLog, RequestLogPage, SearchInboxThreadsInput, Segment, SegmentPage, SegmentReference, SendBatchEmailsInput, SendBroadcastInput, SendEmailInput, SendEventInput, SendInboxDraftInput, SentEmail, SentEmailPage, SentInboxDraft, SentInboxThreadEmail, StopAutomationInput, Suppression, SuppressionBatch, SuppressionPage, SuppressionReference, Template, TemplatePage, TemplateReference, TemplateVariable, Topic, TopicPage, TopicReference, UpdateAutomationInput, UpdateBroadcastInput, UpdateContactInput, UpdateContactPropertyInput, UpdateContactTopicsInput, UpdateDomainInput, UpdateEventInput, UpdateInboxAgentInput, UpdateInboxDraftInput, UpdateInboxInput, UpdateInboxLabelInput, UpdateInboxThreadInput, UpdateScheduledEmailInput, UpdateSegmentInput, UpdateTemplateInput, UpdateTopicInput, UpdateWebhookInput, UpdatedContactTopics, UsageCounters, VerifyDomainClaimInput, VerifyDomainInput, Webhook, WebhookEvent, WebhookEventAttempt, WebhookEventAttemptPage, WebhookEventPage, WebhookPage, WebhookReference
from .definitions import CONNECTOR_ID, ADDED, ADD_CONTACT_TO_SEGMENT_DEFINITION, ADD_INBOX_THREAD_LABELS_DEFINITION, BATCH_ADD_SUPPRESSIONS_DEFINITION, BATCH_REMOVE_SUPPRESSIONS_DEFINITION, CANCELLED, CANCEL_BROADCAST_DEFINITION, CANCEL_SCHEDULED_EMAIL_DEFINITION, CREATED, CREATE_AUTOMATION_DEFINITION, CREATE_BROADCAST_DEFINITION, CREATE_CONTACT_DEFINITION, CREATE_CONTACT_PROPERTY_DEFINITION, CREATE_DOMAIN_CLAIM_DEFINITION, CREATE_DOMAIN_DEFINITION, CREATE_EVENT_DEFINITION, CREATE_INBOX_DEFINITION, CREATE_INBOX_DRAFT_DEFINITION, CREATE_INBOX_LABEL_DEFINITION, CREATE_SEGMENT_DEFINITION, CREATE_SUPPRESSION_DEFINITION, CREATE_TEMPLATE_DEFINITION, CREATE_TOPIC_DEFINITION, CREATE_WEBHOOK_DEFINITION, DEFECT, DELETED, DELETE_AUTOMATION_DEFINITION, DELETE_BROADCAST_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_CONTACT_PROPERTY_DEFINITION, DELETE_DOMAIN_DEFINITION, DELETE_EVENT_DEFINITION, DELETE_INBOX_DEFINITION, DELETE_INBOX_DRAFT_DEFINITION, DELETE_INBOX_LABEL_DEFINITION, DELETE_INBOX_THREAD_DEFINITION, DELETE_SEGMENT_DEFINITION, DELETE_SUPPRESSION_DEFINITION, DELETE_TEMPLATE_DEFINITION, DELETE_TOPIC_DEFINITION, DELETE_WEBHOOK_DEFINITION, DUPLICATED, DUPLICATE_AUTOMATION_DEFINITION, DUPLICATE_BROADCAST_DEFINITION, DUPLICATE_TEMPLATE_DEFINITION, FORWARD_INBOX_THREAD_EMAIL_DEFINITION, FOUND, GET_AUTOMATION_DEFINITION, GET_AUTOMATION_RUN_DEFINITION, GET_BROADCAST_DEFINITION, GET_CONTACT_DEFINITION, GET_CONTACT_IMPORT_DEFINITION, GET_CONTACT_PROPERTY_DEFINITION, GET_CONTACT_TOPICS_DEFINITION, GET_DOMAIN_CLAIM_DEFINITION, GET_DOMAIN_DEFINITION, GET_EMAIL_ATTACHMENT_DEFINITION, GET_EMAIL_DEFINITION, GET_EMAIL_METRICS_DEFINITION, GET_EVENT_DEFINITION, GET_INBOX_AGENT_DEFINITION, GET_INBOX_DEFINITION, GET_INBOX_DRAFT_DEFINITION, GET_INBOX_THREAD_DEFINITION, GET_INBOX_THREAD_EMAIL_DEFINITION, GET_LOG_DEFINITION, GET_RECEIVED_EMAIL_ATTACHMENT_DEFINITION, GET_RECEIVED_EMAIL_DEFINITION, GET_SEGMENT_DEFINITION, GET_SUPPRESSION_DEFINITION, GET_TEMPLATE_DEFINITION, GET_TOPIC_DEFINITION, GET_USAGE_DEFINITION, GET_WEBHOOK_DEFINITION, GET_WEBHOOK_EVENT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_AUTOMATIONS_DEFINITION, LIST_AUTOMATION_RUNS_DEFINITION, LIST_BROADCASTS_DEFINITION, LIST_BROADCAST_CLICKED_LINKS_DEFINITION, LIST_BROADCAST_RECIPIENTS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_IMPORTS_DEFINITION, LIST_CONTACT_PROPERTIES_DEFINITION, LIST_CONTACT_SEGMENTS_DEFINITION, LIST_DOMAINS_DEFINITION, LIST_EMAILS_DEFINITION, LIST_EMAIL_ATTACHMENTS_DEFINITION, LIST_EVENTS_DEFINITION, LIST_INBOXES_DEFINITION, LIST_INBOX_DRAFTS_DEFINITION, LIST_INBOX_LABELS_DEFINITION, LIST_INBOX_THREADS_DEFINITION, LIST_INBOX_THREAD_EMAILS_DEFINITION, LIST_LOGS_DEFINITION, LIST_RECEIVED_EMAILS_DEFINITION, LIST_RECEIVED_EMAIL_ATTACHMENTS_DEFINITION, LIST_SEGMENTS_DEFINITION, LIST_SEGMENT_CONTACTS_DEFINITION, LIST_SUPPRESSIONS_DEFINITION, LIST_TEMPLATES_DEFINITION, LIST_TOPICS_DEFINITION, LIST_WEBHOOKS_DEFINITION, LIST_WEBHOOK_EVENTS_DEFINITION, LIST_WEBHOOK_EVENT_ATTEMPTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, PUBLISHED, PUBLISH_TEMPLATE_DEFINITION, REMOVED, REMOVE_CONTACT_FROM_SEGMENT_DEFINITION, REMOVE_INBOX_THREAD_LABEL_DEFINITION, REPLAYED, REPLAY_WEBHOOK_EVENT_DEFINITION, REPLY_INBOX_THREAD_EMAIL_DEFINITION, SEARCH_INBOX_THREADS_DEFINITION, SEND_BATCH_EMAILS_DEFINITION, SEND_BROADCAST_DEFINITION, SEND_EMAIL_DEFINITION, SEND_EVENT_DEFINITION, SEND_INBOX_DRAFT_DEFINITION, SENT, SET_INBOX_THREAD_LABELS_DEFINITION, STOPPED, STOP_AUTOMATION_DEFINITION, UNCERTAIN, UPDATED, UPDATE_AUTOMATION_DEFINITION, UPDATE_BROADCAST_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_CONTACT_PROPERTY_DEFINITION, UPDATE_CONTACT_TOPICS_DEFINITION, UPDATE_DOMAIN_DEFINITION, UPDATE_EVENT_DEFINITION, UPDATE_INBOX_AGENT_DEFINITION, UPDATE_INBOX_DEFINITION, UPDATE_INBOX_DRAFT_DEFINITION, UPDATE_INBOX_LABEL_DEFINITION, UPDATE_INBOX_THREAD_DEFINITION, UPDATE_SCHEDULED_EMAIL_DEFINITION, UPDATE_SEGMENT_DEFINITION, UPDATE_TEMPLATE_DEFINITION, UPDATE_TOPIC_DEFINITION, UPDATE_WEBHOOK_DEFINITION, VERIFICATION_STARTED, VERIFY_DOMAIN_CLAIM_DEFINITION, VERIFY_DOMAIN_DEFINITION

def send_email_sent(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(SENT, value, failure)

setattr(send_email_sent, '__module__', "dex_connectors.resend.resendmock")

def send_email_provider_rejected(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_email_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def send_email_invalid_response(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(send_email_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def send_email_defect(value: SentEmail, failure: Failure | None = None) -> Case[SentEmail]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_email_defect, '__module__', "dex_connectors.resend.resendmock")

def send_email_retry(failure: Failure, after_seconds: float = 0) -> Case[SentEmail]:
    return Case.retry(failure, after_seconds)

setattr(send_email_retry, '__module__', "dex_connectors.resend.resendmock")

def send_email_default() -> Case[SentEmail]:
    return Case.branch_result(SENT, SentEmail(id='5f9f777d-04e0-482a-bb65-088bb5bd44a4'))

setattr(send_email_default, '__module__', "dex_connectors.resend.resendmock")

def get_email_found(value: Email, failure: Failure | None = None) -> Case[Email]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_email_found, '__module__', "dex_connectors.resend.resendmock")

def get_email_not_found(value: Email, failure: Failure | None = None) -> Case[Email]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_email_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_email_provider_rejected(value: Email, failure: Failure | None = None) -> Case[Email]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_email_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_email_invalid_response(value: Email, failure: Failure | None = None) -> Case[Email]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_email_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_email_defect(value: Email, failure: Failure | None = None) -> Case[Email]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_email_defect, '__module__', "dex_connectors.resend.resendmock")

def get_email_retry(failure: Failure, after_seconds: float = 0) -> Case[Email]:
    return Case.retry(failure, after_seconds)

setattr(get_email_retry, '__module__', "dex_connectors.resend.resendmock")

def get_email_default() -> Case[Email]:
    return Case.branch_result(FOUND, Email(id='5f9f777d-04e0-482a-bb65-088bb5bd44a4', from_='Acme <hello@example.test>', to=('reader@example.test',), subject='Welcome', created_at='2026-10-26T12:00:00Z'))

setattr(get_email_default, '__module__', "dex_connectors.resend.resendmock")

def list_emails_listed(value: EmailPage, failure: Failure | None = None) -> Case[EmailPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_emails_listed, '__module__', "dex_connectors.resend.resendmock")

def list_emails_provider_rejected(value: EmailPage, failure: Failure | None = None) -> Case[EmailPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_emails_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_emails_invalid_response(value: EmailPage, failure: Failure | None = None) -> Case[EmailPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_emails_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_emails_defect(value: EmailPage, failure: Failure | None = None) -> Case[EmailPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_emails_defect, '__module__', "dex_connectors.resend.resendmock")

def list_emails_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailPage]:
    return Case.retry(failure, after_seconds)

setattr(list_emails_retry, '__module__', "dex_connectors.resend.resendmock")

def list_emails_default() -> Case[EmailPage]:
    return Case.branch_result(LISTED, EmailPage(data=(Email(id='5f9f777d-04e0-482a-bb65-088bb5bd44a4', from_='Acme <hello@example.test>', to=('reader@example.test',), subject='Welcome', created_at='2026-10-26T12:00:00Z'),), has_more=False))

setattr(list_emails_default, '__module__', "dex_connectors.resend.resendmock")

def get_topic_found(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_topic_found, '__module__', "dex_connectors.resend.resendmock")

def get_topic_not_found(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_topic_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_topic_provider_rejected(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_topic_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_topic_invalid_response(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_topic_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_topic_defect(value: Topic, failure: Failure | None = None) -> Case[Topic]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_topic_defect, '__module__', "dex_connectors.resend.resendmock")

def get_topic_retry(failure: Failure, after_seconds: float = 0) -> Case[Topic]:
    return Case.retry(failure, after_seconds)

setattr(get_topic_retry, '__module__', "dex_connectors.resend.resendmock")

def get_topic_default() -> Case[Topic]:
    return Case.branch_result(FOUND, Topic(id='topic-1', name='News', default_subscription='opt_in', visibility='public'))

setattr(get_topic_default, '__module__', "dex_connectors.resend.resendmock")

def list_topics_listed(value: TopicPage, failure: Failure | None = None) -> Case[TopicPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_topics_listed, '__module__', "dex_connectors.resend.resendmock")

def list_topics_provider_rejected(value: TopicPage, failure: Failure | None = None) -> Case[TopicPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_topics_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_topics_invalid_response(value: TopicPage, failure: Failure | None = None) -> Case[TopicPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_topics_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_topics_defect(value: TopicPage, failure: Failure | None = None) -> Case[TopicPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_topics_defect, '__module__', "dex_connectors.resend.resendmock")

def list_topics_retry(failure: Failure, after_seconds: float = 0) -> Case[TopicPage]:
    return Case.retry(failure, after_seconds)

setattr(list_topics_retry, '__module__', "dex_connectors.resend.resendmock")

def list_topics_default() -> Case[TopicPage]:
    return Case.branch_result(LISTED, TopicPage(data=(Topic(id='topic-1', name='News', default_subscription='opt_in', visibility='public'),), has_more=False))

setattr(list_topics_default, '__module__', "dex_connectors.resend.resendmock")

def list_email_attachments_listed(value: EmailAttachmentPage, failure: Failure | None = None) -> Case[EmailAttachmentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_email_attachments_listed, '__module__', "dex_connectors.resend.resendmock")

def list_email_attachments_provider_rejected(value: EmailAttachmentPage, failure: Failure | None = None) -> Case[EmailAttachmentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_email_attachments_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_email_attachments_invalid_response(value: EmailAttachmentPage, failure: Failure | None = None) -> Case[EmailAttachmentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_email_attachments_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_email_attachments_defect(value: EmailAttachmentPage, failure: Failure | None = None) -> Case[EmailAttachmentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_email_attachments_defect, '__module__', "dex_connectors.resend.resendmock")

def list_email_attachments_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailAttachmentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_email_attachments_retry, '__module__', "dex_connectors.resend.resendmock")

def list_email_attachments_default() -> Case[EmailAttachmentPage]:
    return Case.branch_result(LISTED, EmailAttachmentPage(data=(EmailAttachment(id='attachment-1', filename='invoice.pdf', content_type='application/pdf', size=1024),), has_more=False))

setattr(list_email_attachments_default, '__module__', "dex_connectors.resend.resendmock")

def get_email_attachment_found(value: EmailAttachment, failure: Failure | None = None) -> Case[EmailAttachment]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_email_attachment_found, '__module__', "dex_connectors.resend.resendmock")

def get_email_attachment_not_found(value: EmailAttachment, failure: Failure | None = None) -> Case[EmailAttachment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_email_attachment_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_email_attachment_provider_rejected(value: EmailAttachment, failure: Failure | None = None) -> Case[EmailAttachment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_email_attachment_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_email_attachment_invalid_response(value: EmailAttachment, failure: Failure | None = None) -> Case[EmailAttachment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_email_attachment_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_email_attachment_defect(value: EmailAttachment, failure: Failure | None = None) -> Case[EmailAttachment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_email_attachment_defect, '__module__', "dex_connectors.resend.resendmock")

def get_email_attachment_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailAttachment]:
    return Case.retry(failure, after_seconds)

setattr(get_email_attachment_retry, '__module__', "dex_connectors.resend.resendmock")

def get_email_attachment_default() -> Case[EmailAttachment]:
    return Case.branch_result(FOUND, EmailAttachment(id='attachment-1', filename='invoice.pdf', content_type='application/pdf', size=1024))

setattr(get_email_attachment_default, '__module__', "dex_connectors.resend.resendmock")

def list_received_emails_listed(value: ReceivedEmailPage, failure: Failure | None = None) -> Case[ReceivedEmailPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_received_emails_listed, '__module__', "dex_connectors.resend.resendmock")

def list_received_emails_provider_rejected(value: ReceivedEmailPage, failure: Failure | None = None) -> Case[ReceivedEmailPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_received_emails_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_received_emails_invalid_response(value: ReceivedEmailPage, failure: Failure | None = None) -> Case[ReceivedEmailPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_received_emails_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_received_emails_defect(value: ReceivedEmailPage, failure: Failure | None = None) -> Case[ReceivedEmailPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_received_emails_defect, '__module__', "dex_connectors.resend.resendmock")

def list_received_emails_retry(failure: Failure, after_seconds: float = 0) -> Case[ReceivedEmailPage]:
    return Case.retry(failure, after_seconds)

setattr(list_received_emails_retry, '__module__', "dex_connectors.resend.resendmock")

def list_received_emails_default() -> Case[ReceivedEmailPage]:
    return Case.branch_result(LISTED, ReceivedEmailPage(data=(ReceivedEmail(id='received-1', from_='sender@example.test', to=('inbox@example.test',), subject='Hello'),), has_more=False))

setattr(list_received_emails_default, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_found(value: ReceivedEmail, failure: Failure | None = None) -> Case[ReceivedEmail]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_received_email_found, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_not_found(value: ReceivedEmail, failure: Failure | None = None) -> Case[ReceivedEmail]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_received_email_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_provider_rejected(value: ReceivedEmail, failure: Failure | None = None) -> Case[ReceivedEmail]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_received_email_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_invalid_response(value: ReceivedEmail, failure: Failure | None = None) -> Case[ReceivedEmail]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_received_email_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_defect(value: ReceivedEmail, failure: Failure | None = None) -> Case[ReceivedEmail]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_received_email_defect, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_retry(failure: Failure, after_seconds: float = 0) -> Case[ReceivedEmail]:
    return Case.retry(failure, after_seconds)

setattr(get_received_email_retry, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_default() -> Case[ReceivedEmail]:
    return Case.branch_result(FOUND, ReceivedEmail(id='received-1', from_='sender@example.test', to=('inbox@example.test',), subject='Hello'))

setattr(get_received_email_default, '__module__', "dex_connectors.resend.resendmock")

def list_received_email_attachments_listed(value: EmailAttachmentPage, failure: Failure | None = None) -> Case[EmailAttachmentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_received_email_attachments_listed, '__module__', "dex_connectors.resend.resendmock")

def list_received_email_attachments_provider_rejected(value: EmailAttachmentPage, failure: Failure | None = None) -> Case[EmailAttachmentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_received_email_attachments_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_received_email_attachments_invalid_response(value: EmailAttachmentPage, failure: Failure | None = None) -> Case[EmailAttachmentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_received_email_attachments_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_received_email_attachments_defect(value: EmailAttachmentPage, failure: Failure | None = None) -> Case[EmailAttachmentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_received_email_attachments_defect, '__module__', "dex_connectors.resend.resendmock")

def list_received_email_attachments_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailAttachmentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_received_email_attachments_retry, '__module__', "dex_connectors.resend.resendmock")

def list_received_email_attachments_default() -> Case[EmailAttachmentPage]:
    return Case.branch_result(LISTED, EmailAttachmentPage(data=(EmailAttachment(id='attachment-1', filename='invoice.pdf', content_type='application/pdf', size=1024),), has_more=False))

setattr(list_received_email_attachments_default, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_attachment_found(value: EmailAttachment, failure: Failure | None = None) -> Case[EmailAttachment]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_received_email_attachment_found, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_attachment_not_found(value: EmailAttachment, failure: Failure | None = None) -> Case[EmailAttachment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_received_email_attachment_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_attachment_provider_rejected(value: EmailAttachment, failure: Failure | None = None) -> Case[EmailAttachment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_received_email_attachment_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_attachment_invalid_response(value: EmailAttachment, failure: Failure | None = None) -> Case[EmailAttachment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_received_email_attachment_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_attachment_defect(value: EmailAttachment, failure: Failure | None = None) -> Case[EmailAttachment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_received_email_attachment_defect, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_attachment_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailAttachment]:
    return Case.retry(failure, after_seconds)

setattr(get_received_email_attachment_retry, '__module__', "dex_connectors.resend.resendmock")

def get_received_email_attachment_default() -> Case[EmailAttachment]:
    return Case.branch_result(FOUND, EmailAttachment(id='attachment-1', filename='invoice.pdf', content_type='application/pdf', size=1024))

setattr(get_received_email_attachment_default, '__module__', "dex_connectors.resend.resendmock")

def get_segment_found(value: Segment, failure: Failure | None = None) -> Case[Segment]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_segment_found, '__module__', "dex_connectors.resend.resendmock")

def get_segment_not_found(value: Segment, failure: Failure | None = None) -> Case[Segment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_segment_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_segment_provider_rejected(value: Segment, failure: Failure | None = None) -> Case[Segment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_segment_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_segment_invalid_response(value: Segment, failure: Failure | None = None) -> Case[Segment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_segment_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_segment_defect(value: Segment, failure: Failure | None = None) -> Case[Segment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_segment_defect, '__module__', "dex_connectors.resend.resendmock")

def get_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[Segment]:
    return Case.retry(failure, after_seconds)

setattr(get_segment_retry, '__module__', "dex_connectors.resend.resendmock")

def get_segment_default() -> Case[Segment]:
    return Case.branch_result(FOUND, Segment(id='segment-1', name='Active Users'))

setattr(get_segment_default, '__module__', "dex_connectors.resend.resendmock")

def list_segments_listed(value: SegmentPage, failure: Failure | None = None) -> Case[SegmentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_segments_listed, '__module__', "dex_connectors.resend.resendmock")

def list_segments_provider_rejected(value: SegmentPage, failure: Failure | None = None) -> Case[SegmentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_segments_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_segments_invalid_response(value: SegmentPage, failure: Failure | None = None) -> Case[SegmentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_segments_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_segments_defect(value: SegmentPage, failure: Failure | None = None) -> Case[SegmentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_segments_defect, '__module__', "dex_connectors.resend.resendmock")

def list_segments_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_segments_retry, '__module__', "dex_connectors.resend.resendmock")

def list_segments_default() -> Case[SegmentPage]:
    return Case.branch_result(LISTED, SegmentPage(data=(Segment(id='segment-1', name='Active Users'),), has_more=False))

setattr(list_segments_default, '__module__', "dex_connectors.resend.resendmock")

def list_segment_contacts_listed(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_segment_contacts_listed, '__module__', "dex_connectors.resend.resendmock")

def list_segment_contacts_provider_rejected(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_segment_contacts_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_segment_contacts_invalid_response(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_segment_contacts_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_segment_contacts_defect(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_segment_contacts_defect, '__module__', "dex_connectors.resend.resendmock")

def list_segment_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactPage]:
    return Case.retry(failure, after_seconds)

setattr(list_segment_contacts_retry, '__module__', "dex_connectors.resend.resendmock")

def list_segment_contacts_default() -> Case[ContactPage]:
    return Case.branch_result(LISTED, ContactPage(data=(Contact(id='contact-1', email='reader@example.test'),), has_more=False))

setattr(list_segment_contacts_default, '__module__', "dex_connectors.resend.resendmock")

def list_contact_segments_listed(value: SegmentPage, failure: Failure | None = None) -> Case[SegmentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contact_segments_listed, '__module__', "dex_connectors.resend.resendmock")

def list_contact_segments_provider_rejected(value: SegmentPage, failure: Failure | None = None) -> Case[SegmentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contact_segments_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_contact_segments_invalid_response(value: SegmentPage, failure: Failure | None = None) -> Case[SegmentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contact_segments_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_contact_segments_defect(value: SegmentPage, failure: Failure | None = None) -> Case[SegmentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contact_segments_defect, '__module__', "dex_connectors.resend.resendmock")

def list_contact_segments_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contact_segments_retry, '__module__', "dex_connectors.resend.resendmock")

def list_contact_segments_default() -> Case[SegmentPage]:
    return Case.branch_result(LISTED, SegmentPage(data=(Segment(id='segment-1', name='Active Users'),), has_more=False))

setattr(list_contact_segments_default, '__module__', "dex_connectors.resend.resendmock")

def get_contact_topics_found(value: ContactTopicPage, failure: Failure | None = None) -> Case[ContactTopicPage]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_topics_found, '__module__', "dex_connectors.resend.resendmock")

def get_contact_topics_not_found(value: ContactTopicPage, failure: Failure | None = None) -> Case[ContactTopicPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_topics_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_contact_topics_provider_rejected(value: ContactTopicPage, failure: Failure | None = None) -> Case[ContactTopicPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_topics_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_contact_topics_invalid_response(value: ContactTopicPage, failure: Failure | None = None) -> Case[ContactTopicPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_topics_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_contact_topics_defect(value: ContactTopicPage, failure: Failure | None = None) -> Case[ContactTopicPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_topics_defect, '__module__', "dex_connectors.resend.resendmock")

def get_contact_topics_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactTopicPage]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_topics_retry, '__module__', "dex_connectors.resend.resendmock")

def get_contact_topics_default() -> Case[ContactTopicPage]:
    return Case.branch_result(FOUND, ContactTopicPage(data=(ContactTopic(id='topic-1', name='News', subscription='opt_in'),), has_more=False))

setattr(get_contact_topics_default, '__module__', "dex_connectors.resend.resendmock")

def list_contact_imports_listed(value: ContactImportPage, failure: Failure | None = None) -> Case[ContactImportPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contact_imports_listed, '__module__', "dex_connectors.resend.resendmock")

def list_contact_imports_provider_rejected(value: ContactImportPage, failure: Failure | None = None) -> Case[ContactImportPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contact_imports_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_contact_imports_invalid_response(value: ContactImportPage, failure: Failure | None = None) -> Case[ContactImportPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contact_imports_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_contact_imports_defect(value: ContactImportPage, failure: Failure | None = None) -> Case[ContactImportPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contact_imports_defect, '__module__', "dex_connectors.resend.resendmock")

def list_contact_imports_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactImportPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contact_imports_retry, '__module__', "dex_connectors.resend.resendmock")

def list_contact_imports_default() -> Case[ContactImportPage]:
    return Case.branch_result(LISTED, ContactImportPage(data=(ContactImport(id='import-1', status='completed', created_at='2026-11-01T00:00:00Z', counts=ContactImportCounts()),), has_more=False))

setattr(list_contact_imports_default, '__module__', "dex_connectors.resend.resendmock")

def get_contact_import_found(value: ContactImport, failure: Failure | None = None) -> Case[ContactImport]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_import_found, '__module__', "dex_connectors.resend.resendmock")

def get_contact_import_not_found(value: ContactImport, failure: Failure | None = None) -> Case[ContactImport]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_import_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_contact_import_provider_rejected(value: ContactImport, failure: Failure | None = None) -> Case[ContactImport]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_import_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_contact_import_invalid_response(value: ContactImport, failure: Failure | None = None) -> Case[ContactImport]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_import_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_contact_import_defect(value: ContactImport, failure: Failure | None = None) -> Case[ContactImport]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_import_defect, '__module__', "dex_connectors.resend.resendmock")

def get_contact_import_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactImport]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_import_retry, '__module__', "dex_connectors.resend.resendmock")

def get_contact_import_default() -> Case[ContactImport]:
    return Case.branch_result(FOUND, ContactImport(id='import-1', status='completed', created_at='2026-11-01T00:00:00Z', counts=ContactImportCounts()))

setattr(get_contact_import_default, '__module__', "dex_connectors.resend.resendmock")

def get_broadcast_found(value: Broadcast, failure: Failure | None = None) -> Case[Broadcast]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_broadcast_found, '__module__', "dex_connectors.resend.resendmock")

def get_broadcast_not_found(value: Broadcast, failure: Failure | None = None) -> Case[Broadcast]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_broadcast_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_broadcast_provider_rejected(value: Broadcast, failure: Failure | None = None) -> Case[Broadcast]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_broadcast_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_broadcast_invalid_response(value: Broadcast, failure: Failure | None = None) -> Case[Broadcast]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_broadcast_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_broadcast_defect(value: Broadcast, failure: Failure | None = None) -> Case[Broadcast]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_broadcast_defect, '__module__', "dex_connectors.resend.resendmock")

def get_broadcast_retry(failure: Failure, after_seconds: float = 0) -> Case[Broadcast]:
    return Case.retry(failure, after_seconds)

setattr(get_broadcast_retry, '__module__', "dex_connectors.resend.resendmock")

def get_broadcast_default() -> Case[Broadcast]:
    return Case.branch_result(FOUND, Broadcast(id='broadcast-1', name='Newsletter', segment_id='segment-1', from_='news@example.test', subject='Hello', status='draft'))

setattr(get_broadcast_default, '__module__', "dex_connectors.resend.resendmock")

def list_broadcasts_listed(value: BroadcastPage, failure: Failure | None = None) -> Case[BroadcastPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_broadcasts_listed, '__module__', "dex_connectors.resend.resendmock")

def list_broadcasts_provider_rejected(value: BroadcastPage, failure: Failure | None = None) -> Case[BroadcastPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_broadcasts_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_broadcasts_invalid_response(value: BroadcastPage, failure: Failure | None = None) -> Case[BroadcastPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_broadcasts_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_broadcasts_defect(value: BroadcastPage, failure: Failure | None = None) -> Case[BroadcastPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_broadcasts_defect, '__module__', "dex_connectors.resend.resendmock")

def list_broadcasts_retry(failure: Failure, after_seconds: float = 0) -> Case[BroadcastPage]:
    return Case.retry(failure, after_seconds)

setattr(list_broadcasts_retry, '__module__', "dex_connectors.resend.resendmock")

def list_broadcasts_default() -> Case[BroadcastPage]:
    return Case.branch_result(LISTED, BroadcastPage(data=(Broadcast(id='broadcast-1', name='Newsletter', segment_id='segment-1', status='draft'),), has_more=False))

setattr(list_broadcasts_default, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_clicked_links_listed(value: BroadcastClickedLinkPage, failure: Failure | None = None) -> Case[BroadcastClickedLinkPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_broadcast_clicked_links_listed, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_clicked_links_provider_rejected(value: BroadcastClickedLinkPage, failure: Failure | None = None) -> Case[BroadcastClickedLinkPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_broadcast_clicked_links_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_clicked_links_invalid_response(value: BroadcastClickedLinkPage, failure: Failure | None = None) -> Case[BroadcastClickedLinkPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_broadcast_clicked_links_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_clicked_links_defect(value: BroadcastClickedLinkPage, failure: Failure | None = None) -> Case[BroadcastClickedLinkPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_broadcast_clicked_links_defect, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_clicked_links_retry(failure: Failure, after_seconds: float = 0) -> Case[BroadcastClickedLinkPage]:
    return Case.retry(failure, after_seconds)

setattr(list_broadcast_clicked_links_retry, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_clicked_links_default() -> Case[BroadcastClickedLinkPage]:
    return Case.branch_result(LISTED, BroadcastClickedLinkPage(data=(BroadcastClickedLink(id='link-1', url='https://example.test', clicks=2, unique_clicks=1),), has_more=False))

setattr(list_broadcast_clicked_links_default, '__module__', "dex_connectors.resend.resendmock")

def get_contact_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_found, '__module__', "dex_connectors.resend.resendmock")

def get_contact_not_found(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_contact_provider_rejected(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_contact_invalid_response(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_contact_defect(value: Contact, failure: Failure | None = None) -> Case[Contact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_defect, '__module__', "dex_connectors.resend.resendmock")

def get_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[Contact]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_retry, '__module__', "dex_connectors.resend.resendmock")

def get_contact_default() -> Case[Contact]:
    return Case.branch_result(FOUND, Contact(id='contact-1', email='reader@example.test', unsubscribed=False))

setattr(get_contact_default, '__module__', "dex_connectors.resend.resendmock")

def list_contacts_listed(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contacts_listed, '__module__', "dex_connectors.resend.resendmock")

def list_contacts_provider_rejected(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contacts_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_contacts_invalid_response(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contacts_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_contacts_defect(value: ContactPage, failure: Failure | None = None) -> Case[ContactPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contacts_defect, '__module__', "dex_connectors.resend.resendmock")

def list_contacts_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contacts_retry, '__module__', "dex_connectors.resend.resendmock")

def list_contacts_default() -> Case[ContactPage]:
    return Case.branch_result(LISTED, ContactPage(data=(Contact(id='contact-1', email='reader@example.test', unsubscribed=False),), has_more=False))

setattr(list_contacts_default, '__module__', "dex_connectors.resend.resendmock")

def get_domain_found(value: Domain, failure: Failure | None = None) -> Case[Domain]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_domain_found, '__module__', "dex_connectors.resend.resendmock")

def get_domain_not_found(value: Domain, failure: Failure | None = None) -> Case[Domain]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_domain_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_domain_provider_rejected(value: Domain, failure: Failure | None = None) -> Case[Domain]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_domain_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_domain_invalid_response(value: Domain, failure: Failure | None = None) -> Case[Domain]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_domain_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_domain_defect(value: Domain, failure: Failure | None = None) -> Case[Domain]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_domain_defect, '__module__', "dex_connectors.resend.resendmock")

def get_domain_retry(failure: Failure, after_seconds: float = 0) -> Case[Domain]:
    return Case.retry(failure, after_seconds)

setattr(get_domain_retry, '__module__', "dex_connectors.resend.resendmock")

def get_domain_default() -> Case[Domain]:
    return Case.branch_result(FOUND, Domain(id='domain-1', name='example.test', status='verified'))

setattr(get_domain_default, '__module__', "dex_connectors.resend.resendmock")

def list_domains_listed(value: DomainPage, failure: Failure | None = None) -> Case[DomainPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_domains_listed, '__module__', "dex_connectors.resend.resendmock")

def list_domains_provider_rejected(value: DomainPage, failure: Failure | None = None) -> Case[DomainPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_domains_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_domains_invalid_response(value: DomainPage, failure: Failure | None = None) -> Case[DomainPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_domains_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_domains_defect(value: DomainPage, failure: Failure | None = None) -> Case[DomainPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_domains_defect, '__module__', "dex_connectors.resend.resendmock")

def list_domains_retry(failure: Failure, after_seconds: float = 0) -> Case[DomainPage]:
    return Case.retry(failure, after_seconds)

setattr(list_domains_retry, '__module__', "dex_connectors.resend.resendmock")

def list_domains_default() -> Case[DomainPage]:
    return Case.branch_result(LISTED, DomainPage(data=(Domain(id='domain-1', name='example.test', status='verified'),), has_more=False))

setattr(list_domains_default, '__module__', "dex_connectors.resend.resendmock")

def list_logs_listed(value: RequestLogPage, failure: Failure | None = None) -> Case[RequestLogPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_logs_listed, '__module__', "dex_connectors.resend.resendmock")

def list_logs_provider_rejected(value: RequestLogPage, failure: Failure | None = None) -> Case[RequestLogPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_logs_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_logs_invalid_response(value: RequestLogPage, failure: Failure | None = None) -> Case[RequestLogPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_logs_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_logs_defect(value: RequestLogPage, failure: Failure | None = None) -> Case[RequestLogPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_logs_defect, '__module__', "dex_connectors.resend.resendmock")

def list_logs_retry(failure: Failure, after_seconds: float = 0) -> Case[RequestLogPage]:
    return Case.retry(failure, after_seconds)

setattr(list_logs_retry, '__module__', "dex_connectors.resend.resendmock")

def list_logs_default() -> Case[RequestLogPage]:
    return Case.branch_result(LISTED, RequestLogPage(data=(RequestLog(id='00000000-0000-0000-0000-000000000001', endpoint='/emails', method='POST', response_status=200),), has_more=False))

setattr(list_logs_default, '__module__', "dex_connectors.resend.resendmock")

def get_log_found(value: RequestLog, failure: Failure | None = None) -> Case[RequestLog]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_log_found, '__module__', "dex_connectors.resend.resendmock")

def get_log_not_found(value: RequestLog, failure: Failure | None = None) -> Case[RequestLog]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_log_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_log_provider_rejected(value: RequestLog, failure: Failure | None = None) -> Case[RequestLog]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_log_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_log_invalid_response(value: RequestLog, failure: Failure | None = None) -> Case[RequestLog]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_log_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_log_defect(value: RequestLog, failure: Failure | None = None) -> Case[RequestLog]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_log_defect, '__module__', "dex_connectors.resend.resendmock")

def get_log_retry(failure: Failure, after_seconds: float = 0) -> Case[RequestLog]:
    return Case.retry(failure, after_seconds)

setattr(get_log_retry, '__module__', "dex_connectors.resend.resendmock")

def get_log_default() -> Case[RequestLog]:
    return Case.branch_result(FOUND, RequestLog(id='00000000-0000-0000-0000-000000000001', endpoint='/emails', method='POST', response_status=200))

setattr(get_log_default, '__module__', "dex_connectors.resend.resendmock")

def get_template_found(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_template_found, '__module__', "dex_connectors.resend.resendmock")

def get_template_not_found(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_template_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_template_provider_rejected(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_template_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_template_invalid_response(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_template_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_template_defect(value: Template, failure: Failure | None = None) -> Case[Template]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_template_defect, '__module__', "dex_connectors.resend.resendmock")

def get_template_retry(failure: Failure, after_seconds: float = 0) -> Case[Template]:
    return Case.retry(failure, after_seconds)

setattr(get_template_retry, '__module__', "dex_connectors.resend.resendmock")

def get_template_default() -> Case[Template]:
    return Case.branch_result(FOUND, Template(id='template-1', name='Welcome', status='draft'))

setattr(get_template_default, '__module__', "dex_connectors.resend.resendmock")

def list_templates_listed(value: TemplatePage, failure: Failure | None = None) -> Case[TemplatePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_templates_listed, '__module__', "dex_connectors.resend.resendmock")

def list_templates_provider_rejected(value: TemplatePage, failure: Failure | None = None) -> Case[TemplatePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_templates_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_templates_invalid_response(value: TemplatePage, failure: Failure | None = None) -> Case[TemplatePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_templates_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_templates_defect(value: TemplatePage, failure: Failure | None = None) -> Case[TemplatePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_templates_defect, '__module__', "dex_connectors.resend.resendmock")

def list_templates_retry(failure: Failure, after_seconds: float = 0) -> Case[TemplatePage]:
    return Case.retry(failure, after_seconds)

setattr(list_templates_retry, '__module__', "dex_connectors.resend.resendmock")

def list_templates_default() -> Case[TemplatePage]:
    return Case.branch_result(LISTED, TemplatePage(data=(Template(id='template-1', name='Welcome', status='draft'),), has_more=False))

setattr(list_templates_default, '__module__', "dex_connectors.resend.resendmock")

def list_suppressions_listed(value: SuppressionPage, failure: Failure | None = None) -> Case[SuppressionPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_suppressions_listed, '__module__', "dex_connectors.resend.resendmock")

def list_suppressions_provider_rejected(value: SuppressionPage, failure: Failure | None = None) -> Case[SuppressionPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_suppressions_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_suppressions_invalid_response(value: SuppressionPage, failure: Failure | None = None) -> Case[SuppressionPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_suppressions_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_suppressions_defect(value: SuppressionPage, failure: Failure | None = None) -> Case[SuppressionPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_suppressions_defect, '__module__', "dex_connectors.resend.resendmock")

def list_suppressions_retry(failure: Failure, after_seconds: float = 0) -> Case[SuppressionPage]:
    return Case.retry(failure, after_seconds)

setattr(list_suppressions_retry, '__module__', "dex_connectors.resend.resendmock")

def list_suppressions_default() -> Case[SuppressionPage]:
    return Case.branch_result(LISTED, SuppressionPage(data=(Suppression(id='suppression-1', email='blocked@example.test', origin='manual'),), has_more=False))

setattr(list_suppressions_default, '__module__', "dex_connectors.resend.resendmock")

def get_suppression_found(value: Suppression, failure: Failure | None = None) -> Case[Suppression]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_suppression_found, '__module__', "dex_connectors.resend.resendmock")

def get_suppression_not_found(value: Suppression, failure: Failure | None = None) -> Case[Suppression]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_suppression_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_suppression_provider_rejected(value: Suppression, failure: Failure | None = None) -> Case[Suppression]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_suppression_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_suppression_invalid_response(value: Suppression, failure: Failure | None = None) -> Case[Suppression]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_suppression_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_suppression_defect(value: Suppression, failure: Failure | None = None) -> Case[Suppression]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_suppression_defect, '__module__', "dex_connectors.resend.resendmock")

def get_suppression_retry(failure: Failure, after_seconds: float = 0) -> Case[Suppression]:
    return Case.retry(failure, after_seconds)

setattr(get_suppression_retry, '__module__', "dex_connectors.resend.resendmock")

def get_suppression_default() -> Case[Suppression]:
    return Case.branch_result(FOUND, Suppression(id='suppression-1', email='blocked@example.test', origin='manual'))

setattr(get_suppression_default, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_found(value: Webhook, failure: Failure | None = None) -> Case[Webhook]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_webhook_found, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_not_found(value: Webhook, failure: Failure | None = None) -> Case[Webhook]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_webhook_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_provider_rejected(value: Webhook, failure: Failure | None = None) -> Case[Webhook]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_webhook_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_invalid_response(value: Webhook, failure: Failure | None = None) -> Case[Webhook]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_webhook_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_defect(value: Webhook, failure: Failure | None = None) -> Case[Webhook]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_webhook_defect, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_retry(failure: Failure, after_seconds: float = 0) -> Case[Webhook]:
    return Case.retry(failure, after_seconds)

setattr(get_webhook_retry, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_default() -> Case[Webhook]:
    return Case.branch_result(FOUND, Webhook(id='webhook-1', endpoint='https://hooks.example.test/resend', events=('email.sent',), status='enabled'))

setattr(get_webhook_default, '__module__', "dex_connectors.resend.resendmock")

def list_webhooks_listed(value: WebhookPage, failure: Failure | None = None) -> Case[WebhookPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_webhooks_listed, '__module__', "dex_connectors.resend.resendmock")

def list_webhooks_provider_rejected(value: WebhookPage, failure: Failure | None = None) -> Case[WebhookPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_webhooks_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_webhooks_invalid_response(value: WebhookPage, failure: Failure | None = None) -> Case[WebhookPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_webhooks_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_webhooks_defect(value: WebhookPage, failure: Failure | None = None) -> Case[WebhookPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_webhooks_defect, '__module__', "dex_connectors.resend.resendmock")

def list_webhooks_retry(failure: Failure, after_seconds: float = 0) -> Case[WebhookPage]:
    return Case.retry(failure, after_seconds)

setattr(list_webhooks_retry, '__module__', "dex_connectors.resend.resendmock")

def list_webhooks_default() -> Case[WebhookPage]:
    return Case.branch_result(LISTED, WebhookPage(data=(Webhook(id='webhook-1', endpoint='https://hooks.example.test/resend', events=('email.sent',), status='enabled'),), has_more=False))

setattr(list_webhooks_default, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_events_listed(value: WebhookEventPage, failure: Failure | None = None) -> Case[WebhookEventPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_webhook_events_listed, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_events_provider_rejected(value: WebhookEventPage, failure: Failure | None = None) -> Case[WebhookEventPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_webhook_events_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_events_invalid_response(value: WebhookEventPage, failure: Failure | None = None) -> Case[WebhookEventPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_webhook_events_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_events_defect(value: WebhookEventPage, failure: Failure | None = None) -> Case[WebhookEventPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_webhook_events_defect, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_events_retry(failure: Failure, after_seconds: float = 0) -> Case[WebhookEventPage]:
    return Case.retry(failure, after_seconds)

setattr(list_webhook_events_retry, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_events_default() -> Case[WebhookEventPage]:
    return Case.branch_result(LISTED, WebhookEventPage(data=(WebhookEvent(id='event-1', type='email.sent', status='success'),), has_more=False))

setattr(list_webhook_events_default, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_event_found(value: WebhookEvent, failure: Failure | None = None) -> Case[WebhookEvent]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_webhook_event_found, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_event_not_found(value: WebhookEvent, failure: Failure | None = None) -> Case[WebhookEvent]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_webhook_event_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_event_provider_rejected(value: WebhookEvent, failure: Failure | None = None) -> Case[WebhookEvent]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_webhook_event_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_event_invalid_response(value: WebhookEvent, failure: Failure | None = None) -> Case[WebhookEvent]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_webhook_event_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_event_defect(value: WebhookEvent, failure: Failure | None = None) -> Case[WebhookEvent]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_webhook_event_defect, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_event_retry(failure: Failure, after_seconds: float = 0) -> Case[WebhookEvent]:
    return Case.retry(failure, after_seconds)

setattr(get_webhook_event_retry, '__module__', "dex_connectors.resend.resendmock")

def get_webhook_event_default() -> Case[WebhookEvent]:
    return Case.branch_result(FOUND, WebhookEvent(id='event-1', type='email.sent', status='success'))

setattr(get_webhook_event_default, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_event_attempts_listed(value: WebhookEventAttemptPage, failure: Failure | None = None) -> Case[WebhookEventAttemptPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_webhook_event_attempts_listed, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_event_attempts_provider_rejected(value: WebhookEventAttemptPage, failure: Failure | None = None) -> Case[WebhookEventAttemptPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_webhook_event_attempts_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_event_attempts_invalid_response(value: WebhookEventAttemptPage, failure: Failure | None = None) -> Case[WebhookEventAttemptPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_webhook_event_attempts_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_event_attempts_defect(value: WebhookEventAttemptPage, failure: Failure | None = None) -> Case[WebhookEventAttemptPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_webhook_event_attempts_defect, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_event_attempts_retry(failure: Failure, after_seconds: float = 0) -> Case[WebhookEventAttemptPage]:
    return Case.retry(failure, after_seconds)

setattr(list_webhook_event_attempts_retry, '__module__', "dex_connectors.resend.resendmock")

def list_webhook_event_attempts_default() -> Case[WebhookEventAttemptPage]:
    return Case.branch_result(LISTED, WebhookEventAttemptPage(data=(WebhookEventAttempt(id='attempt-1', http_status_code=200),), has_more=False))

setattr(list_webhook_event_attempts_default, '__module__', "dex_connectors.resend.resendmock")

def get_automation_found(value: Automation, failure: Failure | None = None) -> Case[Automation]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_automation_found, '__module__', "dex_connectors.resend.resendmock")

def get_automation_not_found(value: Automation, failure: Failure | None = None) -> Case[Automation]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_automation_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_automation_provider_rejected(value: Automation, failure: Failure | None = None) -> Case[Automation]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_automation_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_automation_invalid_response(value: Automation, failure: Failure | None = None) -> Case[Automation]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_automation_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_automation_defect(value: Automation, failure: Failure | None = None) -> Case[Automation]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_automation_defect, '__module__', "dex_connectors.resend.resendmock")

def get_automation_retry(failure: Failure, after_seconds: float = 0) -> Case[Automation]:
    return Case.retry(failure, after_seconds)

setattr(get_automation_retry, '__module__', "dex_connectors.resend.resendmock")

def get_automation_default() -> Case[Automation]:
    return Case.branch_result(FOUND, Automation(id='automation-1', name='Welcome', status='disabled'))

setattr(get_automation_default, '__module__', "dex_connectors.resend.resendmock")

def list_automations_listed(value: AutomationPage, failure: Failure | None = None) -> Case[AutomationPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_automations_listed, '__module__', "dex_connectors.resend.resendmock")

def list_automations_provider_rejected(value: AutomationPage, failure: Failure | None = None) -> Case[AutomationPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_automations_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_automations_invalid_response(value: AutomationPage, failure: Failure | None = None) -> Case[AutomationPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_automations_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_automations_defect(value: AutomationPage, failure: Failure | None = None) -> Case[AutomationPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_automations_defect, '__module__', "dex_connectors.resend.resendmock")

def list_automations_retry(failure: Failure, after_seconds: float = 0) -> Case[AutomationPage]:
    return Case.retry(failure, after_seconds)

setattr(list_automations_retry, '__module__', "dex_connectors.resend.resendmock")

def list_automations_default() -> Case[AutomationPage]:
    return Case.branch_result(LISTED, AutomationPage(data=(Automation(id='automation-1', name='Welcome', status='disabled'),), has_more=False))

setattr(list_automations_default, '__module__', "dex_connectors.resend.resendmock")

def list_automation_runs_listed(value: AutomationRunPage, failure: Failure | None = None) -> Case[AutomationRunPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_automation_runs_listed, '__module__', "dex_connectors.resend.resendmock")

def list_automation_runs_provider_rejected(value: AutomationRunPage, failure: Failure | None = None) -> Case[AutomationRunPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_automation_runs_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_automation_runs_invalid_response(value: AutomationRunPage, failure: Failure | None = None) -> Case[AutomationRunPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_automation_runs_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_automation_runs_defect(value: AutomationRunPage, failure: Failure | None = None) -> Case[AutomationRunPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_automation_runs_defect, '__module__', "dex_connectors.resend.resendmock")

def list_automation_runs_retry(failure: Failure, after_seconds: float = 0) -> Case[AutomationRunPage]:
    return Case.retry(failure, after_seconds)

setattr(list_automation_runs_retry, '__module__', "dex_connectors.resend.resendmock")

def list_automation_runs_default() -> Case[AutomationRunPage]:
    return Case.branch_result(LISTED, AutomationRunPage(data=(AutomationRun(id='run-1', status='completed'),), has_more=False))

setattr(list_automation_runs_default, '__module__', "dex_connectors.resend.resendmock")

def get_automation_run_found(value: AutomationRun, failure: Failure | None = None) -> Case[AutomationRun]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_automation_run_found, '__module__', "dex_connectors.resend.resendmock")

def get_automation_run_not_found(value: AutomationRun, failure: Failure | None = None) -> Case[AutomationRun]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_automation_run_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_automation_run_provider_rejected(value: AutomationRun, failure: Failure | None = None) -> Case[AutomationRun]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_automation_run_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_automation_run_invalid_response(value: AutomationRun, failure: Failure | None = None) -> Case[AutomationRun]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_automation_run_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_automation_run_defect(value: AutomationRun, failure: Failure | None = None) -> Case[AutomationRun]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_automation_run_defect, '__module__', "dex_connectors.resend.resendmock")

def get_automation_run_retry(failure: Failure, after_seconds: float = 0) -> Case[AutomationRun]:
    return Case.retry(failure, after_seconds)

setattr(get_automation_run_retry, '__module__', "dex_connectors.resend.resendmock")

def get_automation_run_default() -> Case[AutomationRun]:
    return Case.branch_result(FOUND, AutomationRun(id='run-1', status='completed'))

setattr(get_automation_run_default, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_found(value: Inbox, failure: Failure | None = None) -> Case[Inbox]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_inbox_found, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_not_found(value: Inbox, failure: Failure | None = None) -> Case[Inbox]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_inbox_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_provider_rejected(value: Inbox, failure: Failure | None = None) -> Case[Inbox]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_inbox_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_invalid_response(value: Inbox, failure: Failure | None = None) -> Case[Inbox]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_inbox_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_defect(value: Inbox, failure: Failure | None = None) -> Case[Inbox]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_inbox_defect, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_retry(failure: Failure, after_seconds: float = 0) -> Case[Inbox]:
    return Case.retry(failure, after_seconds)

setattr(get_inbox_retry, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_default() -> Case[Inbox]:
    return Case.branch_result(FOUND, Inbox(id='inbox-1', name='Support', email_address='support@example.test'))

setattr(get_inbox_default, '__module__', "dex_connectors.resend.resendmock")

def list_inboxes_listed(value: InboxPage, failure: Failure | None = None) -> Case[InboxPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_inboxes_listed, '__module__', "dex_connectors.resend.resendmock")

def list_inboxes_provider_rejected(value: InboxPage, failure: Failure | None = None) -> Case[InboxPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_inboxes_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_inboxes_invalid_response(value: InboxPage, failure: Failure | None = None) -> Case[InboxPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_inboxes_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_inboxes_defect(value: InboxPage, failure: Failure | None = None) -> Case[InboxPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_inboxes_defect, '__module__', "dex_connectors.resend.resendmock")

def list_inboxes_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxPage]:
    return Case.retry(failure, after_seconds)

setattr(list_inboxes_retry, '__module__', "dex_connectors.resend.resendmock")

def list_inboxes_default() -> Case[InboxPage]:
    return Case.branch_result(LISTED, InboxPage(data=(Inbox(id='inbox-1', name='Support', email_address='support@example.test'),), has_more=False))

setattr(list_inboxes_default, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_agent_found(value: InboxAgentSettings, failure: Failure | None = None) -> Case[InboxAgentSettings]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_inbox_agent_found, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_agent_not_found(value: InboxAgentSettings, failure: Failure | None = None) -> Case[InboxAgentSettings]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_inbox_agent_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_agent_provider_rejected(value: InboxAgentSettings, failure: Failure | None = None) -> Case[InboxAgentSettings]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_inbox_agent_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_agent_invalid_response(value: InboxAgentSettings, failure: Failure | None = None) -> Case[InboxAgentSettings]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_inbox_agent_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_agent_defect(value: InboxAgentSettings, failure: Failure | None = None) -> Case[InboxAgentSettings]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_inbox_agent_defect, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_agent_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxAgentSettings]:
    return Case.retry(failure, after_seconds)

setattr(get_inbox_agent_retry, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_agent_default() -> Case[InboxAgentSettings]:
    return Case.branch_result(FOUND, InboxAgentSettings(tone='concise_professional', actions=('draft_reply',)))

setattr(get_inbox_agent_default, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_labels_listed(value: InboxLabelList, failure: Failure | None = None) -> Case[InboxLabelList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_inbox_labels_listed, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_labels_not_found(value: InboxLabelList, failure: Failure | None = None) -> Case[InboxLabelList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_inbox_labels_not_found, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_labels_provider_rejected(value: InboxLabelList, failure: Failure | None = None) -> Case[InboxLabelList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_inbox_labels_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_labels_invalid_response(value: InboxLabelList, failure: Failure | None = None) -> Case[InboxLabelList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_inbox_labels_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_labels_defect(value: InboxLabelList, failure: Failure | None = None) -> Case[InboxLabelList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_inbox_labels_defect, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_labels_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxLabelList]:
    return Case.retry(failure, after_seconds)

setattr(list_inbox_labels_retry, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_labels_default() -> Case[InboxLabelList]:
    return Case.branch_result(LISTED, InboxLabelList(data=(InboxLabel(id='label-1', name='Support', color='#D4A6FF'),)))

setattr(list_inbox_labels_default, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_found(value: InboxThreadReference, failure: Failure | None = None) -> Case[InboxThreadReference]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_inbox_thread_found, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_not_found(value: InboxThreadReference, failure: Failure | None = None) -> Case[InboxThreadReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_inbox_thread_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_provider_rejected(value: InboxThreadReference, failure: Failure | None = None) -> Case[InboxThreadReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_inbox_thread_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_invalid_response(value: InboxThreadReference, failure: Failure | None = None) -> Case[InboxThreadReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_inbox_thread_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_defect(value: InboxThreadReference, failure: Failure | None = None) -> Case[InboxThreadReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_inbox_thread_defect, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxThreadReference]:
    return Case.retry(failure, after_seconds)

setattr(get_inbox_thread_retry, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_default() -> Case[InboxThreadReference]:
    return Case.branch_result(FOUND, InboxThreadReference(id='thread-1', folder='inbox', read=False))

setattr(get_inbox_thread_default, '__module__', "dex_connectors.resend.resendmock")

def get_domain_claim_found(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_domain_claim_found, '__module__', "dex_connectors.resend.resendmock")

def get_domain_claim_not_found(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_domain_claim_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_domain_claim_provider_rejected(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_domain_claim_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_domain_claim_invalid_response(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_domain_claim_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_domain_claim_defect(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_domain_claim_defect, '__module__', "dex_connectors.resend.resendmock")

def get_domain_claim_retry(failure: Failure, after_seconds: float = 0) -> Case[DomainClaim]:
    return Case.retry(failure, after_seconds)

setattr(get_domain_claim_retry, '__module__', "dex_connectors.resend.resendmock")

def get_domain_claim_default() -> Case[DomainClaim]:
    return Case.branch_result(FOUND, DomainClaim(id='claim-1', name='example.test', status='pending', domain_id='domain-1', region='us-east-1', record=DomainClaimRecord(type='TXT', name='example.test', value='resend-domain-verification=example', ttl='Auto')))

setattr(get_domain_claim_default, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_threads_listed(value: InboxThreadPage, failure: Failure | None = None) -> Case[InboxThreadPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_inbox_threads_listed, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_threads_not_found(value: InboxThreadPage, failure: Failure | None = None) -> Case[InboxThreadPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_inbox_threads_not_found, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_threads_provider_rejected(value: InboxThreadPage, failure: Failure | None = None) -> Case[InboxThreadPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_inbox_threads_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_threads_invalid_response(value: InboxThreadPage, failure: Failure | None = None) -> Case[InboxThreadPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_inbox_threads_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_threads_defect(value: InboxThreadPage, failure: Failure | None = None) -> Case[InboxThreadPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_inbox_threads_defect, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_threads_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxThreadPage]:
    return Case.retry(failure, after_seconds)

setattr(list_inbox_threads_retry, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_threads_default() -> Case[InboxThreadPage]:
    return Case.branch_result(LISTED, InboxThreadPage(data=(InboxThread(id='thread-1', subject='Hello', folder='inbox', read=False),), has_more=False))

setattr(list_inbox_threads_default, '__module__', "dex_connectors.resend.resendmock")

def search_inbox_threads_listed(value: InboxThreadPage, failure: Failure | None = None) -> Case[InboxThreadPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(search_inbox_threads_listed, '__module__', "dex_connectors.resend.resendmock")

def search_inbox_threads_not_found(value: InboxThreadPage, failure: Failure | None = None) -> Case[InboxThreadPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(search_inbox_threads_not_found, '__module__', "dex_connectors.resend.resendmock")

def search_inbox_threads_provider_rejected(value: InboxThreadPage, failure: Failure | None = None) -> Case[InboxThreadPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_inbox_threads_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def search_inbox_threads_invalid_response(value: InboxThreadPage, failure: Failure | None = None) -> Case[InboxThreadPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_inbox_threads_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def search_inbox_threads_defect(value: InboxThreadPage, failure: Failure | None = None) -> Case[InboxThreadPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_inbox_threads_defect, '__module__', "dex_connectors.resend.resendmock")

def search_inbox_threads_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxThreadPage]:
    return Case.retry(failure, after_seconds)

setattr(search_inbox_threads_retry, '__module__', "dex_connectors.resend.resendmock")

def search_inbox_threads_default() -> Case[InboxThreadPage]:
    return Case.branch_result(LISTED, InboxThreadPage(data=(InboxThread(id='thread-1', subject='Hello', folder='inbox', read=False, matched_email_id='email-1'),), has_more=False))

setattr(search_inbox_threads_default, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_thread_emails_listed(value: InboxThreadEmailPage, failure: Failure | None = None) -> Case[InboxThreadEmailPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_inbox_thread_emails_listed, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_thread_emails_not_found(value: InboxThreadEmailPage, failure: Failure | None = None) -> Case[InboxThreadEmailPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_inbox_thread_emails_not_found, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_thread_emails_provider_rejected(value: InboxThreadEmailPage, failure: Failure | None = None) -> Case[InboxThreadEmailPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_inbox_thread_emails_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_thread_emails_invalid_response(value: InboxThreadEmailPage, failure: Failure | None = None) -> Case[InboxThreadEmailPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_inbox_thread_emails_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_thread_emails_defect(value: InboxThreadEmailPage, failure: Failure | None = None) -> Case[InboxThreadEmailPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_inbox_thread_emails_defect, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_thread_emails_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxThreadEmailPage]:
    return Case.retry(failure, after_seconds)

setattr(list_inbox_thread_emails_retry, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_thread_emails_default() -> Case[InboxThreadEmailPage]:
    return Case.branch_result(LISTED, InboxThreadEmailPage(data=(InboxThreadEmail(id='email-1', direction='inbound', from_='customer@example.test', to=('support@example.test',), subject='Hello'),), has_more=False))

setattr(list_inbox_thread_emails_default, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_email_found(value: InboxThreadEmail, failure: Failure | None = None) -> Case[InboxThreadEmail]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_inbox_thread_email_found, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_email_not_found(value: InboxThreadEmail, failure: Failure | None = None) -> Case[InboxThreadEmail]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_inbox_thread_email_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_email_provider_rejected(value: InboxThreadEmail, failure: Failure | None = None) -> Case[InboxThreadEmail]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_inbox_thread_email_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_email_invalid_response(value: InboxThreadEmail, failure: Failure | None = None) -> Case[InboxThreadEmail]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_inbox_thread_email_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_email_defect(value: InboxThreadEmail, failure: Failure | None = None) -> Case[InboxThreadEmail]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_inbox_thread_email_defect, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_email_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxThreadEmail]:
    return Case.retry(failure, after_seconds)

setattr(get_inbox_thread_email_retry, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_thread_email_default() -> Case[InboxThreadEmail]:
    return Case.branch_result(FOUND, InboxThreadEmail(id='email-1', direction='inbound', from_='customer@example.test', to=('support@example.test',), subject='Hello'))

setattr(get_inbox_thread_email_default, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_drafts_listed(value: InboxDraftPage, failure: Failure | None = None) -> Case[InboxDraftPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_inbox_drafts_listed, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_drafts_not_found(value: InboxDraftPage, failure: Failure | None = None) -> Case[InboxDraftPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_inbox_drafts_not_found, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_drafts_provider_rejected(value: InboxDraftPage, failure: Failure | None = None) -> Case[InboxDraftPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_inbox_drafts_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_drafts_invalid_response(value: InboxDraftPage, failure: Failure | None = None) -> Case[InboxDraftPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_inbox_drafts_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_drafts_defect(value: InboxDraftPage, failure: Failure | None = None) -> Case[InboxDraftPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_inbox_drafts_defect, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_drafts_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxDraftPage]:
    return Case.retry(failure, after_seconds)

setattr(list_inbox_drafts_retry, '__module__', "dex_connectors.resend.resendmock")

def list_inbox_drafts_default() -> Case[InboxDraftPage]:
    return Case.branch_result(LISTED, InboxDraftPage(data=(InboxDraft(id='draft-1', type='standalone', subject='Hello'),), has_more=False))

setattr(list_inbox_drafts_default, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_draft_found(value: InboxDraft, failure: Failure | None = None) -> Case[InboxDraft]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_inbox_draft_found, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_draft_not_found(value: InboxDraft, failure: Failure | None = None) -> Case[InboxDraft]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_inbox_draft_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_draft_provider_rejected(value: InboxDraft, failure: Failure | None = None) -> Case[InboxDraft]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_inbox_draft_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_draft_invalid_response(value: InboxDraft, failure: Failure | None = None) -> Case[InboxDraft]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_inbox_draft_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_draft_defect(value: InboxDraft, failure: Failure | None = None) -> Case[InboxDraft]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_inbox_draft_defect, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_draft_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxDraft]:
    return Case.retry(failure, after_seconds)

setattr(get_inbox_draft_retry, '__module__', "dex_connectors.resend.resendmock")

def get_inbox_draft_default() -> Case[InboxDraft]:
    return Case.branch_result(FOUND, InboxDraft(id='draft-1', type='standalone', subject='Hello'))

setattr(get_inbox_draft_default, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_recipients_listed(value: BroadcastRecipientPage, failure: Failure | None = None) -> Case[BroadcastRecipientPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_broadcast_recipients_listed, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_recipients_provider_rejected(value: BroadcastRecipientPage, failure: Failure | None = None) -> Case[BroadcastRecipientPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_broadcast_recipients_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_recipients_invalid_response(value: BroadcastRecipientPage, failure: Failure | None = None) -> Case[BroadcastRecipientPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_broadcast_recipients_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_recipients_defect(value: BroadcastRecipientPage, failure: Failure | None = None) -> Case[BroadcastRecipientPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_broadcast_recipients_defect, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_recipients_retry(failure: Failure, after_seconds: float = 0) -> Case[BroadcastRecipientPage]:
    return Case.retry(failure, after_seconds)

setattr(list_broadcast_recipients_retry, '__module__', "dex_connectors.resend.resendmock")

def list_broadcast_recipients_default() -> Case[BroadcastRecipientPage]:
    return Case.branch_result(LISTED, BroadcastRecipientPage(data=(BroadcastRecipient(id='recipient-1', email='reader@example.test'),), has_more=False))

setattr(list_broadcast_recipients_default, '__module__', "dex_connectors.resend.resendmock")

def get_contact_property_found(value: ContactProperty, failure: Failure | None = None) -> Case[ContactProperty]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_contact_property_found, '__module__', "dex_connectors.resend.resendmock")

def get_contact_property_not_found(value: ContactProperty, failure: Failure | None = None) -> Case[ContactProperty]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_contact_property_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_contact_property_provider_rejected(value: ContactProperty, failure: Failure | None = None) -> Case[ContactProperty]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_contact_property_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_contact_property_invalid_response(value: ContactProperty, failure: Failure | None = None) -> Case[ContactProperty]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_contact_property_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_contact_property_defect(value: ContactProperty, failure: Failure | None = None) -> Case[ContactProperty]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_contact_property_defect, '__module__', "dex_connectors.resend.resendmock")

def get_contact_property_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactProperty]:
    return Case.retry(failure, after_seconds)

setattr(get_contact_property_retry, '__module__', "dex_connectors.resend.resendmock")

def get_contact_property_default() -> Case[ContactProperty]:
    return Case.branch_result(FOUND, ContactProperty(id='property-1', key='company_name', type='string', fallback_value='Acme'))

setattr(get_contact_property_default, '__module__', "dex_connectors.resend.resendmock")

def list_contact_properties_listed(value: ContactPropertyPage, failure: Failure | None = None) -> Case[ContactPropertyPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_contact_properties_listed, '__module__', "dex_connectors.resend.resendmock")

def list_contact_properties_provider_rejected(value: ContactPropertyPage, failure: Failure | None = None) -> Case[ContactPropertyPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_contact_properties_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_contact_properties_invalid_response(value: ContactPropertyPage, failure: Failure | None = None) -> Case[ContactPropertyPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_contact_properties_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_contact_properties_defect(value: ContactPropertyPage, failure: Failure | None = None) -> Case[ContactPropertyPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_contact_properties_defect, '__module__', "dex_connectors.resend.resendmock")

def list_contact_properties_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactPropertyPage]:
    return Case.retry(failure, after_seconds)

setattr(list_contact_properties_retry, '__module__', "dex_connectors.resend.resendmock")

def list_contact_properties_default() -> Case[ContactPropertyPage]:
    return Case.branch_result(LISTED, ContactPropertyPage(data=(ContactProperty(id='property-1', key='company_name', type='string', fallback_value='Acme'),), has_more=False))

setattr(list_contact_properties_default, '__module__', "dex_connectors.resend.resendmock")

def get_event_found(value: Event, failure: Failure | None = None) -> Case[Event]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_event_found, '__module__', "dex_connectors.resend.resendmock")

def get_event_not_found(value: Event, failure: Failure | None = None) -> Case[Event]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_event_not_found, '__module__', "dex_connectors.resend.resendmock")

def get_event_provider_rejected(value: Event, failure: Failure | None = None) -> Case[Event]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_event_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_event_invalid_response(value: Event, failure: Failure | None = None) -> Case[Event]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_event_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_event_defect(value: Event, failure: Failure | None = None) -> Case[Event]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_event_defect, '__module__', "dex_connectors.resend.resendmock")

def get_event_retry(failure: Failure, after_seconds: float = 0) -> Case[Event]:
    return Case.retry(failure, after_seconds)

setattr(get_event_retry, '__module__', "dex_connectors.resend.resendmock")

def get_event_default() -> Case[Event]:
    return Case.branch_result(FOUND, Event(id='event-1', name='order.paid', schema={'total': 'number'}))

setattr(get_event_default, '__module__', "dex_connectors.resend.resendmock")

def list_events_listed(value: EventPage, failure: Failure | None = None) -> Case[EventPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_events_listed, '__module__', "dex_connectors.resend.resendmock")

def list_events_provider_rejected(value: EventPage, failure: Failure | None = None) -> Case[EventPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_events_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def list_events_invalid_response(value: EventPage, failure: Failure | None = None) -> Case[EventPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_events_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def list_events_defect(value: EventPage, failure: Failure | None = None) -> Case[EventPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_events_defect, '__module__', "dex_connectors.resend.resendmock")

def list_events_retry(failure: Failure, after_seconds: float = 0) -> Case[EventPage]:
    return Case.retry(failure, after_seconds)

setattr(list_events_retry, '__module__', "dex_connectors.resend.resendmock")

def list_events_default() -> Case[EventPage]:
    return Case.branch_result(LISTED, EventPage(data=(Event(id='event-1', name='order.paid', schema={'total': 'number'}),), has_more=False))

setattr(list_events_default, '__module__', "dex_connectors.resend.resendmock")

def get_usage_found(value: AccountUsage, failure: Failure | None = None) -> Case[AccountUsage]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_usage_found, '__module__', "dex_connectors.resend.resendmock")

def get_usage_provider_rejected(value: AccountUsage, failure: Failure | None = None) -> Case[AccountUsage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_usage_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_usage_invalid_response(value: AccountUsage, failure: Failure | None = None) -> Case[AccountUsage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_usage_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_usage_defect(value: AccountUsage, failure: Failure | None = None) -> Case[AccountUsage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_usage_defect, '__module__', "dex_connectors.resend.resendmock")

def get_usage_retry(failure: Failure, after_seconds: float = 0) -> Case[AccountUsage]:
    return Case.retry(failure, after_seconds)

setattr(get_usage_retry, '__module__', "dex_connectors.resend.resendmock")

def get_usage_default() -> Case[AccountUsage]:
    return Case.branch_result(FOUND, AccountUsage(emails=AccountUsageEmails(daily=UsageCounters(used=2, limit=100, sent=2, received=0), monthly=UsageCounters(used=20, limit=3000, sent=18, received=2))))

setattr(get_usage_default, '__module__', "dex_connectors.resend.resendmock")

def get_email_metrics_found(value: EmailMetrics, failure: Failure | None = None) -> Case[EmailMetrics]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_email_metrics_found, '__module__', "dex_connectors.resend.resendmock")

def get_email_metrics_provider_rejected(value: EmailMetrics, failure: Failure | None = None) -> Case[EmailMetrics]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_email_metrics_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def get_email_metrics_invalid_response(value: EmailMetrics, failure: Failure | None = None) -> Case[EmailMetrics]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_email_metrics_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def get_email_metrics_defect(value: EmailMetrics, failure: Failure | None = None) -> Case[EmailMetrics]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_email_metrics_defect, '__module__', "dex_connectors.resend.resendmock")

def get_email_metrics_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailMetrics]:
    return Case.retry(failure, after_seconds)

setattr(get_email_metrics_retry, '__module__', "dex_connectors.resend.resendmock")

def get_email_metrics_default() -> Case[EmailMetrics]:
    return Case.branch_result(FOUND, EmailMetrics(start_date='2026-11-01T00:00:00Z', end_date='2026-11-02T00:00:00Z', metrics=('sent',), dimensions=(), granularity='daily', totals={'sent': 1}))

setattr(get_email_metrics_default, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_deleted(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_not_found(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_provider_rejected(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_invalid_response(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_contact_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_defect(value: DeletedContact, failure: Failure | None = None) -> Case[DeletedContact]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedContact]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_default() -> Case[DeletedContact]:
    return Case.branch_result(DELETED, DeletedContact(contact='contact-1', deleted=True))

setattr(delete_contact_default, '__module__', "dex_connectors.resend.resendmock")

def delete_domain_deleted(value: DeletedDomain, failure: Failure | None = None) -> Case[DeletedDomain]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_domain_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_domain_not_found(value: DeletedDomain, failure: Failure | None = None) -> Case[DeletedDomain]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_domain_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_domain_provider_rejected(value: DeletedDomain, failure: Failure | None = None) -> Case[DeletedDomain]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_domain_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_domain_invalid_response(value: DeletedDomain, failure: Failure | None = None) -> Case[DeletedDomain]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_domain_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_domain_defect(value: DeletedDomain, failure: Failure | None = None) -> Case[DeletedDomain]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_domain_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_domain_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedDomain]:
    return Case.retry(failure, after_seconds)

setattr(delete_domain_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_domain_default() -> Case[DeletedDomain]:
    return Case.branch_result(DELETED, DeletedDomain(id='domain-1', deleted=True))

setattr(delete_domain_default, '__module__', "dex_connectors.resend.resendmock")

def delete_topic_deleted(value: DeletedTopic, failure: Failure | None = None) -> Case[DeletedTopic]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_topic_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_topic_not_found(value: DeletedTopic, failure: Failure | None = None) -> Case[DeletedTopic]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_topic_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_topic_provider_rejected(value: DeletedTopic, failure: Failure | None = None) -> Case[DeletedTopic]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_topic_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_topic_invalid_response(value: DeletedTopic, failure: Failure | None = None) -> Case[DeletedTopic]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_topic_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_topic_defect(value: DeletedTopic, failure: Failure | None = None) -> Case[DeletedTopic]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_topic_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_topic_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedTopic]:
    return Case.retry(failure, after_seconds)

setattr(delete_topic_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_topic_default() -> Case[DeletedTopic]:
    return Case.branch_result(DELETED, DeletedTopic(id='topic-1', deleted=True))

setattr(delete_topic_default, '__module__', "dex_connectors.resend.resendmock")

def delete_segment_deleted(value: DeletedSegment, failure: Failure | None = None) -> Case[DeletedSegment]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_segment_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_segment_not_found(value: DeletedSegment, failure: Failure | None = None) -> Case[DeletedSegment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_segment_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_segment_provider_rejected(value: DeletedSegment, failure: Failure | None = None) -> Case[DeletedSegment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_segment_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_segment_invalid_response(value: DeletedSegment, failure: Failure | None = None) -> Case[DeletedSegment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_segment_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_segment_defect(value: DeletedSegment, failure: Failure | None = None) -> Case[DeletedSegment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_segment_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedSegment]:
    return Case.retry(failure, after_seconds)

setattr(delete_segment_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_segment_default() -> Case[DeletedSegment]:
    return Case.branch_result(DELETED, DeletedSegment(id='segment-1', deleted=True))

setattr(delete_segment_default, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_property_deleted(value: DeletedContactProperty, failure: Failure | None = None) -> Case[DeletedContactProperty]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_contact_property_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_property_not_found(value: DeletedContactProperty, failure: Failure | None = None) -> Case[DeletedContactProperty]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_contact_property_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_property_provider_rejected(value: DeletedContactProperty, failure: Failure | None = None) -> Case[DeletedContactProperty]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_contact_property_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_property_invalid_response(value: DeletedContactProperty, failure: Failure | None = None) -> Case[DeletedContactProperty]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_contact_property_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_property_defect(value: DeletedContactProperty, failure: Failure | None = None) -> Case[DeletedContactProperty]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_contact_property_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_property_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedContactProperty]:
    return Case.retry(failure, after_seconds)

setattr(delete_contact_property_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_contact_property_default() -> Case[DeletedContactProperty]:
    return Case.branch_result(DELETED, DeletedContactProperty(id='property-1', deleted=True))

setattr(delete_contact_property_default, '__module__', "dex_connectors.resend.resendmock")

def delete_broadcast_deleted(value: DeletedBroadcast, failure: Failure | None = None) -> Case[DeletedBroadcast]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_broadcast_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_broadcast_not_found(value: DeletedBroadcast, failure: Failure | None = None) -> Case[DeletedBroadcast]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_broadcast_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_broadcast_provider_rejected(value: DeletedBroadcast, failure: Failure | None = None) -> Case[DeletedBroadcast]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_broadcast_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_broadcast_invalid_response(value: DeletedBroadcast, failure: Failure | None = None) -> Case[DeletedBroadcast]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_broadcast_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_broadcast_defect(value: DeletedBroadcast, failure: Failure | None = None) -> Case[DeletedBroadcast]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_broadcast_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_broadcast_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedBroadcast]:
    return Case.retry(failure, after_seconds)

setattr(delete_broadcast_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_broadcast_default() -> Case[DeletedBroadcast]:
    return Case.branch_result(DELETED, DeletedBroadcast(id='broadcast-1', deleted=True))

setattr(delete_broadcast_default, '__module__', "dex_connectors.resend.resendmock")

def delete_template_deleted(value: DeletedTemplate, failure: Failure | None = None) -> Case[DeletedTemplate]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_template_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_template_not_found(value: DeletedTemplate, failure: Failure | None = None) -> Case[DeletedTemplate]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_template_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_template_provider_rejected(value: DeletedTemplate, failure: Failure | None = None) -> Case[DeletedTemplate]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_template_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_template_invalid_response(value: DeletedTemplate, failure: Failure | None = None) -> Case[DeletedTemplate]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_template_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_template_defect(value: DeletedTemplate, failure: Failure | None = None) -> Case[DeletedTemplate]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_template_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_template_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedTemplate]:
    return Case.retry(failure, after_seconds)

setattr(delete_template_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_template_default() -> Case[DeletedTemplate]:
    return Case.branch_result(DELETED, DeletedTemplate(id='template-1', deleted=True))

setattr(delete_template_default, '__module__', "dex_connectors.resend.resendmock")

def delete_suppression_deleted(value: DeletedSuppression, failure: Failure | None = None) -> Case[DeletedSuppression]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_suppression_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_suppression_not_found(value: DeletedSuppression, failure: Failure | None = None) -> Case[DeletedSuppression]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_suppression_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_suppression_provider_rejected(value: DeletedSuppression, failure: Failure | None = None) -> Case[DeletedSuppression]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_suppression_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_suppression_invalid_response(value: DeletedSuppression, failure: Failure | None = None) -> Case[DeletedSuppression]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_suppression_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_suppression_defect(value: DeletedSuppression, failure: Failure | None = None) -> Case[DeletedSuppression]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_suppression_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_suppression_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedSuppression]:
    return Case.retry(failure, after_seconds)

setattr(delete_suppression_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_suppression_default() -> Case[DeletedSuppression]:
    return Case.branch_result(DELETED, DeletedSuppression(id='suppression-1', deleted=True))

setattr(delete_suppression_default, '__module__', "dex_connectors.resend.resendmock")

def delete_webhook_deleted(value: DeletedWebhook, failure: Failure | None = None) -> Case[DeletedWebhook]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_webhook_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_webhook_not_found(value: DeletedWebhook, failure: Failure | None = None) -> Case[DeletedWebhook]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_webhook_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_webhook_provider_rejected(value: DeletedWebhook, failure: Failure | None = None) -> Case[DeletedWebhook]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_webhook_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_webhook_invalid_response(value: DeletedWebhook, failure: Failure | None = None) -> Case[DeletedWebhook]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_webhook_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_webhook_defect(value: DeletedWebhook, failure: Failure | None = None) -> Case[DeletedWebhook]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_webhook_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_webhook_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedWebhook]:
    return Case.retry(failure, after_seconds)

setattr(delete_webhook_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_webhook_default() -> Case[DeletedWebhook]:
    return Case.branch_result(DELETED, DeletedWebhook(id='webhook-1', deleted=True))

setattr(delete_webhook_default, '__module__', "dex_connectors.resend.resendmock")

def delete_event_deleted(value: DeletedEvent, failure: Failure | None = None) -> Case[DeletedEvent]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_event_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_event_not_found(value: DeletedEvent, failure: Failure | None = None) -> Case[DeletedEvent]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_event_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_event_provider_rejected(value: DeletedEvent, failure: Failure | None = None) -> Case[DeletedEvent]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_event_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_event_invalid_response(value: DeletedEvent, failure: Failure | None = None) -> Case[DeletedEvent]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_event_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_event_defect(value: DeletedEvent, failure: Failure | None = None) -> Case[DeletedEvent]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_event_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_event_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedEvent]:
    return Case.retry(failure, after_seconds)

setattr(delete_event_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_event_default() -> Case[DeletedEvent]:
    return Case.branch_result(DELETED, DeletedEvent(id='event-1', deleted=True))

setattr(delete_event_default, '__module__', "dex_connectors.resend.resendmock")

def delete_automation_deleted(value: DeletedAutomation, failure: Failure | None = None) -> Case[DeletedAutomation]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_automation_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_automation_not_found(value: DeletedAutomation, failure: Failure | None = None) -> Case[DeletedAutomation]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_automation_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_automation_provider_rejected(value: DeletedAutomation, failure: Failure | None = None) -> Case[DeletedAutomation]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_automation_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_automation_invalid_response(value: DeletedAutomation, failure: Failure | None = None) -> Case[DeletedAutomation]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_automation_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_automation_defect(value: DeletedAutomation, failure: Failure | None = None) -> Case[DeletedAutomation]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_automation_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_automation_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedAutomation]:
    return Case.retry(failure, after_seconds)

setattr(delete_automation_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_automation_default() -> Case[DeletedAutomation]:
    return Case.branch_result(DELETED, DeletedAutomation(id='automation-1', deleted=True))

setattr(delete_automation_default, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_deleted(value: DeletedInbox, failure: Failure | None = None) -> Case[DeletedInbox]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_inbox_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_not_found(value: DeletedInbox, failure: Failure | None = None) -> Case[DeletedInbox]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_inbox_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_provider_rejected(value: DeletedInbox, failure: Failure | None = None) -> Case[DeletedInbox]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_inbox_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_invalid_response(value: DeletedInbox, failure: Failure | None = None) -> Case[DeletedInbox]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_inbox_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_defect(value: DeletedInbox, failure: Failure | None = None) -> Case[DeletedInbox]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_inbox_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedInbox]:
    return Case.retry(failure, after_seconds)

setattr(delete_inbox_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_default() -> Case[DeletedInbox]:
    return Case.branch_result(DELETED, DeletedInbox(id='inbox-1', deleted=True))

setattr(delete_inbox_default, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_label_deleted(value: DeletedInboxLabel, failure: Failure | None = None) -> Case[DeletedInboxLabel]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_inbox_label_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_label_not_found(value: DeletedInboxLabel, failure: Failure | None = None) -> Case[DeletedInboxLabel]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_inbox_label_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_label_provider_rejected(value: DeletedInboxLabel, failure: Failure | None = None) -> Case[DeletedInboxLabel]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_inbox_label_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_label_invalid_response(value: DeletedInboxLabel, failure: Failure | None = None) -> Case[DeletedInboxLabel]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_inbox_label_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_label_defect(value: DeletedInboxLabel, failure: Failure | None = None) -> Case[DeletedInboxLabel]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_inbox_label_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_label_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedInboxLabel]:
    return Case.retry(failure, after_seconds)

setattr(delete_inbox_label_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_label_default() -> Case[DeletedInboxLabel]:
    return Case.branch_result(DELETED, DeletedInboxLabel(id='label-1', deleted=True))

setattr(delete_inbox_label_default, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_thread_deleted(value: DeletedInboxThread, failure: Failure | None = None) -> Case[DeletedInboxThread]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_inbox_thread_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_thread_not_found(value: DeletedInboxThread, failure: Failure | None = None) -> Case[DeletedInboxThread]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_inbox_thread_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_thread_provider_rejected(value: DeletedInboxThread, failure: Failure | None = None) -> Case[DeletedInboxThread]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_inbox_thread_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_thread_invalid_response(value: DeletedInboxThread, failure: Failure | None = None) -> Case[DeletedInboxThread]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_inbox_thread_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_thread_defect(value: DeletedInboxThread, failure: Failure | None = None) -> Case[DeletedInboxThread]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_inbox_thread_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_thread_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedInboxThread]:
    return Case.retry(failure, after_seconds)

setattr(delete_inbox_thread_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_thread_default() -> Case[DeletedInboxThread]:
    return Case.branch_result(DELETED, DeletedInboxThread(id='thread-1', deleted=True))

setattr(delete_inbox_thread_default, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_draft_deleted(value: DeletedInboxDraft, failure: Failure | None = None) -> Case[DeletedInboxDraft]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_inbox_draft_deleted, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_draft_not_found(value: DeletedInboxDraft, failure: Failure | None = None) -> Case[DeletedInboxDraft]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_inbox_draft_not_found, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_draft_provider_rejected(value: DeletedInboxDraft, failure: Failure | None = None) -> Case[DeletedInboxDraft]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_inbox_draft_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_draft_invalid_response(value: DeletedInboxDraft, failure: Failure | None = None) -> Case[DeletedInboxDraft]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_inbox_draft_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_draft_defect(value: DeletedInboxDraft, failure: Failure | None = None) -> Case[DeletedInboxDraft]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_inbox_draft_defect, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_draft_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedInboxDraft]:
    return Case.retry(failure, after_seconds)

setattr(delete_inbox_draft_retry, '__module__', "dex_connectors.resend.resendmock")

def delete_inbox_draft_default() -> Case[DeletedInboxDraft]:
    return Case.branch_result(DELETED, DeletedInboxDraft(id='draft-1', deleted=True))

setattr(delete_inbox_draft_default, '__module__', "dex_connectors.resend.resendmock")

def stop_automation_stopped(value: AutomationStatus, failure: Failure | None = None) -> Case[AutomationStatus]:
    return Case.branch_result(STOPPED, value, failure)

setattr(stop_automation_stopped, '__module__', "dex_connectors.resend.resendmock")

def stop_automation_not_found(value: AutomationStatus, failure: Failure | None = None) -> Case[AutomationStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(stop_automation_not_found, '__module__', "dex_connectors.resend.resendmock")

def stop_automation_provider_rejected(value: AutomationStatus, failure: Failure | None = None) -> Case[AutomationStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(stop_automation_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def stop_automation_invalid_response(value: AutomationStatus, failure: Failure | None = None) -> Case[AutomationStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(stop_automation_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def stop_automation_defect(value: AutomationStatus, failure: Failure | None = None) -> Case[AutomationStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(stop_automation_defect, '__module__', "dex_connectors.resend.resendmock")

def stop_automation_retry(failure: Failure, after_seconds: float = 0) -> Case[AutomationStatus]:
    return Case.retry(failure, after_seconds)

setattr(stop_automation_retry, '__module__', "dex_connectors.resend.resendmock")

def stop_automation_default() -> Case[AutomationStatus]:
    return Case.branch_result(STOPPED, AutomationStatus(id='automation-1', status='disabled'))

setattr(stop_automation_default, '__module__', "dex_connectors.resend.resendmock")

def publish_template_published(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(PUBLISHED, value, failure)

setattr(publish_template_published, '__module__', "dex_connectors.resend.resendmock")

def publish_template_not_found(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(publish_template_not_found, '__module__', "dex_connectors.resend.resendmock")

def publish_template_provider_rejected(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(publish_template_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def publish_template_invalid_response(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(publish_template_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def publish_template_defect(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(publish_template_defect, '__module__', "dex_connectors.resend.resendmock")

def publish_template_retry(failure: Failure, after_seconds: float = 0) -> Case[TemplateReference]:
    return Case.retry(failure, after_seconds)

setattr(publish_template_retry, '__module__', "dex_connectors.resend.resendmock")

def publish_template_default() -> Case[TemplateReference]:
    return Case.branch_result(PUBLISHED, TemplateReference(id='template-1'))

setattr(publish_template_default, '__module__', "dex_connectors.resend.resendmock")

def cancel_broadcast_cancelled(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(CANCELLED, value, failure)

setattr(cancel_broadcast_cancelled, '__module__', "dex_connectors.resend.resendmock")

def cancel_broadcast_not_found(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_broadcast_not_found, '__module__', "dex_connectors.resend.resendmock")

def cancel_broadcast_provider_rejected(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_broadcast_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def cancel_broadcast_invalid_response(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_broadcast_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def cancel_broadcast_defect(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_broadcast_defect, '__module__', "dex_connectors.resend.resendmock")

def cancel_broadcast_retry(failure: Failure, after_seconds: float = 0) -> Case[BroadcastReference]:
    return Case.retry(failure, after_seconds)

setattr(cancel_broadcast_retry, '__module__', "dex_connectors.resend.resendmock")

def cancel_broadcast_default() -> Case[BroadcastReference]:
    return Case.branch_result(CANCELLED, BroadcastReference(id='broadcast-1'))

setattr(cancel_broadcast_default, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_verification_started(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(VERIFICATION_STARTED, value, failure)

setattr(verify_domain_verification_started, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_not_found(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(verify_domain_not_found, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_provider_rejected(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(verify_domain_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_invalid_response(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(verify_domain_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_defect(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(verify_domain_defect, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_retry(failure: Failure, after_seconds: float = 0) -> Case[DomainReference]:
    return Case.retry(failure, after_seconds)

setattr(verify_domain_retry, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_default() -> Case[DomainReference]:
    return Case.branch_result(VERIFICATION_STARTED, DomainReference(id='domain-1'))

setattr(verify_domain_default, '__module__', "dex_connectors.resend.resendmock")

def cancel_scheduled_email_cancelled(value: EmailReference, failure: Failure | None = None) -> Case[EmailReference]:
    return Case.branch_result(CANCELLED, value, failure)

setattr(cancel_scheduled_email_cancelled, '__module__', "dex_connectors.resend.resendmock")

def cancel_scheduled_email_not_found(value: EmailReference, failure: Failure | None = None) -> Case[EmailReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_scheduled_email_not_found, '__module__', "dex_connectors.resend.resendmock")

def cancel_scheduled_email_provider_rejected(value: EmailReference, failure: Failure | None = None) -> Case[EmailReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_scheduled_email_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def cancel_scheduled_email_invalid_response(value: EmailReference, failure: Failure | None = None) -> Case[EmailReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_scheduled_email_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def cancel_scheduled_email_defect(value: EmailReference, failure: Failure | None = None) -> Case[EmailReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_scheduled_email_defect, '__module__', "dex_connectors.resend.resendmock")

def cancel_scheduled_email_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailReference]:
    return Case.retry(failure, after_seconds)

setattr(cancel_scheduled_email_retry, '__module__', "dex_connectors.resend.resendmock")

def cancel_scheduled_email_default() -> Case[EmailReference]:
    return Case.branch_result(CANCELLED, EmailReference(id='email-1'))

setattr(cancel_scheduled_email_default, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_claim_verification_started(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(VERIFICATION_STARTED, value, failure)

setattr(verify_domain_claim_verification_started, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_claim_not_found(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(verify_domain_claim_not_found, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_claim_provider_rejected(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(verify_domain_claim_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_claim_invalid_response(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(verify_domain_claim_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_claim_defect(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(DEFECT, value, failure)

setattr(verify_domain_claim_defect, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_claim_retry(failure: Failure, after_seconds: float = 0) -> Case[DomainClaim]:
    return Case.retry(failure, after_seconds)

setattr(verify_domain_claim_retry, '__module__', "dex_connectors.resend.resendmock")

def verify_domain_claim_default() -> Case[DomainClaim]:
    return Case.branch_result(VERIFICATION_STARTED, DomainClaim(id='claim-1', name='example.test', status='pending', domain_id='domain-1', region='us-east-1', record=DomainClaimRecord(type='TXT', name='example.test', value='resend-domain-verification=example', ttl='Auto')))

setattr(verify_domain_claim_default, '__module__', "dex_connectors.resend.resendmock")

def add_contact_to_segment_added(value: ContactSegmentReference, failure: Failure | None = None) -> Case[ContactSegmentReference]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_contact_to_segment_added, '__module__', "dex_connectors.resend.resendmock")

def add_contact_to_segment_not_found(value: ContactSegmentReference, failure: Failure | None = None) -> Case[ContactSegmentReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(add_contact_to_segment_not_found, '__module__', "dex_connectors.resend.resendmock")

def add_contact_to_segment_provider_rejected(value: ContactSegmentReference, failure: Failure | None = None) -> Case[ContactSegmentReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_contact_to_segment_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def add_contact_to_segment_invalid_response(value: ContactSegmentReference, failure: Failure | None = None) -> Case[ContactSegmentReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(add_contact_to_segment_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def add_contact_to_segment_defect(value: ContactSegmentReference, failure: Failure | None = None) -> Case[ContactSegmentReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_contact_to_segment_defect, '__module__', "dex_connectors.resend.resendmock")

def add_contact_to_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactSegmentReference]:
    return Case.retry(failure, after_seconds)

setattr(add_contact_to_segment_retry, '__module__', "dex_connectors.resend.resendmock")

def add_contact_to_segment_default() -> Case[ContactSegmentReference]:
    return Case.branch_result(ADDED, ContactSegmentReference(contact_id='contact-1', segment_id='segment-1'))

setattr(add_contact_to_segment_default, '__module__', "dex_connectors.resend.resendmock")

def remove_contact_from_segment_removed(value: RemovedContactSegment, failure: Failure | None = None) -> Case[RemovedContactSegment]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_contact_from_segment_removed, '__module__', "dex_connectors.resend.resendmock")

def remove_contact_from_segment_not_found(value: RemovedContactSegment, failure: Failure | None = None) -> Case[RemovedContactSegment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(remove_contact_from_segment_not_found, '__module__', "dex_connectors.resend.resendmock")

def remove_contact_from_segment_provider_rejected(value: RemovedContactSegment, failure: Failure | None = None) -> Case[RemovedContactSegment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_contact_from_segment_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def remove_contact_from_segment_invalid_response(value: RemovedContactSegment, failure: Failure | None = None) -> Case[RemovedContactSegment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(remove_contact_from_segment_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def remove_contact_from_segment_defect(value: RemovedContactSegment, failure: Failure | None = None) -> Case[RemovedContactSegment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_contact_from_segment_defect, '__module__', "dex_connectors.resend.resendmock")

def remove_contact_from_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[RemovedContactSegment]:
    return Case.retry(failure, after_seconds)

setattr(remove_contact_from_segment_retry, '__module__', "dex_connectors.resend.resendmock")

def remove_contact_from_segment_default() -> Case[RemovedContactSegment]:
    return Case.branch_result(REMOVED, RemovedContactSegment(contact_id='contact-1', segment_id='segment-1', deleted=True))

setattr(remove_contact_from_segment_default, '__module__', "dex_connectors.resend.resendmock")

def update_contact_updated(value: ContactReference, failure: Failure | None = None) -> Case[ContactReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_updated, '__module__', "dex_connectors.resend.resendmock")

def update_contact_not_found(value: ContactReference, failure: Failure | None = None) -> Case[ContactReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_contact_provider_rejected(value: ContactReference, failure: Failure | None = None) -> Case[ContactReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_contact_invalid_response(value: ContactReference, failure: Failure | None = None) -> Case[ContactReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_contact_defect(value: ContactReference, failure: Failure | None = None) -> Case[ContactReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_defect, '__module__', "dex_connectors.resend.resendmock")

def update_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactReference]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_retry, '__module__', "dex_connectors.resend.resendmock")

def update_contact_default() -> Case[ContactReference]:
    return Case.branch_result(UPDATED, ContactReference(id='contact-1'))

setattr(update_contact_default, '__module__', "dex_connectors.resend.resendmock")

def update_domain_updated(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_domain_updated, '__module__', "dex_connectors.resend.resendmock")

def update_domain_not_found(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_domain_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_domain_provider_rejected(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_domain_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_domain_invalid_response(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_domain_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_domain_defect(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_domain_defect, '__module__', "dex_connectors.resend.resendmock")

def update_domain_retry(failure: Failure, after_seconds: float = 0) -> Case[DomainReference]:
    return Case.retry(failure, after_seconds)

setattr(update_domain_retry, '__module__', "dex_connectors.resend.resendmock")

def update_domain_default() -> Case[DomainReference]:
    return Case.branch_result(UPDATED, DomainReference(id='domain-1'))

setattr(update_domain_default, '__module__', "dex_connectors.resend.resendmock")

def update_segment_updated(value: SegmentReference, failure: Failure | None = None) -> Case[SegmentReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_segment_updated, '__module__', "dex_connectors.resend.resendmock")

def update_segment_not_found(value: SegmentReference, failure: Failure | None = None) -> Case[SegmentReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_segment_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_segment_provider_rejected(value: SegmentReference, failure: Failure | None = None) -> Case[SegmentReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_segment_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_segment_invalid_response(value: SegmentReference, failure: Failure | None = None) -> Case[SegmentReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_segment_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_segment_defect(value: SegmentReference, failure: Failure | None = None) -> Case[SegmentReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_segment_defect, '__module__', "dex_connectors.resend.resendmock")

def update_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentReference]:
    return Case.retry(failure, after_seconds)

setattr(update_segment_retry, '__module__', "dex_connectors.resend.resendmock")

def update_segment_default() -> Case[SegmentReference]:
    return Case.branch_result(UPDATED, SegmentReference(id='segment-1'))

setattr(update_segment_default, '__module__', "dex_connectors.resend.resendmock")

def update_topic_updated(value: TopicReference, failure: Failure | None = None) -> Case[TopicReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_topic_updated, '__module__', "dex_connectors.resend.resendmock")

def update_topic_not_found(value: TopicReference, failure: Failure | None = None) -> Case[TopicReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_topic_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_topic_provider_rejected(value: TopicReference, failure: Failure | None = None) -> Case[TopicReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_topic_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_topic_invalid_response(value: TopicReference, failure: Failure | None = None) -> Case[TopicReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_topic_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_topic_defect(value: TopicReference, failure: Failure | None = None) -> Case[TopicReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_topic_defect, '__module__', "dex_connectors.resend.resendmock")

def update_topic_retry(failure: Failure, after_seconds: float = 0) -> Case[TopicReference]:
    return Case.retry(failure, after_seconds)

setattr(update_topic_retry, '__module__', "dex_connectors.resend.resendmock")

def update_topic_default() -> Case[TopicReference]:
    return Case.branch_result(UPDATED, TopicReference(id='topic-1'))

setattr(update_topic_default, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_label_updated(value: InboxLabelReference, failure: Failure | None = None) -> Case[InboxLabelReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_inbox_label_updated, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_label_not_found(value: InboxLabelReference, failure: Failure | None = None) -> Case[InboxLabelReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_inbox_label_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_label_provider_rejected(value: InboxLabelReference, failure: Failure | None = None) -> Case[InboxLabelReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_inbox_label_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_label_invalid_response(value: InboxLabelReference, failure: Failure | None = None) -> Case[InboxLabelReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_inbox_label_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_label_defect(value: InboxLabelReference, failure: Failure | None = None) -> Case[InboxLabelReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_inbox_label_defect, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_label_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxLabelReference]:
    return Case.retry(failure, after_seconds)

setattr(update_inbox_label_retry, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_label_default() -> Case[InboxLabelReference]:
    return Case.branch_result(UPDATED, InboxLabelReference(id='label-1'))

setattr(update_inbox_label_default, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_updated(value: InboxReference, failure: Failure | None = None) -> Case[InboxReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_inbox_updated, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_not_found(value: InboxReference, failure: Failure | None = None) -> Case[InboxReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_inbox_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_provider_rejected(value: InboxReference, failure: Failure | None = None) -> Case[InboxReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_inbox_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_invalid_response(value: InboxReference, failure: Failure | None = None) -> Case[InboxReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_inbox_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_defect(value: InboxReference, failure: Failure | None = None) -> Case[InboxReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_inbox_defect, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxReference]:
    return Case.retry(failure, after_seconds)

setattr(update_inbox_retry, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_default() -> Case[InboxReference]:
    return Case.branch_result(UPDATED, InboxReference(id='inbox-1'))

setattr(update_inbox_default, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_thread_updated(value: InboxThreadReference, failure: Failure | None = None) -> Case[InboxThreadReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_inbox_thread_updated, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_thread_not_found(value: InboxThreadReference, failure: Failure | None = None) -> Case[InboxThreadReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_inbox_thread_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_thread_provider_rejected(value: InboxThreadReference, failure: Failure | None = None) -> Case[InboxThreadReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_inbox_thread_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_thread_invalid_response(value: InboxThreadReference, failure: Failure | None = None) -> Case[InboxThreadReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_inbox_thread_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_thread_defect(value: InboxThreadReference, failure: Failure | None = None) -> Case[InboxThreadReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_inbox_thread_defect, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_thread_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxThreadReference]:
    return Case.retry(failure, after_seconds)

setattr(update_inbox_thread_retry, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_thread_default() -> Case[InboxThreadReference]:
    return Case.branch_result(UPDATED, InboxThreadReference(id='thread-1', folder='archive', read=True))

setattr(update_inbox_thread_default, '__module__', "dex_connectors.resend.resendmock")

def add_inbox_thread_labels_updated(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(UPDATED, value, failure)

setattr(add_inbox_thread_labels_updated, '__module__', "dex_connectors.resend.resendmock")

def add_inbox_thread_labels_not_found(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(add_inbox_thread_labels_not_found, '__module__', "dex_connectors.resend.resendmock")

def add_inbox_thread_labels_provider_rejected(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_inbox_thread_labels_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def add_inbox_thread_labels_invalid_response(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(add_inbox_thread_labels_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def add_inbox_thread_labels_defect(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_inbox_thread_labels_defect, '__module__', "dex_connectors.resend.resendmock")

def add_inbox_thread_labels_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxThreadLabelList]:
    return Case.retry(failure, after_seconds)

setattr(add_inbox_thread_labels_retry, '__module__', "dex_connectors.resend.resendmock")

def add_inbox_thread_labels_default() -> Case[InboxThreadLabelList]:
    return Case.branch_result(UPDATED, InboxThreadLabelList(data=(InboxLabel(id='label-1', name='Support', color='#D4A6FF'),)))

setattr(add_inbox_thread_labels_default, '__module__', "dex_connectors.resend.resendmock")

def set_inbox_thread_labels_updated(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(UPDATED, value, failure)

setattr(set_inbox_thread_labels_updated, '__module__', "dex_connectors.resend.resendmock")

def set_inbox_thread_labels_not_found(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(set_inbox_thread_labels_not_found, '__module__', "dex_connectors.resend.resendmock")

def set_inbox_thread_labels_provider_rejected(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_inbox_thread_labels_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def set_inbox_thread_labels_invalid_response(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_inbox_thread_labels_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def set_inbox_thread_labels_defect(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_inbox_thread_labels_defect, '__module__', "dex_connectors.resend.resendmock")

def set_inbox_thread_labels_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxThreadLabelList]:
    return Case.retry(failure, after_seconds)

setattr(set_inbox_thread_labels_retry, '__module__', "dex_connectors.resend.resendmock")

def set_inbox_thread_labels_default() -> Case[InboxThreadLabelList]:
    return Case.branch_result(UPDATED, InboxThreadLabelList(data=(InboxLabel(id='label-1', name='Support', color='#D4A6FF'),)))

setattr(set_inbox_thread_labels_default, '__module__', "dex_connectors.resend.resendmock")

def remove_inbox_thread_label_updated(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(UPDATED, value, failure)

setattr(remove_inbox_thread_label_updated, '__module__', "dex_connectors.resend.resendmock")

def remove_inbox_thread_label_not_found(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(remove_inbox_thread_label_not_found, '__module__', "dex_connectors.resend.resendmock")

def remove_inbox_thread_label_provider_rejected(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_inbox_thread_label_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def remove_inbox_thread_label_invalid_response(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(remove_inbox_thread_label_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def remove_inbox_thread_label_defect(value: InboxThreadLabelList, failure: Failure | None = None) -> Case[InboxThreadLabelList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_inbox_thread_label_defect, '__module__', "dex_connectors.resend.resendmock")

def remove_inbox_thread_label_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxThreadLabelList]:
    return Case.retry(failure, after_seconds)

setattr(remove_inbox_thread_label_retry, '__module__', "dex_connectors.resend.resendmock")

def remove_inbox_thread_label_default() -> Case[InboxThreadLabelList]:
    return Case.branch_result(UPDATED, InboxThreadLabelList(data=()))

setattr(remove_inbox_thread_label_default, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_agent_updated(value: InboxAgentReference, failure: Failure | None = None) -> Case[InboxAgentReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_inbox_agent_updated, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_agent_not_found(value: InboxAgentReference, failure: Failure | None = None) -> Case[InboxAgentReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_inbox_agent_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_agent_provider_rejected(value: InboxAgentReference, failure: Failure | None = None) -> Case[InboxAgentReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_inbox_agent_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_agent_invalid_response(value: InboxAgentReference, failure: Failure | None = None) -> Case[InboxAgentReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_inbox_agent_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_agent_defect(value: InboxAgentReference, failure: Failure | None = None) -> Case[InboxAgentReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_inbox_agent_defect, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_agent_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxAgentReference]:
    return Case.retry(failure, after_seconds)

setattr(update_inbox_agent_retry, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_agent_default() -> Case[InboxAgentReference]:
    return Case.branch_result(UPDATED, InboxAgentReference(id='agent-1'))

setattr(update_inbox_agent_default, '__module__', "dex_connectors.resend.resendmock")

def update_broadcast_updated(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_broadcast_updated, '__module__', "dex_connectors.resend.resendmock")

def update_broadcast_not_found(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_broadcast_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_broadcast_provider_rejected(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_broadcast_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_broadcast_invalid_response(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_broadcast_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_broadcast_defect(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_broadcast_defect, '__module__', "dex_connectors.resend.resendmock")

def update_broadcast_retry(failure: Failure, after_seconds: float = 0) -> Case[BroadcastReference]:
    return Case.retry(failure, after_seconds)

setattr(update_broadcast_retry, '__module__', "dex_connectors.resend.resendmock")

def update_broadcast_default() -> Case[BroadcastReference]:
    return Case.branch_result(UPDATED, BroadcastReference(id='broadcast-1'))

setattr(update_broadcast_default, '__module__', "dex_connectors.resend.resendmock")

def update_webhook_updated(value: WebhookReference, failure: Failure | None = None) -> Case[WebhookReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_webhook_updated, '__module__', "dex_connectors.resend.resendmock")

def update_webhook_not_found(value: WebhookReference, failure: Failure | None = None) -> Case[WebhookReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_webhook_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_webhook_provider_rejected(value: WebhookReference, failure: Failure | None = None) -> Case[WebhookReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_webhook_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_webhook_invalid_response(value: WebhookReference, failure: Failure | None = None) -> Case[WebhookReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_webhook_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_webhook_defect(value: WebhookReference, failure: Failure | None = None) -> Case[WebhookReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_webhook_defect, '__module__', "dex_connectors.resend.resendmock")

def update_webhook_retry(failure: Failure, after_seconds: float = 0) -> Case[WebhookReference]:
    return Case.retry(failure, after_seconds)

setattr(update_webhook_retry, '__module__', "dex_connectors.resend.resendmock")

def update_webhook_default() -> Case[WebhookReference]:
    return Case.branch_result(UPDATED, WebhookReference(id='webhook-1'))

setattr(update_webhook_default, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_draft_updated(value: InboxDraftReference, failure: Failure | None = None) -> Case[InboxDraftReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_inbox_draft_updated, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_draft_not_found(value: InboxDraftReference, failure: Failure | None = None) -> Case[InboxDraftReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_inbox_draft_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_draft_provider_rejected(value: InboxDraftReference, failure: Failure | None = None) -> Case[InboxDraftReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_inbox_draft_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_draft_invalid_response(value: InboxDraftReference, failure: Failure | None = None) -> Case[InboxDraftReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_inbox_draft_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_draft_defect(value: InboxDraftReference, failure: Failure | None = None) -> Case[InboxDraftReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_inbox_draft_defect, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_draft_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxDraftReference]:
    return Case.retry(failure, after_seconds)

setattr(update_inbox_draft_retry, '__module__', "dex_connectors.resend.resendmock")

def update_inbox_draft_default() -> Case[InboxDraftReference]:
    return Case.branch_result(UPDATED, InboxDraftReference(id='draft-1'))

setattr(update_inbox_draft_default, '__module__', "dex_connectors.resend.resendmock")

def update_event_updated(value: EventReference, failure: Failure | None = None) -> Case[EventReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_event_updated, '__module__', "dex_connectors.resend.resendmock")

def update_event_not_found(value: EventReference, failure: Failure | None = None) -> Case[EventReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_event_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_event_provider_rejected(value: EventReference, failure: Failure | None = None) -> Case[EventReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_event_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_event_invalid_response(value: EventReference, failure: Failure | None = None) -> Case[EventReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_event_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_event_defect(value: EventReference, failure: Failure | None = None) -> Case[EventReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_event_defect, '__module__', "dex_connectors.resend.resendmock")

def update_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventReference]:
    return Case.retry(failure, after_seconds)

setattr(update_event_retry, '__module__', "dex_connectors.resend.resendmock")

def update_event_default() -> Case[EventReference]:
    return Case.branch_result(UPDATED, EventReference(id='event-1'))

setattr(update_event_default, '__module__', "dex_connectors.resend.resendmock")

def update_scheduled_email_updated(value: EmailReference, failure: Failure | None = None) -> Case[EmailReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_scheduled_email_updated, '__module__', "dex_connectors.resend.resendmock")

def update_scheduled_email_not_found(value: EmailReference, failure: Failure | None = None) -> Case[EmailReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_scheduled_email_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_scheduled_email_provider_rejected(value: EmailReference, failure: Failure | None = None) -> Case[EmailReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_scheduled_email_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_scheduled_email_invalid_response(value: EmailReference, failure: Failure | None = None) -> Case[EmailReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_scheduled_email_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_scheduled_email_defect(value: EmailReference, failure: Failure | None = None) -> Case[EmailReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_scheduled_email_defect, '__module__', "dex_connectors.resend.resendmock")

def update_scheduled_email_retry(failure: Failure, after_seconds: float = 0) -> Case[EmailReference]:
    return Case.retry(failure, after_seconds)

setattr(update_scheduled_email_retry, '__module__', "dex_connectors.resend.resendmock")

def update_scheduled_email_default() -> Case[EmailReference]:
    return Case.branch_result(UPDATED, EmailReference(id='email-1'))

setattr(update_scheduled_email_default, '__module__', "dex_connectors.resend.resendmock")

def update_contact_property_updated(value: ContactPropertyReference, failure: Failure | None = None) -> Case[ContactPropertyReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_property_updated, '__module__', "dex_connectors.resend.resendmock")

def update_contact_property_not_found(value: ContactPropertyReference, failure: Failure | None = None) -> Case[ContactPropertyReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_property_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_contact_property_provider_rejected(value: ContactPropertyReference, failure: Failure | None = None) -> Case[ContactPropertyReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_property_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_contact_property_invalid_response(value: ContactPropertyReference, failure: Failure | None = None) -> Case[ContactPropertyReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_property_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_contact_property_defect(value: ContactPropertyReference, failure: Failure | None = None) -> Case[ContactPropertyReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_property_defect, '__module__', "dex_connectors.resend.resendmock")

def update_contact_property_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactPropertyReference]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_property_retry, '__module__', "dex_connectors.resend.resendmock")

def update_contact_property_default() -> Case[ContactPropertyReference]:
    return Case.branch_result(UPDATED, ContactPropertyReference(id='property-1'))

setattr(update_contact_property_default, '__module__', "dex_connectors.resend.resendmock")

def update_contact_topics_updated(value: UpdatedContactTopics, failure: Failure | None = None) -> Case[UpdatedContactTopics]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_contact_topics_updated, '__module__', "dex_connectors.resend.resendmock")

def update_contact_topics_not_found(value: UpdatedContactTopics, failure: Failure | None = None) -> Case[UpdatedContactTopics]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_contact_topics_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_contact_topics_provider_rejected(value: UpdatedContactTopics, failure: Failure | None = None) -> Case[UpdatedContactTopics]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_contact_topics_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_contact_topics_invalid_response(value: UpdatedContactTopics, failure: Failure | None = None) -> Case[UpdatedContactTopics]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_contact_topics_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_contact_topics_defect(value: UpdatedContactTopics, failure: Failure | None = None) -> Case[UpdatedContactTopics]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_contact_topics_defect, '__module__', "dex_connectors.resend.resendmock")

def update_contact_topics_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedContactTopics]:
    return Case.retry(failure, after_seconds)

setattr(update_contact_topics_retry, '__module__', "dex_connectors.resend.resendmock")

def update_contact_topics_default() -> Case[UpdatedContactTopics]:
    return Case.branch_result(UPDATED, UpdatedContactTopics(contact_id='contact-1', topics=(ContactTopicSubscription(id='topic-1', subscription='opt_in'),)))

setattr(update_contact_topics_default, '__module__', "dex_connectors.resend.resendmock")

def send_batch_emails_sent(value: SentEmailPage, failure: Failure | None = None) -> Case[SentEmailPage]:
    return Case.branch_result(SENT, value, failure)

setattr(send_batch_emails_sent, '__module__', "dex_connectors.resend.resendmock")

def send_batch_emails_provider_rejected(value: SentEmailPage, failure: Failure | None = None) -> Case[SentEmailPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_batch_emails_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def send_batch_emails_invalid_response(value: SentEmailPage, failure: Failure | None = None) -> Case[SentEmailPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(send_batch_emails_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def send_batch_emails_defect(value: SentEmailPage, failure: Failure | None = None) -> Case[SentEmailPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_batch_emails_defect, '__module__', "dex_connectors.resend.resendmock")

def send_batch_emails_retry(failure: Failure, after_seconds: float = 0) -> Case[SentEmailPage]:
    return Case.retry(failure, after_seconds)

setattr(send_batch_emails_retry, '__module__', "dex_connectors.resend.resendmock")

def send_batch_emails_default() -> Case[SentEmailPage]:
    return Case.branch_result(SENT, SentEmailPage(data=(SentEmail(id='email-1'), SentEmail(id='email-2'))))

setattr(send_batch_emails_default, '__module__', "dex_connectors.resend.resendmock")

def update_template_updated(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_template_updated, '__module__', "dex_connectors.resend.resendmock")

def update_template_not_found(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_template_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_template_provider_rejected(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_template_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_template_invalid_response(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_template_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_template_defect(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_template_defect, '__module__', "dex_connectors.resend.resendmock")

def update_template_retry(failure: Failure, after_seconds: float = 0) -> Case[TemplateReference]:
    return Case.retry(failure, after_seconds)

setattr(update_template_retry, '__module__', "dex_connectors.resend.resendmock")

def update_template_default() -> Case[TemplateReference]:
    return Case.branch_result(UPDATED, TemplateReference(id='template-1'))

setattr(update_template_default, '__module__', "dex_connectors.resend.resendmock")

def update_automation_updated(value: AutomationReference, failure: Failure | None = None) -> Case[AutomationReference]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_automation_updated, '__module__', "dex_connectors.resend.resendmock")

def update_automation_not_found(value: AutomationReference, failure: Failure | None = None) -> Case[AutomationReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_automation_not_found, '__module__', "dex_connectors.resend.resendmock")

def update_automation_provider_rejected(value: AutomationReference, failure: Failure | None = None) -> Case[AutomationReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_automation_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def update_automation_invalid_response(value: AutomationReference, failure: Failure | None = None) -> Case[AutomationReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_automation_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def update_automation_defect(value: AutomationReference, failure: Failure | None = None) -> Case[AutomationReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_automation_defect, '__module__', "dex_connectors.resend.resendmock")

def update_automation_retry(failure: Failure, after_seconds: float = 0) -> Case[AutomationReference]:
    return Case.retry(failure, after_seconds)

setattr(update_automation_retry, '__module__', "dex_connectors.resend.resendmock")

def update_automation_default() -> Case[AutomationReference]:
    return Case.branch_result(UPDATED, AutomationReference(id='automation-1'))

setattr(update_automation_default, '__module__', "dex_connectors.resend.resendmock")

def batch_remove_suppressions_removed(value: RemovedSuppressionBatch, failure: Failure | None = None) -> Case[RemovedSuppressionBatch]:
    return Case.branch_result(REMOVED, value, failure)

setattr(batch_remove_suppressions_removed, '__module__', "dex_connectors.resend.resendmock")

def batch_remove_suppressions_provider_rejected(value: RemovedSuppressionBatch, failure: Failure | None = None) -> Case[RemovedSuppressionBatch]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(batch_remove_suppressions_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def batch_remove_suppressions_invalid_response(value: RemovedSuppressionBatch, failure: Failure | None = None) -> Case[RemovedSuppressionBatch]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(batch_remove_suppressions_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def batch_remove_suppressions_defect(value: RemovedSuppressionBatch, failure: Failure | None = None) -> Case[RemovedSuppressionBatch]:
    return Case.branch_result(DEFECT, value, failure)

setattr(batch_remove_suppressions_defect, '__module__', "dex_connectors.resend.resendmock")

def batch_remove_suppressions_retry(failure: Failure, after_seconds: float = 0) -> Case[RemovedSuppressionBatch]:
    return Case.retry(failure, after_seconds)

setattr(batch_remove_suppressions_retry, '__module__', "dex_connectors.resend.resendmock")

def batch_remove_suppressions_default() -> Case[RemovedSuppressionBatch]:
    return Case.branch_result(REMOVED, RemovedSuppressionBatch(data=(DeletedSuppression(id='suppression-1', deleted=True),)))

setattr(batch_remove_suppressions_default, '__module__', "dex_connectors.resend.resendmock")

def reply_inbox_thread_email_sent(value: SentInboxThreadEmail, failure: Failure | None = None) -> Case[SentInboxThreadEmail]:
    return Case.branch_result(SENT, value, failure)

setattr(reply_inbox_thread_email_sent, '__module__', "dex_connectors.resend.resendmock")

def reply_inbox_thread_email_not_found(value: SentInboxThreadEmail, failure: Failure | None = None) -> Case[SentInboxThreadEmail]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(reply_inbox_thread_email_not_found, '__module__', "dex_connectors.resend.resendmock")

def reply_inbox_thread_email_provider_rejected(value: SentInboxThreadEmail, failure: Failure | None = None) -> Case[SentInboxThreadEmail]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(reply_inbox_thread_email_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def reply_inbox_thread_email_invalid_response(value: SentInboxThreadEmail, failure: Failure | None = None) -> Case[SentInboxThreadEmail]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(reply_inbox_thread_email_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def reply_inbox_thread_email_defect(value: SentInboxThreadEmail, failure: Failure | None = None) -> Case[SentInboxThreadEmail]:
    return Case.branch_result(DEFECT, value, failure)

setattr(reply_inbox_thread_email_defect, '__module__', "dex_connectors.resend.resendmock")

def reply_inbox_thread_email_retry(failure: Failure, after_seconds: float = 0) -> Case[SentInboxThreadEmail]:
    return Case.retry(failure, after_seconds)

setattr(reply_inbox_thread_email_retry, '__module__', "dex_connectors.resend.resendmock")

def reply_inbox_thread_email_default() -> Case[SentInboxThreadEmail]:
    return Case.branch_result(SENT, SentInboxThreadEmail(id='email-2'))

setattr(reply_inbox_thread_email_default, '__module__', "dex_connectors.resend.resendmock")

def forward_inbox_thread_email_sent(value: SentInboxThreadEmail, failure: Failure | None = None) -> Case[SentInboxThreadEmail]:
    return Case.branch_result(SENT, value, failure)

setattr(forward_inbox_thread_email_sent, '__module__', "dex_connectors.resend.resendmock")

def forward_inbox_thread_email_not_found(value: SentInboxThreadEmail, failure: Failure | None = None) -> Case[SentInboxThreadEmail]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(forward_inbox_thread_email_not_found, '__module__', "dex_connectors.resend.resendmock")

def forward_inbox_thread_email_provider_rejected(value: SentInboxThreadEmail, failure: Failure | None = None) -> Case[SentInboxThreadEmail]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(forward_inbox_thread_email_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def forward_inbox_thread_email_invalid_response(value: SentInboxThreadEmail, failure: Failure | None = None) -> Case[SentInboxThreadEmail]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(forward_inbox_thread_email_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def forward_inbox_thread_email_defect(value: SentInboxThreadEmail, failure: Failure | None = None) -> Case[SentInboxThreadEmail]:
    return Case.branch_result(DEFECT, value, failure)

setattr(forward_inbox_thread_email_defect, '__module__', "dex_connectors.resend.resendmock")

def forward_inbox_thread_email_retry(failure: Failure, after_seconds: float = 0) -> Case[SentInboxThreadEmail]:
    return Case.retry(failure, after_seconds)

setattr(forward_inbox_thread_email_retry, '__module__', "dex_connectors.resend.resendmock")

def forward_inbox_thread_email_default() -> Case[SentInboxThreadEmail]:
    return Case.branch_result(SENT, SentInboxThreadEmail(id='email-3'))

setattr(forward_inbox_thread_email_default, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_draft_created(value: InboxDraftReference, failure: Failure | None = None) -> Case[InboxDraftReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_inbox_draft_created, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_draft_not_found(value: InboxDraftReference, failure: Failure | None = None) -> Case[InboxDraftReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(create_inbox_draft_not_found, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_draft_provider_rejected(value: InboxDraftReference, failure: Failure | None = None) -> Case[InboxDraftReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_inbox_draft_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_draft_invalid_response(value: InboxDraftReference, failure: Failure | None = None) -> Case[InboxDraftReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_inbox_draft_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_draft_defect(value: InboxDraftReference, failure: Failure | None = None) -> Case[InboxDraftReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_inbox_draft_defect, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_draft_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxDraftReference]:
    return Case.retry(failure, after_seconds)

setattr(create_inbox_draft_retry, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_draft_default() -> Case[InboxDraftReference]:
    return Case.branch_result(CREATED, InboxDraftReference(id='draft-1'))

setattr(create_inbox_draft_default, '__module__', "dex_connectors.resend.resendmock")

def send_inbox_draft_sent(value: SentInboxDraft, failure: Failure | None = None) -> Case[SentInboxDraft]:
    return Case.branch_result(SENT, value, failure)

setattr(send_inbox_draft_sent, '__module__', "dex_connectors.resend.resendmock")

def send_inbox_draft_not_found(value: SentInboxDraft, failure: Failure | None = None) -> Case[SentInboxDraft]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(send_inbox_draft_not_found, '__module__', "dex_connectors.resend.resendmock")

def send_inbox_draft_provider_rejected(value: SentInboxDraft, failure: Failure | None = None) -> Case[SentInboxDraft]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_inbox_draft_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def send_inbox_draft_invalid_response(value: SentInboxDraft, failure: Failure | None = None) -> Case[SentInboxDraft]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(send_inbox_draft_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def send_inbox_draft_defect(value: SentInboxDraft, failure: Failure | None = None) -> Case[SentInboxDraft]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_inbox_draft_defect, '__module__', "dex_connectors.resend.resendmock")

def send_inbox_draft_retry(failure: Failure, after_seconds: float = 0) -> Case[SentInboxDraft]:
    return Case.retry(failure, after_seconds)

setattr(send_inbox_draft_retry, '__module__', "dex_connectors.resend.resendmock")

def send_inbox_draft_default() -> Case[SentInboxDraft]:
    return Case.branch_result(SENT, SentInboxDraft(id='email-1'))

setattr(send_inbox_draft_default, '__module__', "dex_connectors.resend.resendmock")

def duplicate_automation_duplicated(value: AutomationReference, failure: Failure | None = None) -> Case[AutomationReference]:
    return Case.branch_result(DUPLICATED, value, failure)

setattr(duplicate_automation_duplicated, '__module__', "dex_connectors.resend.resendmock")

def duplicate_automation_provider_rejected(value: AutomationReference, failure: Failure | None = None) -> Case[AutomationReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(duplicate_automation_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def duplicate_automation_defect(value: AutomationReference, failure: Failure | None = None) -> Case[AutomationReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(duplicate_automation_defect, '__module__', "dex_connectors.resend.resendmock")

def duplicate_automation_uncertain(value: AutomationReference, failure: Failure) -> Case[AutomationReference]:
    return Case.uncertain(value, failure)

setattr(duplicate_automation_uncertain, '__module__', "dex_connectors.resend.resendmock")

def duplicate_automation_retry(failure: Failure, after_seconds: float = 0) -> Case[AutomationReference]:
    return Case.retry(failure, after_seconds)

setattr(duplicate_automation_retry, '__module__', "dex_connectors.resend.resendmock")

def duplicate_automation_default() -> Case[AutomationReference]:
    return Case.branch_result(DUPLICATED, AutomationReference(id='automation-2'))

setattr(duplicate_automation_default, '__module__', "dex_connectors.resend.resendmock")

def duplicate_broadcast_duplicated(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(DUPLICATED, value, failure)

setattr(duplicate_broadcast_duplicated, '__module__', "dex_connectors.resend.resendmock")

def duplicate_broadcast_uncertain(value: BroadcastReference, failure: Failure) -> Case[BroadcastReference]:
    return Case.uncertain(value, failure)

setattr(duplicate_broadcast_uncertain, '__module__', "dex_connectors.resend.resendmock")

def duplicate_broadcast_provider_rejected(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(duplicate_broadcast_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def duplicate_broadcast_defect(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(duplicate_broadcast_defect, '__module__', "dex_connectors.resend.resendmock")

def duplicate_broadcast_retry(failure: Failure, after_seconds: float = 0) -> Case[BroadcastReference]:
    return Case.retry(failure, after_seconds)

setattr(duplicate_broadcast_retry, '__module__', "dex_connectors.resend.resendmock")

def duplicate_broadcast_default() -> Case[BroadcastReference]:
    return Case.branch_result(DUPLICATED, BroadcastReference(id='broadcast-2'))

setattr(duplicate_broadcast_default, '__module__', "dex_connectors.resend.resendmock")

def duplicate_template_duplicated(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(DUPLICATED, value, failure)

setattr(duplicate_template_duplicated, '__module__', "dex_connectors.resend.resendmock")

def duplicate_template_provider_rejected(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(duplicate_template_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def duplicate_template_defect(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(duplicate_template_defect, '__module__', "dex_connectors.resend.resendmock")

def duplicate_template_uncertain(value: TemplateReference, failure: Failure) -> Case[TemplateReference]:
    return Case.uncertain(value, failure)

setattr(duplicate_template_uncertain, '__module__', "dex_connectors.resend.resendmock")

def duplicate_template_retry(failure: Failure, after_seconds: float = 0) -> Case[TemplateReference]:
    return Case.retry(failure, after_seconds)

setattr(duplicate_template_retry, '__module__', "dex_connectors.resend.resendmock")

def duplicate_template_default() -> Case[TemplateReference]:
    return Case.branch_result(DUPLICATED, TemplateReference(id='template-2'))

setattr(duplicate_template_default, '__module__', "dex_connectors.resend.resendmock")

def replay_webhook_event_replayed(value: WebhookEvent, failure: Failure | None = None) -> Case[WebhookEvent]:
    return Case.branch_result(REPLAYED, value, failure)

setattr(replay_webhook_event_replayed, '__module__', "dex_connectors.resend.resendmock")

def replay_webhook_event_provider_rejected(value: WebhookEvent, failure: Failure | None = None) -> Case[WebhookEvent]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(replay_webhook_event_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def replay_webhook_event_defect(value: WebhookEvent, failure: Failure | None = None) -> Case[WebhookEvent]:
    return Case.branch_result(DEFECT, value, failure)

setattr(replay_webhook_event_defect, '__module__', "dex_connectors.resend.resendmock")

def replay_webhook_event_uncertain(value: WebhookEvent, failure: Failure) -> Case[WebhookEvent]:
    return Case.uncertain(value, failure)

setattr(replay_webhook_event_uncertain, '__module__', "dex_connectors.resend.resendmock")

def replay_webhook_event_retry(failure: Failure, after_seconds: float = 0) -> Case[WebhookEvent]:
    return Case.retry(failure, after_seconds)

setattr(replay_webhook_event_retry, '__module__', "dex_connectors.resend.resendmock")

def replay_webhook_event_default() -> Case[WebhookEvent]:
    return Case.branch_result(REPLAYED, WebhookEvent(id='event-1'))

setattr(replay_webhook_event_default, '__module__', "dex_connectors.resend.resendmock")

def send_event_sent(value: EventSendReference, failure: Failure | None = None) -> Case[EventSendReference]:
    return Case.branch_result(SENT, value, failure)

setattr(send_event_sent, '__module__', "dex_connectors.resend.resendmock")

def send_event_provider_rejected(value: EventSendReference, failure: Failure | None = None) -> Case[EventSendReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_event_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def send_event_defect(value: EventSendReference, failure: Failure | None = None) -> Case[EventSendReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_event_defect, '__module__', "dex_connectors.resend.resendmock")

def send_event_uncertain(value: EventSendReference, failure: Failure) -> Case[EventSendReference]:
    return Case.uncertain(value, failure)

setattr(send_event_uncertain, '__module__', "dex_connectors.resend.resendmock")

def send_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventSendReference]:
    return Case.retry(failure, after_seconds)

setattr(send_event_retry, '__module__', "dex_connectors.resend.resendmock")

def send_event_default() -> Case[EventSendReference]:
    return Case.branch_result(SENT, EventSendReference(event='order.paid'))

setattr(send_event_default, '__module__', "dex_connectors.resend.resendmock")

def create_contact_created(value: ContactReference, failure: Failure | None = None) -> Case[ContactReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_created, '__module__', "dex_connectors.resend.resendmock")

def create_contact_provider_rejected(value: ContactReference, failure: Failure | None = None) -> Case[ContactReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_contact_defect(value: ContactReference, failure: Failure | None = None) -> Case[ContactReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_defect, '__module__', "dex_connectors.resend.resendmock")

def create_contact_uncertain(value: ContactReference, failure: Failure) -> Case[ContactReference]:
    return Case.uncertain(value, failure)

setattr(create_contact_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_contact_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactReference]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_retry, '__module__', "dex_connectors.resend.resendmock")

def create_contact_default() -> Case[ContactReference]:
    return Case.branch_result(CREATED, ContactReference(id='contact-1'))

setattr(create_contact_default, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_created(value: InboxReference, failure: Failure | None = None) -> Case[InboxReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_inbox_created, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_provider_rejected(value: InboxReference, failure: Failure | None = None) -> Case[InboxReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_inbox_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_defect(value: InboxReference, failure: Failure | None = None) -> Case[InboxReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_inbox_defect, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_uncertain(value: InboxReference, failure: Failure) -> Case[InboxReference]:
    return Case.uncertain(value, failure)

setattr(create_inbox_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxReference]:
    return Case.retry(failure, after_seconds)

setattr(create_inbox_retry, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_default() -> Case[InboxReference]:
    return Case.branch_result(CREATED, InboxReference(id='inbox-1'))

setattr(create_inbox_default, '__module__', "dex_connectors.resend.resendmock")

def create_suppression_created(value: SuppressionReference, failure: Failure | None = None) -> Case[SuppressionReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_suppression_created, '__module__', "dex_connectors.resend.resendmock")

def create_suppression_provider_rejected(value: SuppressionReference, failure: Failure | None = None) -> Case[SuppressionReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_suppression_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_suppression_defect(value: SuppressionReference, failure: Failure | None = None) -> Case[SuppressionReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_suppression_defect, '__module__', "dex_connectors.resend.resendmock")

def create_suppression_uncertain(value: SuppressionReference, failure: Failure) -> Case[SuppressionReference]:
    return Case.uncertain(value, failure)

setattr(create_suppression_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_suppression_retry(failure: Failure, after_seconds: float = 0) -> Case[SuppressionReference]:
    return Case.retry(failure, after_seconds)

setattr(create_suppression_retry, '__module__', "dex_connectors.resend.resendmock")

def create_suppression_default() -> Case[SuppressionReference]:
    return Case.branch_result(CREATED, SuppressionReference(id='suppression-1'))

setattr(create_suppression_default, '__module__', "dex_connectors.resend.resendmock")

def batch_add_suppressions_added(value: SuppressionBatch, failure: Failure | None = None) -> Case[SuppressionBatch]:
    return Case.branch_result(ADDED, value, failure)

setattr(batch_add_suppressions_added, '__module__', "dex_connectors.resend.resendmock")

def batch_add_suppressions_provider_rejected(value: SuppressionBatch, failure: Failure | None = None) -> Case[SuppressionBatch]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(batch_add_suppressions_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def batch_add_suppressions_defect(value: SuppressionBatch, failure: Failure | None = None) -> Case[SuppressionBatch]:
    return Case.branch_result(DEFECT, value, failure)

setattr(batch_add_suppressions_defect, '__module__', "dex_connectors.resend.resendmock")

def batch_add_suppressions_uncertain(value: SuppressionBatch, failure: Failure) -> Case[SuppressionBatch]:
    return Case.uncertain(value, failure)

setattr(batch_add_suppressions_uncertain, '__module__', "dex_connectors.resend.resendmock")

def batch_add_suppressions_retry(failure: Failure, after_seconds: float = 0) -> Case[SuppressionBatch]:
    return Case.retry(failure, after_seconds)

setattr(batch_add_suppressions_retry, '__module__', "dex_connectors.resend.resendmock")

def batch_add_suppressions_default() -> Case[SuppressionBatch]:
    return Case.branch_result(ADDED, SuppressionBatch(data=(SuppressionReference(id='suppression-1'),)))

setattr(batch_add_suppressions_default, '__module__', "dex_connectors.resend.resendmock")

def send_broadcast_sent(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(SENT, value, failure)

setattr(send_broadcast_sent, '__module__', "dex_connectors.resend.resendmock")

def send_broadcast_not_found(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(send_broadcast_not_found, '__module__', "dex_connectors.resend.resendmock")

def send_broadcast_provider_rejected(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_broadcast_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def send_broadcast_invalid_response(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(send_broadcast_invalid_response, '__module__', "dex_connectors.resend.resendmock")

def send_broadcast_defect(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_broadcast_defect, '__module__', "dex_connectors.resend.resendmock")

def send_broadcast_uncertain(value: BroadcastReference, failure: Failure) -> Case[BroadcastReference]:
    return Case.uncertain(value, failure)

setattr(send_broadcast_uncertain, '__module__', "dex_connectors.resend.resendmock")

def send_broadcast_retry(failure: Failure, after_seconds: float = 0) -> Case[BroadcastReference]:
    return Case.retry(failure, after_seconds)

setattr(send_broadcast_retry, '__module__', "dex_connectors.resend.resendmock")

def send_broadcast_default() -> Case[BroadcastReference]:
    return Case.branch_result(SENT, BroadcastReference(id='broadcast-1'))

setattr(send_broadcast_default, '__module__', "dex_connectors.resend.resendmock")

def create_domain_created(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_domain_created, '__module__', "dex_connectors.resend.resendmock")

def create_domain_provider_rejected(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_domain_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_domain_defect(value: DomainReference, failure: Failure | None = None) -> Case[DomainReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_domain_defect, '__module__', "dex_connectors.resend.resendmock")

def create_domain_uncertain(value: DomainReference, failure: Failure) -> Case[DomainReference]:
    return Case.uncertain(value, failure)

setattr(create_domain_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_domain_retry(failure: Failure, after_seconds: float = 0) -> Case[DomainReference]:
    return Case.retry(failure, after_seconds)

setattr(create_domain_retry, '__module__', "dex_connectors.resend.resendmock")

def create_domain_default() -> Case[DomainReference]:
    return Case.branch_result(CREATED, DomainReference(id='domain-1'))

setattr(create_domain_default, '__module__', "dex_connectors.resend.resendmock")

def create_domain_claim_created(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_domain_claim_created, '__module__', "dex_connectors.resend.resendmock")

def create_domain_claim_provider_rejected(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_domain_claim_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_domain_claim_defect(value: DomainClaim, failure: Failure | None = None) -> Case[DomainClaim]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_domain_claim_defect, '__module__', "dex_connectors.resend.resendmock")

def create_domain_claim_uncertain(value: DomainClaim, failure: Failure) -> Case[DomainClaim]:
    return Case.uncertain(value, failure)

setattr(create_domain_claim_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_domain_claim_retry(failure: Failure, after_seconds: float = 0) -> Case[DomainClaim]:
    return Case.retry(failure, after_seconds)

setattr(create_domain_claim_retry, '__module__', "dex_connectors.resend.resendmock")

def create_domain_claim_default() -> Case[DomainClaim]:
    return Case.branch_result(CREATED, DomainClaim(id='claim-1', name='example.test', status='pending', domain_id='domain-1', region='us-east-1', record=DomainClaimRecord(type='TXT', name='example.test', value='resend-domain-verification=example', ttl='Auto')))

setattr(create_domain_claim_default, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_label_created(value: InboxLabelReference, failure: Failure | None = None) -> Case[InboxLabelReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_inbox_label_created, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_label_provider_rejected(value: InboxLabelReference, failure: Failure | None = None) -> Case[InboxLabelReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_inbox_label_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_label_defect(value: InboxLabelReference, failure: Failure | None = None) -> Case[InboxLabelReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_inbox_label_defect, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_label_uncertain(value: InboxLabelReference, failure: Failure) -> Case[InboxLabelReference]:
    return Case.uncertain(value, failure)

setattr(create_inbox_label_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_label_retry(failure: Failure, after_seconds: float = 0) -> Case[InboxLabelReference]:
    return Case.retry(failure, after_seconds)

setattr(create_inbox_label_retry, '__module__', "dex_connectors.resend.resendmock")

def create_inbox_label_default() -> Case[InboxLabelReference]:
    return Case.branch_result(CREATED, InboxLabelReference(id='label-1'))

setattr(create_inbox_label_default, '__module__', "dex_connectors.resend.resendmock")

def create_segment_created(value: SegmentReference, failure: Failure | None = None) -> Case[SegmentReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_segment_created, '__module__', "dex_connectors.resend.resendmock")

def create_segment_uncertain(value: SegmentReference, failure: Failure) -> Case[SegmentReference]:
    return Case.uncertain(value, failure)

setattr(create_segment_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_segment_provider_rejected(value: SegmentReference, failure: Failure | None = None) -> Case[SegmentReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_segment_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_segment_defect(value: SegmentReference, failure: Failure | None = None) -> Case[SegmentReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_segment_defect, '__module__', "dex_connectors.resend.resendmock")

def create_segment_retry(failure: Failure, after_seconds: float = 0) -> Case[SegmentReference]:
    return Case.retry(failure, after_seconds)

setattr(create_segment_retry, '__module__', "dex_connectors.resend.resendmock")

def create_segment_default() -> Case[SegmentReference]:
    return Case.branch_result(CREATED, SegmentReference(id='segment-1'))

setattr(create_segment_default, '__module__', "dex_connectors.resend.resendmock")

def create_topic_created(value: TopicReference, failure: Failure | None = None) -> Case[TopicReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_topic_created, '__module__', "dex_connectors.resend.resendmock")

def create_topic_uncertain(value: TopicReference, failure: Failure) -> Case[TopicReference]:
    return Case.uncertain(value, failure)

setattr(create_topic_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_topic_provider_rejected(value: TopicReference, failure: Failure | None = None) -> Case[TopicReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_topic_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_topic_defect(value: TopicReference, failure: Failure | None = None) -> Case[TopicReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_topic_defect, '__module__', "dex_connectors.resend.resendmock")

def create_topic_retry(failure: Failure, after_seconds: float = 0) -> Case[TopicReference]:
    return Case.retry(failure, after_seconds)

setattr(create_topic_retry, '__module__', "dex_connectors.resend.resendmock")

def create_topic_default() -> Case[TopicReference]:
    return Case.branch_result(CREATED, TopicReference(id='topic-1'))

setattr(create_topic_default, '__module__', "dex_connectors.resend.resendmock")

def create_contact_property_created(value: ContactPropertyReference, failure: Failure | None = None) -> Case[ContactPropertyReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_contact_property_created, '__module__', "dex_connectors.resend.resendmock")

def create_contact_property_uncertain(value: ContactPropertyReference, failure: Failure) -> Case[ContactPropertyReference]:
    return Case.uncertain(value, failure)

setattr(create_contact_property_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_contact_property_provider_rejected(value: ContactPropertyReference, failure: Failure | None = None) -> Case[ContactPropertyReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_contact_property_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_contact_property_defect(value: ContactPropertyReference, failure: Failure | None = None) -> Case[ContactPropertyReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_contact_property_defect, '__module__', "dex_connectors.resend.resendmock")

def create_contact_property_retry(failure: Failure, after_seconds: float = 0) -> Case[ContactPropertyReference]:
    return Case.retry(failure, after_seconds)

setattr(create_contact_property_retry, '__module__', "dex_connectors.resend.resendmock")

def create_contact_property_default() -> Case[ContactPropertyReference]:
    return Case.branch_result(CREATED, ContactPropertyReference(id='property-1'))

setattr(create_contact_property_default, '__module__', "dex_connectors.resend.resendmock")

def create_webhook_created(value: WebhookReference, failure: Failure | None = None) -> Case[WebhookReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_webhook_created, '__module__', "dex_connectors.resend.resendmock")

def create_webhook_provider_rejected(value: WebhookReference, failure: Failure | None = None) -> Case[WebhookReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_webhook_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_webhook_defect(value: WebhookReference, failure: Failure | None = None) -> Case[WebhookReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_webhook_defect, '__module__', "dex_connectors.resend.resendmock")

def create_webhook_uncertain(value: WebhookReference, failure: Failure) -> Case[WebhookReference]:
    return Case.uncertain(value, failure)

setattr(create_webhook_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_webhook_retry(failure: Failure, after_seconds: float = 0) -> Case[WebhookReference]:
    return Case.retry(failure, after_seconds)

setattr(create_webhook_retry, '__module__', "dex_connectors.resend.resendmock")

def create_webhook_default() -> Case[WebhookReference]:
    return Case.branch_result(CREATED, WebhookReference(id='webhook-1'))

setattr(create_webhook_default, '__module__', "dex_connectors.resend.resendmock")

def create_event_created(value: EventReference, failure: Failure | None = None) -> Case[EventReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_event_created, '__module__', "dex_connectors.resend.resendmock")

def create_event_provider_rejected(value: EventReference, failure: Failure | None = None) -> Case[EventReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_event_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_event_defect(value: EventReference, failure: Failure | None = None) -> Case[EventReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_event_defect, '__module__', "dex_connectors.resend.resendmock")

def create_event_uncertain(value: EventReference, failure: Failure) -> Case[EventReference]:
    return Case.uncertain(value, failure)

setattr(create_event_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventReference]:
    return Case.retry(failure, after_seconds)

setattr(create_event_retry, '__module__', "dex_connectors.resend.resendmock")

def create_event_default() -> Case[EventReference]:
    return Case.branch_result(CREATED, EventReference(id='event-1'))

setattr(create_event_default, '__module__', "dex_connectors.resend.resendmock")

def create_broadcast_created(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_broadcast_created, '__module__', "dex_connectors.resend.resendmock")

def create_broadcast_uncertain(value: BroadcastReference, failure: Failure) -> Case[BroadcastReference]:
    return Case.uncertain(value, failure)

setattr(create_broadcast_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_broadcast_provider_rejected(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_broadcast_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_broadcast_defect(value: BroadcastReference, failure: Failure | None = None) -> Case[BroadcastReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_broadcast_defect, '__module__', "dex_connectors.resend.resendmock")

def create_broadcast_retry(failure: Failure, after_seconds: float = 0) -> Case[BroadcastReference]:
    return Case.retry(failure, after_seconds)

setattr(create_broadcast_retry, '__module__', "dex_connectors.resend.resendmock")

def create_broadcast_default() -> Case[BroadcastReference]:
    return Case.branch_result(CREATED, BroadcastReference(id='broadcast-1'))

setattr(create_broadcast_default, '__module__', "dex_connectors.resend.resendmock")

def create_template_created(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_template_created, '__module__', "dex_connectors.resend.resendmock")

def create_template_provider_rejected(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_template_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_template_defect(value: TemplateReference, failure: Failure | None = None) -> Case[TemplateReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_template_defect, '__module__', "dex_connectors.resend.resendmock")

def create_template_uncertain(value: TemplateReference, failure: Failure) -> Case[TemplateReference]:
    return Case.uncertain(value, failure)

setattr(create_template_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_template_retry(failure: Failure, after_seconds: float = 0) -> Case[TemplateReference]:
    return Case.retry(failure, after_seconds)

setattr(create_template_retry, '__module__', "dex_connectors.resend.resendmock")

def create_template_default() -> Case[TemplateReference]:
    return Case.branch_result(CREATED, TemplateReference(id='template-1'))

setattr(create_template_default, '__module__', "dex_connectors.resend.resendmock")

def create_automation_created(value: AutomationReference, failure: Failure | None = None) -> Case[AutomationReference]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_automation_created, '__module__', "dex_connectors.resend.resendmock")

def create_automation_provider_rejected(value: AutomationReference, failure: Failure | None = None) -> Case[AutomationReference]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_automation_provider_rejected, '__module__', "dex_connectors.resend.resendmock")

def create_automation_defect(value: AutomationReference, failure: Failure | None = None) -> Case[AutomationReference]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_automation_defect, '__module__', "dex_connectors.resend.resendmock")

def create_automation_uncertain(value: AutomationReference, failure: Failure) -> Case[AutomationReference]:
    return Case.uncertain(value, failure)

setattr(create_automation_uncertain, '__module__', "dex_connectors.resend.resendmock")

def create_automation_retry(failure: Failure, after_seconds: float = 0) -> Case[AutomationReference]:
    return Case.retry(failure, after_seconds)

setattr(create_automation_retry, '__module__', "dex_connectors.resend.resendmock")

def create_automation_default() -> Case[AutomationReference]:
    return Case.branch_result(CREATED, AutomationReference(id='automation-1'))

setattr(create_automation_default, '__module__', "dex_connectors.resend.resendmock")


class Mock:

    def __init__(self, connection_name: str = "resend") -> None:
        self.send_email_script: Mutation[SendEmailInput, SentEmail] = Mutation(SEND_EMAIL_DEFINITION)
        self.send_email_script.default(send_email_default())
        self.get_email_script: Query[GetEmailInput, Email] = Query(GET_EMAIL_DEFINITION)
        self.get_email_script.default(get_email_default())
        self.list_emails_script: Query[ListEmailsInput, EmailPage] = Query(LIST_EMAILS_DEFINITION)
        self.list_emails_script.default(list_emails_default())
        self.get_topic_script: Query[GetTopicInput, Topic] = Query(GET_TOPIC_DEFINITION)
        self.get_topic_script.default(get_topic_default())
        self.list_topics_script: Query[ListTopicsInput, TopicPage] = Query(LIST_TOPICS_DEFINITION)
        self.list_topics_script.default(list_topics_default())
        self.list_email_attachments_script: Query[ListEmailAttachmentsInput, EmailAttachmentPage] = Query(LIST_EMAIL_ATTACHMENTS_DEFINITION)
        self.list_email_attachments_script.default(list_email_attachments_default())
        self.get_email_attachment_script: Query[GetEmailAttachmentInput, EmailAttachment] = Query(GET_EMAIL_ATTACHMENT_DEFINITION)
        self.get_email_attachment_script.default(get_email_attachment_default())
        self.list_received_emails_script: Query[ListReceivedEmailsInput, ReceivedEmailPage] = Query(LIST_RECEIVED_EMAILS_DEFINITION)
        self.list_received_emails_script.default(list_received_emails_default())
        self.get_received_email_script: Query[GetReceivedEmailInput, ReceivedEmail] = Query(GET_RECEIVED_EMAIL_DEFINITION)
        self.get_received_email_script.default(get_received_email_default())
        self.list_received_email_attachments_script: Query[ListReceivedEmailAttachmentsInput, EmailAttachmentPage] = Query(LIST_RECEIVED_EMAIL_ATTACHMENTS_DEFINITION)
        self.list_received_email_attachments_script.default(list_received_email_attachments_default())
        self.get_received_email_attachment_script: Query[GetReceivedEmailAttachmentInput, EmailAttachment] = Query(GET_RECEIVED_EMAIL_ATTACHMENT_DEFINITION)
        self.get_received_email_attachment_script.default(get_received_email_attachment_default())
        self.get_segment_script: Query[GetSegmentInput, Segment] = Query(GET_SEGMENT_DEFINITION)
        self.get_segment_script.default(get_segment_default())
        self.list_segments_script: Query[ListSegmentsInput, SegmentPage] = Query(LIST_SEGMENTS_DEFINITION)
        self.list_segments_script.default(list_segments_default())
        self.list_segment_contacts_script: Query[ListSegmentContactsInput, ContactPage] = Query(LIST_SEGMENT_CONTACTS_DEFINITION)
        self.list_segment_contacts_script.default(list_segment_contacts_default())
        self.list_contact_segments_script: Query[ListContactSegmentsInput, SegmentPage] = Query(LIST_CONTACT_SEGMENTS_DEFINITION)
        self.list_contact_segments_script.default(list_contact_segments_default())
        self.get_contact_topics_script: Query[GetContactTopicsInput, ContactTopicPage] = Query(GET_CONTACT_TOPICS_DEFINITION)
        self.get_contact_topics_script.default(get_contact_topics_default())
        self.list_contact_imports_script: Query[ListContactImportsInput, ContactImportPage] = Query(LIST_CONTACT_IMPORTS_DEFINITION)
        self.list_contact_imports_script.default(list_contact_imports_default())
        self.get_contact_import_script: Query[GetContactImportInput, ContactImport] = Query(GET_CONTACT_IMPORT_DEFINITION)
        self.get_contact_import_script.default(get_contact_import_default())
        self.get_broadcast_script: Query[GetBroadcastInput, Broadcast] = Query(GET_BROADCAST_DEFINITION)
        self.get_broadcast_script.default(get_broadcast_default())
        self.list_broadcasts_script: Query[ListBroadcastsInput, BroadcastPage] = Query(LIST_BROADCASTS_DEFINITION)
        self.list_broadcasts_script.default(list_broadcasts_default())
        self.list_broadcast_clicked_links_script: Query[ListBroadcastClickedLinksInput, BroadcastClickedLinkPage] = Query(LIST_BROADCAST_CLICKED_LINKS_DEFINITION)
        self.list_broadcast_clicked_links_script.default(list_broadcast_clicked_links_default())
        self.get_contact_script: Query[GetContactInput, Contact] = Query(GET_CONTACT_DEFINITION)
        self.get_contact_script.default(get_contact_default())
        self.list_contacts_script: Query[ListContactsInput, ContactPage] = Query(LIST_CONTACTS_DEFINITION)
        self.list_contacts_script.default(list_contacts_default())
        self.get_domain_script: Query[GetDomainInput, Domain] = Query(GET_DOMAIN_DEFINITION)
        self.get_domain_script.default(get_domain_default())
        self.list_domains_script: Query[ListDomainsInput, DomainPage] = Query(LIST_DOMAINS_DEFINITION)
        self.list_domains_script.default(list_domains_default())
        self.list_logs_script: Query[ListLogsInput, RequestLogPage] = Query(LIST_LOGS_DEFINITION)
        self.list_logs_script.default(list_logs_default())
        self.get_log_script: Query[GetLogInput, RequestLog] = Query(GET_LOG_DEFINITION)
        self.get_log_script.default(get_log_default())
        self.get_template_script: Query[GetTemplateInput, Template] = Query(GET_TEMPLATE_DEFINITION)
        self.get_template_script.default(get_template_default())
        self.list_templates_script: Query[ListTemplatesInput, TemplatePage] = Query(LIST_TEMPLATES_DEFINITION)
        self.list_templates_script.default(list_templates_default())
        self.list_suppressions_script: Query[ListSuppressionsInput, SuppressionPage] = Query(LIST_SUPPRESSIONS_DEFINITION)
        self.list_suppressions_script.default(list_suppressions_default())
        self.get_suppression_script: Query[GetSuppressionInput, Suppression] = Query(GET_SUPPRESSION_DEFINITION)
        self.get_suppression_script.default(get_suppression_default())
        self.get_webhook_script: Query[GetWebhookInput, Webhook] = Query(GET_WEBHOOK_DEFINITION)
        self.get_webhook_script.default(get_webhook_default())
        self.list_webhooks_script: Query[ListWebhooksInput, WebhookPage] = Query(LIST_WEBHOOKS_DEFINITION)
        self.list_webhooks_script.default(list_webhooks_default())
        self.list_webhook_events_script: Query[ListWebhookEventsInput, WebhookEventPage] = Query(LIST_WEBHOOK_EVENTS_DEFINITION)
        self.list_webhook_events_script.default(list_webhook_events_default())
        self.get_webhook_event_script: Query[GetWebhookEventInput, WebhookEvent] = Query(GET_WEBHOOK_EVENT_DEFINITION)
        self.get_webhook_event_script.default(get_webhook_event_default())
        self.list_webhook_event_attempts_script: Query[ListWebhookEventAttemptsInput, WebhookEventAttemptPage] = Query(LIST_WEBHOOK_EVENT_ATTEMPTS_DEFINITION)
        self.list_webhook_event_attempts_script.default(list_webhook_event_attempts_default())
        self.get_automation_script: Query[GetAutomationInput, Automation] = Query(GET_AUTOMATION_DEFINITION)
        self.get_automation_script.default(get_automation_default())
        self.list_automations_script: Query[ListAutomationsInput, AutomationPage] = Query(LIST_AUTOMATIONS_DEFINITION)
        self.list_automations_script.default(list_automations_default())
        self.list_automation_runs_script: Query[ListAutomationRunsInput, AutomationRunPage] = Query(LIST_AUTOMATION_RUNS_DEFINITION)
        self.list_automation_runs_script.default(list_automation_runs_default())
        self.get_automation_run_script: Query[GetAutomationRunInput, AutomationRun] = Query(GET_AUTOMATION_RUN_DEFINITION)
        self.get_automation_run_script.default(get_automation_run_default())
        self.get_inbox_script: Query[GetInboxInput, Inbox] = Query(GET_INBOX_DEFINITION)
        self.get_inbox_script.default(get_inbox_default())
        self.list_inboxes_script: Query[ListInboxesInput, InboxPage] = Query(LIST_INBOXES_DEFINITION)
        self.list_inboxes_script.default(list_inboxes_default())
        self.get_inbox_agent_script: Query[GetInboxAgentInput, InboxAgentSettings] = Query(GET_INBOX_AGENT_DEFINITION)
        self.get_inbox_agent_script.default(get_inbox_agent_default())
        self.list_inbox_labels_script: Query[ListInboxLabelsInput, InboxLabelList] = Query(LIST_INBOX_LABELS_DEFINITION)
        self.list_inbox_labels_script.default(list_inbox_labels_default())
        self.get_inbox_thread_script: Query[GetInboxThreadInput, InboxThreadReference] = Query(GET_INBOX_THREAD_DEFINITION)
        self.get_inbox_thread_script.default(get_inbox_thread_default())
        self.get_domain_claim_script: Query[GetDomainClaimInput, DomainClaim] = Query(GET_DOMAIN_CLAIM_DEFINITION)
        self.get_domain_claim_script.default(get_domain_claim_default())
        self.list_inbox_threads_script: Query[ListInboxThreadsInput, InboxThreadPage] = Query(LIST_INBOX_THREADS_DEFINITION)
        self.list_inbox_threads_script.default(list_inbox_threads_default())
        self.search_inbox_threads_script: Query[SearchInboxThreadsInput, InboxThreadPage] = Query(SEARCH_INBOX_THREADS_DEFINITION)
        self.search_inbox_threads_script.default(search_inbox_threads_default())
        self.list_inbox_thread_emails_script: Query[ListInboxThreadEmailsInput, InboxThreadEmailPage] = Query(LIST_INBOX_THREAD_EMAILS_DEFINITION)
        self.list_inbox_thread_emails_script.default(list_inbox_thread_emails_default())
        self.get_inbox_thread_email_script: Query[GetInboxThreadEmailInput, InboxThreadEmail] = Query(GET_INBOX_THREAD_EMAIL_DEFINITION)
        self.get_inbox_thread_email_script.default(get_inbox_thread_email_default())
        self.list_inbox_drafts_script: Query[ListInboxDraftsInput, InboxDraftPage] = Query(LIST_INBOX_DRAFTS_DEFINITION)
        self.list_inbox_drafts_script.default(list_inbox_drafts_default())
        self.get_inbox_draft_script: Query[GetInboxDraftInput, InboxDraft] = Query(GET_INBOX_DRAFT_DEFINITION)
        self.get_inbox_draft_script.default(get_inbox_draft_default())
        self.list_broadcast_recipients_script: Query[ListBroadcastRecipientsInput, BroadcastRecipientPage] = Query(LIST_BROADCAST_RECIPIENTS_DEFINITION)
        self.list_broadcast_recipients_script.default(list_broadcast_recipients_default())
        self.get_contact_property_script: Query[GetContactPropertyInput, ContactProperty] = Query(GET_CONTACT_PROPERTY_DEFINITION)
        self.get_contact_property_script.default(get_contact_property_default())
        self.list_contact_properties_script: Query[ListContactPropertiesInput, ContactPropertyPage] = Query(LIST_CONTACT_PROPERTIES_DEFINITION)
        self.list_contact_properties_script.default(list_contact_properties_default())
        self.get_event_script: Query[GetEventInput, Event] = Query(GET_EVENT_DEFINITION)
        self.get_event_script.default(get_event_default())
        self.list_events_script: Query[ListEventsInput, EventPage] = Query(LIST_EVENTS_DEFINITION)
        self.list_events_script.default(list_events_default())
        self.get_usage_script: Query[GetUsageInput, AccountUsage] = Query(GET_USAGE_DEFINITION)
        self.get_usage_script.default(get_usage_default())
        self.get_email_metrics_script: Query[GetEmailMetricsInput, EmailMetrics] = Query(GET_EMAIL_METRICS_DEFINITION)
        self.get_email_metrics_script.default(get_email_metrics_default())
        self.delete_contact_script: Mutation[DeleteContactInput, DeletedContact] = Mutation(DELETE_CONTACT_DEFINITION)
        self.delete_contact_script.default(delete_contact_default())
        self.delete_domain_script: Mutation[DeleteDomainInput, DeletedDomain] = Mutation(DELETE_DOMAIN_DEFINITION)
        self.delete_domain_script.default(delete_domain_default())
        self.delete_topic_script: Mutation[DeleteTopicInput, DeletedTopic] = Mutation(DELETE_TOPIC_DEFINITION)
        self.delete_topic_script.default(delete_topic_default())
        self.delete_segment_script: Mutation[DeleteSegmentInput, DeletedSegment] = Mutation(DELETE_SEGMENT_DEFINITION)
        self.delete_segment_script.default(delete_segment_default())
        self.delete_contact_property_script: Mutation[DeleteContactPropertyInput, DeletedContactProperty] = Mutation(DELETE_CONTACT_PROPERTY_DEFINITION)
        self.delete_contact_property_script.default(delete_contact_property_default())
        self.delete_broadcast_script: Mutation[DeleteBroadcastInput, DeletedBroadcast] = Mutation(DELETE_BROADCAST_DEFINITION)
        self.delete_broadcast_script.default(delete_broadcast_default())
        self.delete_template_script: Mutation[DeleteTemplateInput, DeletedTemplate] = Mutation(DELETE_TEMPLATE_DEFINITION)
        self.delete_template_script.default(delete_template_default())
        self.delete_suppression_script: Mutation[DeleteSuppressionInput, DeletedSuppression] = Mutation(DELETE_SUPPRESSION_DEFINITION)
        self.delete_suppression_script.default(delete_suppression_default())
        self.delete_webhook_script: Mutation[DeleteWebhookInput, DeletedWebhook] = Mutation(DELETE_WEBHOOK_DEFINITION)
        self.delete_webhook_script.default(delete_webhook_default())
        self.delete_event_script: Mutation[DeleteEventInput, DeletedEvent] = Mutation(DELETE_EVENT_DEFINITION)
        self.delete_event_script.default(delete_event_default())
        self.delete_automation_script: Mutation[DeleteAutomationInput, DeletedAutomation] = Mutation(DELETE_AUTOMATION_DEFINITION)
        self.delete_automation_script.default(delete_automation_default())
        self.delete_inbox_script: Mutation[DeleteInboxInput, DeletedInbox] = Mutation(DELETE_INBOX_DEFINITION)
        self.delete_inbox_script.default(delete_inbox_default())
        self.delete_inbox_label_script: Mutation[DeleteInboxLabelInput, DeletedInboxLabel] = Mutation(DELETE_INBOX_LABEL_DEFINITION)
        self.delete_inbox_label_script.default(delete_inbox_label_default())
        self.delete_inbox_thread_script: Mutation[DeleteInboxThreadInput, DeletedInboxThread] = Mutation(DELETE_INBOX_THREAD_DEFINITION)
        self.delete_inbox_thread_script.default(delete_inbox_thread_default())
        self.delete_inbox_draft_script: Mutation[DeleteInboxDraftInput, DeletedInboxDraft] = Mutation(DELETE_INBOX_DRAFT_DEFINITION)
        self.delete_inbox_draft_script.default(delete_inbox_draft_default())
        self.stop_automation_script: Mutation[StopAutomationInput, AutomationStatus] = Mutation(STOP_AUTOMATION_DEFINITION)
        self.stop_automation_script.default(stop_automation_default())
        self.publish_template_script: Mutation[PublishTemplateInput, TemplateReference] = Mutation(PUBLISH_TEMPLATE_DEFINITION)
        self.publish_template_script.default(publish_template_default())
        self.cancel_broadcast_script: Mutation[CancelBroadcastInput, BroadcastReference] = Mutation(CANCEL_BROADCAST_DEFINITION)
        self.cancel_broadcast_script.default(cancel_broadcast_default())
        self.verify_domain_script: Mutation[VerifyDomainInput, DomainReference] = Mutation(VERIFY_DOMAIN_DEFINITION)
        self.verify_domain_script.default(verify_domain_default())
        self.cancel_scheduled_email_script: Mutation[CancelScheduledEmailInput, EmailReference] = Mutation(CANCEL_SCHEDULED_EMAIL_DEFINITION)
        self.cancel_scheduled_email_script.default(cancel_scheduled_email_default())
        self.verify_domain_claim_script: Mutation[VerifyDomainClaimInput, DomainClaim] = Mutation(VERIFY_DOMAIN_CLAIM_DEFINITION)
        self.verify_domain_claim_script.default(verify_domain_claim_default())
        self.add_contact_to_segment_script: Mutation[ContactSegmentInput, ContactSegmentReference] = Mutation(ADD_CONTACT_TO_SEGMENT_DEFINITION)
        self.add_contact_to_segment_script.default(add_contact_to_segment_default())
        self.remove_contact_from_segment_script: Mutation[ContactSegmentInput, RemovedContactSegment] = Mutation(REMOVE_CONTACT_FROM_SEGMENT_DEFINITION)
        self.remove_contact_from_segment_script.default(remove_contact_from_segment_default())
        self.update_contact_script: Mutation[UpdateContactInput, ContactReference] = Mutation(UPDATE_CONTACT_DEFINITION)
        self.update_contact_script.default(update_contact_default())
        self.update_domain_script: Mutation[UpdateDomainInput, DomainReference] = Mutation(UPDATE_DOMAIN_DEFINITION)
        self.update_domain_script.default(update_domain_default())
        self.update_segment_script: Mutation[UpdateSegmentInput, SegmentReference] = Mutation(UPDATE_SEGMENT_DEFINITION)
        self.update_segment_script.default(update_segment_default())
        self.update_topic_script: Mutation[UpdateTopicInput, TopicReference] = Mutation(UPDATE_TOPIC_DEFINITION)
        self.update_topic_script.default(update_topic_default())
        self.update_inbox_label_script: Mutation[UpdateInboxLabelInput, InboxLabelReference] = Mutation(UPDATE_INBOX_LABEL_DEFINITION)
        self.update_inbox_label_script.default(update_inbox_label_default())
        self.update_inbox_script: Mutation[UpdateInboxInput, InboxReference] = Mutation(UPDATE_INBOX_DEFINITION)
        self.update_inbox_script.default(update_inbox_default())
        self.update_inbox_thread_script: Mutation[UpdateInboxThreadInput, InboxThreadReference] = Mutation(UPDATE_INBOX_THREAD_DEFINITION)
        self.update_inbox_thread_script.default(update_inbox_thread_default())
        self.add_inbox_thread_labels_script: Mutation[ChangeInboxThreadLabelsInput, InboxThreadLabelList] = Mutation(ADD_INBOX_THREAD_LABELS_DEFINITION)
        self.add_inbox_thread_labels_script.default(add_inbox_thread_labels_default())
        self.set_inbox_thread_labels_script: Mutation[ChangeInboxThreadLabelsInput, InboxThreadLabelList] = Mutation(SET_INBOX_THREAD_LABELS_DEFINITION)
        self.set_inbox_thread_labels_script.default(set_inbox_thread_labels_default())
        self.remove_inbox_thread_label_script: Mutation[RemoveInboxThreadLabelInput, InboxThreadLabelList] = Mutation(REMOVE_INBOX_THREAD_LABEL_DEFINITION)
        self.remove_inbox_thread_label_script.default(remove_inbox_thread_label_default())
        self.update_inbox_agent_script: Mutation[UpdateInboxAgentInput, InboxAgentReference] = Mutation(UPDATE_INBOX_AGENT_DEFINITION)
        self.update_inbox_agent_script.default(update_inbox_agent_default())
        self.update_broadcast_script: Mutation[UpdateBroadcastInput, BroadcastReference] = Mutation(UPDATE_BROADCAST_DEFINITION)
        self.update_broadcast_script.default(update_broadcast_default())
        self.update_webhook_script: Mutation[UpdateWebhookInput, WebhookReference] = Mutation(UPDATE_WEBHOOK_DEFINITION)
        self.update_webhook_script.default(update_webhook_default())
        self.update_inbox_draft_script: Mutation[UpdateInboxDraftInput, InboxDraftReference] = Mutation(UPDATE_INBOX_DRAFT_DEFINITION)
        self.update_inbox_draft_script.default(update_inbox_draft_default())
        self.update_event_script: Mutation[UpdateEventInput, EventReference] = Mutation(UPDATE_EVENT_DEFINITION)
        self.update_event_script.default(update_event_default())
        self.update_scheduled_email_script: Mutation[UpdateScheduledEmailInput, EmailReference] = Mutation(UPDATE_SCHEDULED_EMAIL_DEFINITION)
        self.update_scheduled_email_script.default(update_scheduled_email_default())
        self.update_contact_property_script: Mutation[UpdateContactPropertyInput, ContactPropertyReference] = Mutation(UPDATE_CONTACT_PROPERTY_DEFINITION)
        self.update_contact_property_script.default(update_contact_property_default())
        self.update_contact_topics_script: Mutation[UpdateContactTopicsInput, UpdatedContactTopics] = Mutation(UPDATE_CONTACT_TOPICS_DEFINITION)
        self.update_contact_topics_script.default(update_contact_topics_default())
        self.send_batch_emails_script: Mutation[SendBatchEmailsInput, SentEmailPage] = Mutation(SEND_BATCH_EMAILS_DEFINITION)
        self.send_batch_emails_script.default(send_batch_emails_default())
        self.update_template_script: Mutation[UpdateTemplateInput, TemplateReference] = Mutation(UPDATE_TEMPLATE_DEFINITION)
        self.update_template_script.default(update_template_default())
        self.update_automation_script: Mutation[UpdateAutomationInput, AutomationReference] = Mutation(UPDATE_AUTOMATION_DEFINITION)
        self.update_automation_script.default(update_automation_default())
        self.batch_remove_suppressions_script: Mutation[BatchRemoveSuppressionsInput, RemovedSuppressionBatch] = Mutation(BATCH_REMOVE_SUPPRESSIONS_DEFINITION)
        self.batch_remove_suppressions_script.default(batch_remove_suppressions_default())
        self.reply_inbox_thread_email_script: Mutation[ReplyInboxThreadEmailInput, SentInboxThreadEmail] = Mutation(REPLY_INBOX_THREAD_EMAIL_DEFINITION)
        self.reply_inbox_thread_email_script.default(reply_inbox_thread_email_default())
        self.forward_inbox_thread_email_script: Mutation[ForwardInboxThreadEmailInput, SentInboxThreadEmail] = Mutation(FORWARD_INBOX_THREAD_EMAIL_DEFINITION)
        self.forward_inbox_thread_email_script.default(forward_inbox_thread_email_default())
        self.create_inbox_draft_script: Mutation[CreateInboxDraftInput, InboxDraftReference] = Mutation(CREATE_INBOX_DRAFT_DEFINITION)
        self.create_inbox_draft_script.default(create_inbox_draft_default())
        self.send_inbox_draft_script: Mutation[SendInboxDraftInput, SentInboxDraft] = Mutation(SEND_INBOX_DRAFT_DEFINITION)
        self.send_inbox_draft_script.default(send_inbox_draft_default())
        self.duplicate_automation_script: Mutation[DuplicateAutomationInput, AutomationReference] = Mutation(DUPLICATE_AUTOMATION_DEFINITION)
        self.duplicate_automation_script.default(duplicate_automation_default())
        self.duplicate_broadcast_script: Mutation[DuplicateBroadcastInput, BroadcastReference] = Mutation(DUPLICATE_BROADCAST_DEFINITION)
        self.duplicate_broadcast_script.default(duplicate_broadcast_default())
        self.duplicate_template_script: Mutation[DuplicateTemplateInput, TemplateReference] = Mutation(DUPLICATE_TEMPLATE_DEFINITION)
        self.duplicate_template_script.default(duplicate_template_default())
        self.replay_webhook_event_script: Mutation[ReplayWebhookEventInput, WebhookEvent] = Mutation(REPLAY_WEBHOOK_EVENT_DEFINITION)
        self.replay_webhook_event_script.default(replay_webhook_event_default())
        self.send_event_script: Mutation[SendEventInput, EventSendReference] = Mutation(SEND_EVENT_DEFINITION)
        self.send_event_script.default(send_event_default())
        self.create_contact_script: Mutation[CreateContactInput, ContactReference] = Mutation(CREATE_CONTACT_DEFINITION)
        self.create_contact_script.default(create_contact_default())
        self.create_inbox_script: Mutation[CreateInboxInput, InboxReference] = Mutation(CREATE_INBOX_DEFINITION)
        self.create_inbox_script.default(create_inbox_default())
        self.create_suppression_script: Mutation[CreateSuppressionInput, SuppressionReference] = Mutation(CREATE_SUPPRESSION_DEFINITION)
        self.create_suppression_script.default(create_suppression_default())
        self.batch_add_suppressions_script: Mutation[BatchAddSuppressionsInput, SuppressionBatch] = Mutation(BATCH_ADD_SUPPRESSIONS_DEFINITION)
        self.batch_add_suppressions_script.default(batch_add_suppressions_default())
        self.send_broadcast_script: Mutation[SendBroadcastInput, BroadcastReference] = Mutation(SEND_BROADCAST_DEFINITION)
        self.send_broadcast_script.default(send_broadcast_default())
        self.create_domain_script: Mutation[CreateDomainInput, DomainReference] = Mutation(CREATE_DOMAIN_DEFINITION)
        self.create_domain_script.default(create_domain_default())
        self.create_domain_claim_script: Mutation[CreateDomainClaimInput, DomainClaim] = Mutation(CREATE_DOMAIN_CLAIM_DEFINITION)
        self.create_domain_claim_script.default(create_domain_claim_default())
        self.create_inbox_label_script: Mutation[CreateInboxLabelInput, InboxLabelReference] = Mutation(CREATE_INBOX_LABEL_DEFINITION)
        self.create_inbox_label_script.default(create_inbox_label_default())
        self.create_segment_script: Mutation[CreateSegmentInput, SegmentReference] = Mutation(CREATE_SEGMENT_DEFINITION)
        self.create_segment_script.default(create_segment_default())
        self.create_topic_script: Mutation[CreateTopicInput, TopicReference] = Mutation(CREATE_TOPIC_DEFINITION)
        self.create_topic_script.default(create_topic_default())
        self.create_contact_property_script: Mutation[CreateContactPropertyInput, ContactPropertyReference] = Mutation(CREATE_CONTACT_PROPERTY_DEFINITION)
        self.create_contact_property_script.default(create_contact_property_default())
        self.create_webhook_script: Mutation[CreateWebhookInput, WebhookReference] = Mutation(CREATE_WEBHOOK_DEFINITION)
        self.create_webhook_script.default(create_webhook_default())
        self.create_event_script: Mutation[CreateEventInput, EventReference] = Mutation(CREATE_EVENT_DEFINITION)
        self.create_event_script.default(create_event_default())
        self.create_broadcast_script: Mutation[CreateBroadcastInput, BroadcastReference] = Mutation(CREATE_BROADCAST_DEFINITION)
        self.create_broadcast_script.default(create_broadcast_default())
        self.create_template_script: Mutation[CreateTemplateInput, TemplateReference] = Mutation(CREATE_TEMPLATE_DEFINITION)
        self.create_template_script.default(create_template_default())
        self.create_automation_script: Mutation[CreateAutomationInput, AutomationReference] = Mutation(CREATE_AUTOMATION_DEFINITION)
        self.create_automation_script.default(create_automation_default())
        self._connection = new_connection_with_operations(
            send_email=self.send_email_script,
            get_email=self.get_email_script,
            list_emails=self.list_emails_script,
            get_topic=self.get_topic_script,
            list_topics=self.list_topics_script,
            list_email_attachments=self.list_email_attachments_script,
            get_email_attachment=self.get_email_attachment_script,
            list_received_emails=self.list_received_emails_script,
            get_received_email=self.get_received_email_script,
            list_received_email_attachments=self.list_received_email_attachments_script,
            get_received_email_attachment=self.get_received_email_attachment_script,
            get_segment=self.get_segment_script,
            list_segments=self.list_segments_script,
            list_segment_contacts=self.list_segment_contacts_script,
            list_contact_segments=self.list_contact_segments_script,
            get_contact_topics=self.get_contact_topics_script,
            list_contact_imports=self.list_contact_imports_script,
            get_contact_import=self.get_contact_import_script,
            get_broadcast=self.get_broadcast_script,
            list_broadcasts=self.list_broadcasts_script,
            list_broadcast_clicked_links=self.list_broadcast_clicked_links_script,
            get_contact=self.get_contact_script,
            list_contacts=self.list_contacts_script,
            get_domain=self.get_domain_script,
            list_domains=self.list_domains_script,
            list_logs=self.list_logs_script,
            get_log=self.get_log_script,
            get_template=self.get_template_script,
            list_templates=self.list_templates_script,
            list_suppressions=self.list_suppressions_script,
            get_suppression=self.get_suppression_script,
            get_webhook=self.get_webhook_script,
            list_webhooks=self.list_webhooks_script,
            list_webhook_events=self.list_webhook_events_script,
            get_webhook_event=self.get_webhook_event_script,
            list_webhook_event_attempts=self.list_webhook_event_attempts_script,
            get_automation=self.get_automation_script,
            list_automations=self.list_automations_script,
            list_automation_runs=self.list_automation_runs_script,
            get_automation_run=self.get_automation_run_script,
            get_inbox=self.get_inbox_script,
            list_inboxes=self.list_inboxes_script,
            get_inbox_agent=self.get_inbox_agent_script,
            list_inbox_labels=self.list_inbox_labels_script,
            get_inbox_thread=self.get_inbox_thread_script,
            get_domain_claim=self.get_domain_claim_script,
            list_inbox_threads=self.list_inbox_threads_script,
            search_inbox_threads=self.search_inbox_threads_script,
            list_inbox_thread_emails=self.list_inbox_thread_emails_script,
            get_inbox_thread_email=self.get_inbox_thread_email_script,
            list_inbox_drafts=self.list_inbox_drafts_script,
            get_inbox_draft=self.get_inbox_draft_script,
            list_broadcast_recipients=self.list_broadcast_recipients_script,
            get_contact_property=self.get_contact_property_script,
            list_contact_properties=self.list_contact_properties_script,
            get_event=self.get_event_script,
            list_events=self.list_events_script,
            get_usage=self.get_usage_script,
            get_email_metrics=self.get_email_metrics_script,
            delete_contact=self.delete_contact_script,
            delete_domain=self.delete_domain_script,
            delete_topic=self.delete_topic_script,
            delete_segment=self.delete_segment_script,
            delete_contact_property=self.delete_contact_property_script,
            delete_broadcast=self.delete_broadcast_script,
            delete_template=self.delete_template_script,
            delete_suppression=self.delete_suppression_script,
            delete_webhook=self.delete_webhook_script,
            delete_event=self.delete_event_script,
            delete_automation=self.delete_automation_script,
            delete_inbox=self.delete_inbox_script,
            delete_inbox_label=self.delete_inbox_label_script,
            delete_inbox_thread=self.delete_inbox_thread_script,
            delete_inbox_draft=self.delete_inbox_draft_script,
            stop_automation=self.stop_automation_script,
            publish_template=self.publish_template_script,
            cancel_broadcast=self.cancel_broadcast_script,
            verify_domain=self.verify_domain_script,
            cancel_scheduled_email=self.cancel_scheduled_email_script,
            verify_domain_claim=self.verify_domain_claim_script,
            add_contact_to_segment=self.add_contact_to_segment_script,
            remove_contact_from_segment=self.remove_contact_from_segment_script,
            update_contact=self.update_contact_script,
            update_domain=self.update_domain_script,
            update_segment=self.update_segment_script,
            update_topic=self.update_topic_script,
            update_inbox_label=self.update_inbox_label_script,
            update_inbox=self.update_inbox_script,
            update_inbox_thread=self.update_inbox_thread_script,
            add_inbox_thread_labels=self.add_inbox_thread_labels_script,
            set_inbox_thread_labels=self.set_inbox_thread_labels_script,
            remove_inbox_thread_label=self.remove_inbox_thread_label_script,
            update_inbox_agent=self.update_inbox_agent_script,
            update_broadcast=self.update_broadcast_script,
            update_webhook=self.update_webhook_script,
            update_inbox_draft=self.update_inbox_draft_script,
            update_event=self.update_event_script,
            update_scheduled_email=self.update_scheduled_email_script,
            update_contact_property=self.update_contact_property_script,
            update_contact_topics=self.update_contact_topics_script,
            send_batch_emails=self.send_batch_emails_script,
            update_template=self.update_template_script,
            update_automation=self.update_automation_script,
            batch_remove_suppressions=self.batch_remove_suppressions_script,
            reply_inbox_thread_email=self.reply_inbox_thread_email_script,
            forward_inbox_thread_email=self.forward_inbox_thread_email_script,
            create_inbox_draft=self.create_inbox_draft_script,
            send_inbox_draft=self.send_inbox_draft_script,
            duplicate_automation=self.duplicate_automation_script,
            duplicate_broadcast=self.duplicate_broadcast_script,
            duplicate_template=self.duplicate_template_script,
            replay_webhook_event=self.replay_webhook_event_script,
            send_event=self.send_event_script,
            create_contact=self.create_contact_script,
            create_inbox=self.create_inbox_script,
            create_suppression=self.create_suppression_script,
            batch_add_suppressions=self.batch_add_suppressions_script,
            send_broadcast=self.send_broadcast_script,
            create_domain=self.create_domain_script,
            create_domain_claim=self.create_domain_claim_script,
            create_inbox_label=self.create_inbox_label_script,
            create_segment=self.create_segment_script,
            create_topic=self.create_topic_script,
            create_contact_property=self.create_contact_property_script,
            create_webhook=self.create_webhook_script,
            create_event=self.create_event_script,
            create_broadcast=self.create_broadcast_script,
            create_template=self.create_template_script,
            create_automation=self.create_automation_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.resend.resendmock")

__all__ = [
    "Mock",
    "send_email_sent",
    "send_email_provider_rejected",
    "send_email_invalid_response",
    "send_email_defect",
    "send_email_retry",
    "send_email_default",
    "get_email_found",
    "get_email_not_found",
    "get_email_provider_rejected",
    "get_email_invalid_response",
    "get_email_defect",
    "get_email_retry",
    "get_email_default",
    "list_emails_listed",
    "list_emails_provider_rejected",
    "list_emails_invalid_response",
    "list_emails_defect",
    "list_emails_retry",
    "list_emails_default",
    "get_topic_found",
    "get_topic_not_found",
    "get_topic_provider_rejected",
    "get_topic_invalid_response",
    "get_topic_defect",
    "get_topic_retry",
    "get_topic_default",
    "list_topics_listed",
    "list_topics_provider_rejected",
    "list_topics_invalid_response",
    "list_topics_defect",
    "list_topics_retry",
    "list_topics_default",
    "list_email_attachments_listed",
    "list_email_attachments_provider_rejected",
    "list_email_attachments_invalid_response",
    "list_email_attachments_defect",
    "list_email_attachments_retry",
    "list_email_attachments_default",
    "get_email_attachment_found",
    "get_email_attachment_not_found",
    "get_email_attachment_provider_rejected",
    "get_email_attachment_invalid_response",
    "get_email_attachment_defect",
    "get_email_attachment_retry",
    "get_email_attachment_default",
    "list_received_emails_listed",
    "list_received_emails_provider_rejected",
    "list_received_emails_invalid_response",
    "list_received_emails_defect",
    "list_received_emails_retry",
    "list_received_emails_default",
    "get_received_email_found",
    "get_received_email_not_found",
    "get_received_email_provider_rejected",
    "get_received_email_invalid_response",
    "get_received_email_defect",
    "get_received_email_retry",
    "get_received_email_default",
    "list_received_email_attachments_listed",
    "list_received_email_attachments_provider_rejected",
    "list_received_email_attachments_invalid_response",
    "list_received_email_attachments_defect",
    "list_received_email_attachments_retry",
    "list_received_email_attachments_default",
    "get_received_email_attachment_found",
    "get_received_email_attachment_not_found",
    "get_received_email_attachment_provider_rejected",
    "get_received_email_attachment_invalid_response",
    "get_received_email_attachment_defect",
    "get_received_email_attachment_retry",
    "get_received_email_attachment_default",
    "get_segment_found",
    "get_segment_not_found",
    "get_segment_provider_rejected",
    "get_segment_invalid_response",
    "get_segment_defect",
    "get_segment_retry",
    "get_segment_default",
    "list_segments_listed",
    "list_segments_provider_rejected",
    "list_segments_invalid_response",
    "list_segments_defect",
    "list_segments_retry",
    "list_segments_default",
    "list_segment_contacts_listed",
    "list_segment_contacts_provider_rejected",
    "list_segment_contacts_invalid_response",
    "list_segment_contacts_defect",
    "list_segment_contacts_retry",
    "list_segment_contacts_default",
    "list_contact_segments_listed",
    "list_contact_segments_provider_rejected",
    "list_contact_segments_invalid_response",
    "list_contact_segments_defect",
    "list_contact_segments_retry",
    "list_contact_segments_default",
    "get_contact_topics_found",
    "get_contact_topics_not_found",
    "get_contact_topics_provider_rejected",
    "get_contact_topics_invalid_response",
    "get_contact_topics_defect",
    "get_contact_topics_retry",
    "get_contact_topics_default",
    "list_contact_imports_listed",
    "list_contact_imports_provider_rejected",
    "list_contact_imports_invalid_response",
    "list_contact_imports_defect",
    "list_contact_imports_retry",
    "list_contact_imports_default",
    "get_contact_import_found",
    "get_contact_import_not_found",
    "get_contact_import_provider_rejected",
    "get_contact_import_invalid_response",
    "get_contact_import_defect",
    "get_contact_import_retry",
    "get_contact_import_default",
    "get_broadcast_found",
    "get_broadcast_not_found",
    "get_broadcast_provider_rejected",
    "get_broadcast_invalid_response",
    "get_broadcast_defect",
    "get_broadcast_retry",
    "get_broadcast_default",
    "list_broadcasts_listed",
    "list_broadcasts_provider_rejected",
    "list_broadcasts_invalid_response",
    "list_broadcasts_defect",
    "list_broadcasts_retry",
    "list_broadcasts_default",
    "list_broadcast_clicked_links_listed",
    "list_broadcast_clicked_links_provider_rejected",
    "list_broadcast_clicked_links_invalid_response",
    "list_broadcast_clicked_links_defect",
    "list_broadcast_clicked_links_retry",
    "list_broadcast_clicked_links_default",
    "get_contact_found",
    "get_contact_not_found",
    "get_contact_provider_rejected",
    "get_contact_invalid_response",
    "get_contact_defect",
    "get_contact_retry",
    "get_contact_default",
    "list_contacts_listed",
    "list_contacts_provider_rejected",
    "list_contacts_invalid_response",
    "list_contacts_defect",
    "list_contacts_retry",
    "list_contacts_default",
    "get_domain_found",
    "get_domain_not_found",
    "get_domain_provider_rejected",
    "get_domain_invalid_response",
    "get_domain_defect",
    "get_domain_retry",
    "get_domain_default",
    "list_domains_listed",
    "list_domains_provider_rejected",
    "list_domains_invalid_response",
    "list_domains_defect",
    "list_domains_retry",
    "list_domains_default",
    "list_logs_listed",
    "list_logs_provider_rejected",
    "list_logs_invalid_response",
    "list_logs_defect",
    "list_logs_retry",
    "list_logs_default",
    "get_log_found",
    "get_log_not_found",
    "get_log_provider_rejected",
    "get_log_invalid_response",
    "get_log_defect",
    "get_log_retry",
    "get_log_default",
    "get_template_found",
    "get_template_not_found",
    "get_template_provider_rejected",
    "get_template_invalid_response",
    "get_template_defect",
    "get_template_retry",
    "get_template_default",
    "list_templates_listed",
    "list_templates_provider_rejected",
    "list_templates_invalid_response",
    "list_templates_defect",
    "list_templates_retry",
    "list_templates_default",
    "list_suppressions_listed",
    "list_suppressions_provider_rejected",
    "list_suppressions_invalid_response",
    "list_suppressions_defect",
    "list_suppressions_retry",
    "list_suppressions_default",
    "get_suppression_found",
    "get_suppression_not_found",
    "get_suppression_provider_rejected",
    "get_suppression_invalid_response",
    "get_suppression_defect",
    "get_suppression_retry",
    "get_suppression_default",
    "get_webhook_found",
    "get_webhook_not_found",
    "get_webhook_provider_rejected",
    "get_webhook_invalid_response",
    "get_webhook_defect",
    "get_webhook_retry",
    "get_webhook_default",
    "list_webhooks_listed",
    "list_webhooks_provider_rejected",
    "list_webhooks_invalid_response",
    "list_webhooks_defect",
    "list_webhooks_retry",
    "list_webhooks_default",
    "list_webhook_events_listed",
    "list_webhook_events_provider_rejected",
    "list_webhook_events_invalid_response",
    "list_webhook_events_defect",
    "list_webhook_events_retry",
    "list_webhook_events_default",
    "get_webhook_event_found",
    "get_webhook_event_not_found",
    "get_webhook_event_provider_rejected",
    "get_webhook_event_invalid_response",
    "get_webhook_event_defect",
    "get_webhook_event_retry",
    "get_webhook_event_default",
    "list_webhook_event_attempts_listed",
    "list_webhook_event_attempts_provider_rejected",
    "list_webhook_event_attempts_invalid_response",
    "list_webhook_event_attempts_defect",
    "list_webhook_event_attempts_retry",
    "list_webhook_event_attempts_default",
    "get_automation_found",
    "get_automation_not_found",
    "get_automation_provider_rejected",
    "get_automation_invalid_response",
    "get_automation_defect",
    "get_automation_retry",
    "get_automation_default",
    "list_automations_listed",
    "list_automations_provider_rejected",
    "list_automations_invalid_response",
    "list_automations_defect",
    "list_automations_retry",
    "list_automations_default",
    "list_automation_runs_listed",
    "list_automation_runs_provider_rejected",
    "list_automation_runs_invalid_response",
    "list_automation_runs_defect",
    "list_automation_runs_retry",
    "list_automation_runs_default",
    "get_automation_run_found",
    "get_automation_run_not_found",
    "get_automation_run_provider_rejected",
    "get_automation_run_invalid_response",
    "get_automation_run_defect",
    "get_automation_run_retry",
    "get_automation_run_default",
    "get_inbox_found",
    "get_inbox_not_found",
    "get_inbox_provider_rejected",
    "get_inbox_invalid_response",
    "get_inbox_defect",
    "get_inbox_retry",
    "get_inbox_default",
    "list_inboxes_listed",
    "list_inboxes_provider_rejected",
    "list_inboxes_invalid_response",
    "list_inboxes_defect",
    "list_inboxes_retry",
    "list_inboxes_default",
    "get_inbox_agent_found",
    "get_inbox_agent_not_found",
    "get_inbox_agent_provider_rejected",
    "get_inbox_agent_invalid_response",
    "get_inbox_agent_defect",
    "get_inbox_agent_retry",
    "get_inbox_agent_default",
    "list_inbox_labels_listed",
    "list_inbox_labels_not_found",
    "list_inbox_labels_provider_rejected",
    "list_inbox_labels_invalid_response",
    "list_inbox_labels_defect",
    "list_inbox_labels_retry",
    "list_inbox_labels_default",
    "get_inbox_thread_found",
    "get_inbox_thread_not_found",
    "get_inbox_thread_provider_rejected",
    "get_inbox_thread_invalid_response",
    "get_inbox_thread_defect",
    "get_inbox_thread_retry",
    "get_inbox_thread_default",
    "get_domain_claim_found",
    "get_domain_claim_not_found",
    "get_domain_claim_provider_rejected",
    "get_domain_claim_invalid_response",
    "get_domain_claim_defect",
    "get_domain_claim_retry",
    "get_domain_claim_default",
    "list_inbox_threads_listed",
    "list_inbox_threads_not_found",
    "list_inbox_threads_provider_rejected",
    "list_inbox_threads_invalid_response",
    "list_inbox_threads_defect",
    "list_inbox_threads_retry",
    "list_inbox_threads_default",
    "search_inbox_threads_listed",
    "search_inbox_threads_not_found",
    "search_inbox_threads_provider_rejected",
    "search_inbox_threads_invalid_response",
    "search_inbox_threads_defect",
    "search_inbox_threads_retry",
    "search_inbox_threads_default",
    "list_inbox_thread_emails_listed",
    "list_inbox_thread_emails_not_found",
    "list_inbox_thread_emails_provider_rejected",
    "list_inbox_thread_emails_invalid_response",
    "list_inbox_thread_emails_defect",
    "list_inbox_thread_emails_retry",
    "list_inbox_thread_emails_default",
    "get_inbox_thread_email_found",
    "get_inbox_thread_email_not_found",
    "get_inbox_thread_email_provider_rejected",
    "get_inbox_thread_email_invalid_response",
    "get_inbox_thread_email_defect",
    "get_inbox_thread_email_retry",
    "get_inbox_thread_email_default",
    "list_inbox_drafts_listed",
    "list_inbox_drafts_not_found",
    "list_inbox_drafts_provider_rejected",
    "list_inbox_drafts_invalid_response",
    "list_inbox_drafts_defect",
    "list_inbox_drafts_retry",
    "list_inbox_drafts_default",
    "get_inbox_draft_found",
    "get_inbox_draft_not_found",
    "get_inbox_draft_provider_rejected",
    "get_inbox_draft_invalid_response",
    "get_inbox_draft_defect",
    "get_inbox_draft_retry",
    "get_inbox_draft_default",
    "list_broadcast_recipients_listed",
    "list_broadcast_recipients_provider_rejected",
    "list_broadcast_recipients_invalid_response",
    "list_broadcast_recipients_defect",
    "list_broadcast_recipients_retry",
    "list_broadcast_recipients_default",
    "get_contact_property_found",
    "get_contact_property_not_found",
    "get_contact_property_provider_rejected",
    "get_contact_property_invalid_response",
    "get_contact_property_defect",
    "get_contact_property_retry",
    "get_contact_property_default",
    "list_contact_properties_listed",
    "list_contact_properties_provider_rejected",
    "list_contact_properties_invalid_response",
    "list_contact_properties_defect",
    "list_contact_properties_retry",
    "list_contact_properties_default",
    "get_event_found",
    "get_event_not_found",
    "get_event_provider_rejected",
    "get_event_invalid_response",
    "get_event_defect",
    "get_event_retry",
    "get_event_default",
    "list_events_listed",
    "list_events_provider_rejected",
    "list_events_invalid_response",
    "list_events_defect",
    "list_events_retry",
    "list_events_default",
    "get_usage_found",
    "get_usage_provider_rejected",
    "get_usage_invalid_response",
    "get_usage_defect",
    "get_usage_retry",
    "get_usage_default",
    "get_email_metrics_found",
    "get_email_metrics_provider_rejected",
    "get_email_metrics_invalid_response",
    "get_email_metrics_defect",
    "get_email_metrics_retry",
    "get_email_metrics_default",
    "delete_contact_deleted",
    "delete_contact_not_found",
    "delete_contact_provider_rejected",
    "delete_contact_invalid_response",
    "delete_contact_defect",
    "delete_contact_retry",
    "delete_contact_default",
    "delete_domain_deleted",
    "delete_domain_not_found",
    "delete_domain_provider_rejected",
    "delete_domain_invalid_response",
    "delete_domain_defect",
    "delete_domain_retry",
    "delete_domain_default",
    "delete_topic_deleted",
    "delete_topic_not_found",
    "delete_topic_provider_rejected",
    "delete_topic_invalid_response",
    "delete_topic_defect",
    "delete_topic_retry",
    "delete_topic_default",
    "delete_segment_deleted",
    "delete_segment_not_found",
    "delete_segment_provider_rejected",
    "delete_segment_invalid_response",
    "delete_segment_defect",
    "delete_segment_retry",
    "delete_segment_default",
    "delete_contact_property_deleted",
    "delete_contact_property_not_found",
    "delete_contact_property_provider_rejected",
    "delete_contact_property_invalid_response",
    "delete_contact_property_defect",
    "delete_contact_property_retry",
    "delete_contact_property_default",
    "delete_broadcast_deleted",
    "delete_broadcast_not_found",
    "delete_broadcast_provider_rejected",
    "delete_broadcast_invalid_response",
    "delete_broadcast_defect",
    "delete_broadcast_retry",
    "delete_broadcast_default",
    "delete_template_deleted",
    "delete_template_not_found",
    "delete_template_provider_rejected",
    "delete_template_invalid_response",
    "delete_template_defect",
    "delete_template_retry",
    "delete_template_default",
    "delete_suppression_deleted",
    "delete_suppression_not_found",
    "delete_suppression_provider_rejected",
    "delete_suppression_invalid_response",
    "delete_suppression_defect",
    "delete_suppression_retry",
    "delete_suppression_default",
    "delete_webhook_deleted",
    "delete_webhook_not_found",
    "delete_webhook_provider_rejected",
    "delete_webhook_invalid_response",
    "delete_webhook_defect",
    "delete_webhook_retry",
    "delete_webhook_default",
    "delete_event_deleted",
    "delete_event_not_found",
    "delete_event_provider_rejected",
    "delete_event_invalid_response",
    "delete_event_defect",
    "delete_event_retry",
    "delete_event_default",
    "delete_automation_deleted",
    "delete_automation_not_found",
    "delete_automation_provider_rejected",
    "delete_automation_invalid_response",
    "delete_automation_defect",
    "delete_automation_retry",
    "delete_automation_default",
    "delete_inbox_deleted",
    "delete_inbox_not_found",
    "delete_inbox_provider_rejected",
    "delete_inbox_invalid_response",
    "delete_inbox_defect",
    "delete_inbox_retry",
    "delete_inbox_default",
    "delete_inbox_label_deleted",
    "delete_inbox_label_not_found",
    "delete_inbox_label_provider_rejected",
    "delete_inbox_label_invalid_response",
    "delete_inbox_label_defect",
    "delete_inbox_label_retry",
    "delete_inbox_label_default",
    "delete_inbox_thread_deleted",
    "delete_inbox_thread_not_found",
    "delete_inbox_thread_provider_rejected",
    "delete_inbox_thread_invalid_response",
    "delete_inbox_thread_defect",
    "delete_inbox_thread_retry",
    "delete_inbox_thread_default",
    "delete_inbox_draft_deleted",
    "delete_inbox_draft_not_found",
    "delete_inbox_draft_provider_rejected",
    "delete_inbox_draft_invalid_response",
    "delete_inbox_draft_defect",
    "delete_inbox_draft_retry",
    "delete_inbox_draft_default",
    "stop_automation_stopped",
    "stop_automation_not_found",
    "stop_automation_provider_rejected",
    "stop_automation_invalid_response",
    "stop_automation_defect",
    "stop_automation_retry",
    "stop_automation_default",
    "publish_template_published",
    "publish_template_not_found",
    "publish_template_provider_rejected",
    "publish_template_invalid_response",
    "publish_template_defect",
    "publish_template_retry",
    "publish_template_default",
    "cancel_broadcast_cancelled",
    "cancel_broadcast_not_found",
    "cancel_broadcast_provider_rejected",
    "cancel_broadcast_invalid_response",
    "cancel_broadcast_defect",
    "cancel_broadcast_retry",
    "cancel_broadcast_default",
    "verify_domain_verification_started",
    "verify_domain_not_found",
    "verify_domain_provider_rejected",
    "verify_domain_invalid_response",
    "verify_domain_defect",
    "verify_domain_retry",
    "verify_domain_default",
    "cancel_scheduled_email_cancelled",
    "cancel_scheduled_email_not_found",
    "cancel_scheduled_email_provider_rejected",
    "cancel_scheduled_email_invalid_response",
    "cancel_scheduled_email_defect",
    "cancel_scheduled_email_retry",
    "cancel_scheduled_email_default",
    "verify_domain_claim_verification_started",
    "verify_domain_claim_not_found",
    "verify_domain_claim_provider_rejected",
    "verify_domain_claim_invalid_response",
    "verify_domain_claim_defect",
    "verify_domain_claim_retry",
    "verify_domain_claim_default",
    "add_contact_to_segment_added",
    "add_contact_to_segment_not_found",
    "add_contact_to_segment_provider_rejected",
    "add_contact_to_segment_invalid_response",
    "add_contact_to_segment_defect",
    "add_contact_to_segment_retry",
    "add_contact_to_segment_default",
    "remove_contact_from_segment_removed",
    "remove_contact_from_segment_not_found",
    "remove_contact_from_segment_provider_rejected",
    "remove_contact_from_segment_invalid_response",
    "remove_contact_from_segment_defect",
    "remove_contact_from_segment_retry",
    "remove_contact_from_segment_default",
    "update_contact_updated",
    "update_contact_not_found",
    "update_contact_provider_rejected",
    "update_contact_invalid_response",
    "update_contact_defect",
    "update_contact_retry",
    "update_contact_default",
    "update_domain_updated",
    "update_domain_not_found",
    "update_domain_provider_rejected",
    "update_domain_invalid_response",
    "update_domain_defect",
    "update_domain_retry",
    "update_domain_default",
    "update_segment_updated",
    "update_segment_not_found",
    "update_segment_provider_rejected",
    "update_segment_invalid_response",
    "update_segment_defect",
    "update_segment_retry",
    "update_segment_default",
    "update_topic_updated",
    "update_topic_not_found",
    "update_topic_provider_rejected",
    "update_topic_invalid_response",
    "update_topic_defect",
    "update_topic_retry",
    "update_topic_default",
    "update_inbox_label_updated",
    "update_inbox_label_not_found",
    "update_inbox_label_provider_rejected",
    "update_inbox_label_invalid_response",
    "update_inbox_label_defect",
    "update_inbox_label_retry",
    "update_inbox_label_default",
    "update_inbox_updated",
    "update_inbox_not_found",
    "update_inbox_provider_rejected",
    "update_inbox_invalid_response",
    "update_inbox_defect",
    "update_inbox_retry",
    "update_inbox_default",
    "update_inbox_thread_updated",
    "update_inbox_thread_not_found",
    "update_inbox_thread_provider_rejected",
    "update_inbox_thread_invalid_response",
    "update_inbox_thread_defect",
    "update_inbox_thread_retry",
    "update_inbox_thread_default",
    "add_inbox_thread_labels_updated",
    "add_inbox_thread_labels_not_found",
    "add_inbox_thread_labels_provider_rejected",
    "add_inbox_thread_labels_invalid_response",
    "add_inbox_thread_labels_defect",
    "add_inbox_thread_labels_retry",
    "add_inbox_thread_labels_default",
    "set_inbox_thread_labels_updated",
    "set_inbox_thread_labels_not_found",
    "set_inbox_thread_labels_provider_rejected",
    "set_inbox_thread_labels_invalid_response",
    "set_inbox_thread_labels_defect",
    "set_inbox_thread_labels_retry",
    "set_inbox_thread_labels_default",
    "remove_inbox_thread_label_updated",
    "remove_inbox_thread_label_not_found",
    "remove_inbox_thread_label_provider_rejected",
    "remove_inbox_thread_label_invalid_response",
    "remove_inbox_thread_label_defect",
    "remove_inbox_thread_label_retry",
    "remove_inbox_thread_label_default",
    "update_inbox_agent_updated",
    "update_inbox_agent_not_found",
    "update_inbox_agent_provider_rejected",
    "update_inbox_agent_invalid_response",
    "update_inbox_agent_defect",
    "update_inbox_agent_retry",
    "update_inbox_agent_default",
    "update_broadcast_updated",
    "update_broadcast_not_found",
    "update_broadcast_provider_rejected",
    "update_broadcast_invalid_response",
    "update_broadcast_defect",
    "update_broadcast_retry",
    "update_broadcast_default",
    "update_webhook_updated",
    "update_webhook_not_found",
    "update_webhook_provider_rejected",
    "update_webhook_invalid_response",
    "update_webhook_defect",
    "update_webhook_retry",
    "update_webhook_default",
    "update_inbox_draft_updated",
    "update_inbox_draft_not_found",
    "update_inbox_draft_provider_rejected",
    "update_inbox_draft_invalid_response",
    "update_inbox_draft_defect",
    "update_inbox_draft_retry",
    "update_inbox_draft_default",
    "update_event_updated",
    "update_event_not_found",
    "update_event_provider_rejected",
    "update_event_invalid_response",
    "update_event_defect",
    "update_event_retry",
    "update_event_default",
    "update_scheduled_email_updated",
    "update_scheduled_email_not_found",
    "update_scheduled_email_provider_rejected",
    "update_scheduled_email_invalid_response",
    "update_scheduled_email_defect",
    "update_scheduled_email_retry",
    "update_scheduled_email_default",
    "update_contact_property_updated",
    "update_contact_property_not_found",
    "update_contact_property_provider_rejected",
    "update_contact_property_invalid_response",
    "update_contact_property_defect",
    "update_contact_property_retry",
    "update_contact_property_default",
    "update_contact_topics_updated",
    "update_contact_topics_not_found",
    "update_contact_topics_provider_rejected",
    "update_contact_topics_invalid_response",
    "update_contact_topics_defect",
    "update_contact_topics_retry",
    "update_contact_topics_default",
    "send_batch_emails_sent",
    "send_batch_emails_provider_rejected",
    "send_batch_emails_invalid_response",
    "send_batch_emails_defect",
    "send_batch_emails_retry",
    "send_batch_emails_default",
    "update_template_updated",
    "update_template_not_found",
    "update_template_provider_rejected",
    "update_template_invalid_response",
    "update_template_defect",
    "update_template_retry",
    "update_template_default",
    "update_automation_updated",
    "update_automation_not_found",
    "update_automation_provider_rejected",
    "update_automation_invalid_response",
    "update_automation_defect",
    "update_automation_retry",
    "update_automation_default",
    "batch_remove_suppressions_removed",
    "batch_remove_suppressions_provider_rejected",
    "batch_remove_suppressions_invalid_response",
    "batch_remove_suppressions_defect",
    "batch_remove_suppressions_retry",
    "batch_remove_suppressions_default",
    "reply_inbox_thread_email_sent",
    "reply_inbox_thread_email_not_found",
    "reply_inbox_thread_email_provider_rejected",
    "reply_inbox_thread_email_invalid_response",
    "reply_inbox_thread_email_defect",
    "reply_inbox_thread_email_retry",
    "reply_inbox_thread_email_default",
    "forward_inbox_thread_email_sent",
    "forward_inbox_thread_email_not_found",
    "forward_inbox_thread_email_provider_rejected",
    "forward_inbox_thread_email_invalid_response",
    "forward_inbox_thread_email_defect",
    "forward_inbox_thread_email_retry",
    "forward_inbox_thread_email_default",
    "create_inbox_draft_created",
    "create_inbox_draft_not_found",
    "create_inbox_draft_provider_rejected",
    "create_inbox_draft_invalid_response",
    "create_inbox_draft_defect",
    "create_inbox_draft_retry",
    "create_inbox_draft_default",
    "send_inbox_draft_sent",
    "send_inbox_draft_not_found",
    "send_inbox_draft_provider_rejected",
    "send_inbox_draft_invalid_response",
    "send_inbox_draft_defect",
    "send_inbox_draft_retry",
    "send_inbox_draft_default",
    "duplicate_automation_duplicated",
    "duplicate_automation_provider_rejected",
    "duplicate_automation_defect",
    "duplicate_automation_uncertain",
    "duplicate_automation_retry",
    "duplicate_automation_default",
    "duplicate_broadcast_duplicated",
    "duplicate_broadcast_uncertain",
    "duplicate_broadcast_provider_rejected",
    "duplicate_broadcast_defect",
    "duplicate_broadcast_retry",
    "duplicate_broadcast_default",
    "duplicate_template_duplicated",
    "duplicate_template_provider_rejected",
    "duplicate_template_defect",
    "duplicate_template_uncertain",
    "duplicate_template_retry",
    "duplicate_template_default",
    "replay_webhook_event_replayed",
    "replay_webhook_event_provider_rejected",
    "replay_webhook_event_defect",
    "replay_webhook_event_uncertain",
    "replay_webhook_event_retry",
    "replay_webhook_event_default",
    "send_event_sent",
    "send_event_provider_rejected",
    "send_event_defect",
    "send_event_uncertain",
    "send_event_retry",
    "send_event_default",
    "create_contact_created",
    "create_contact_provider_rejected",
    "create_contact_defect",
    "create_contact_uncertain",
    "create_contact_retry",
    "create_contact_default",
    "create_inbox_created",
    "create_inbox_provider_rejected",
    "create_inbox_defect",
    "create_inbox_uncertain",
    "create_inbox_retry",
    "create_inbox_default",
    "create_suppression_created",
    "create_suppression_provider_rejected",
    "create_suppression_defect",
    "create_suppression_uncertain",
    "create_suppression_retry",
    "create_suppression_default",
    "batch_add_suppressions_added",
    "batch_add_suppressions_provider_rejected",
    "batch_add_suppressions_defect",
    "batch_add_suppressions_uncertain",
    "batch_add_suppressions_retry",
    "batch_add_suppressions_default",
    "send_broadcast_sent",
    "send_broadcast_not_found",
    "send_broadcast_provider_rejected",
    "send_broadcast_invalid_response",
    "send_broadcast_defect",
    "send_broadcast_uncertain",
    "send_broadcast_retry",
    "send_broadcast_default",
    "create_domain_created",
    "create_domain_provider_rejected",
    "create_domain_defect",
    "create_domain_uncertain",
    "create_domain_retry",
    "create_domain_default",
    "create_domain_claim_created",
    "create_domain_claim_provider_rejected",
    "create_domain_claim_defect",
    "create_domain_claim_uncertain",
    "create_domain_claim_retry",
    "create_domain_claim_default",
    "create_inbox_label_created",
    "create_inbox_label_provider_rejected",
    "create_inbox_label_defect",
    "create_inbox_label_uncertain",
    "create_inbox_label_retry",
    "create_inbox_label_default",
    "create_segment_created",
    "create_segment_uncertain",
    "create_segment_provider_rejected",
    "create_segment_defect",
    "create_segment_retry",
    "create_segment_default",
    "create_topic_created",
    "create_topic_uncertain",
    "create_topic_provider_rejected",
    "create_topic_defect",
    "create_topic_retry",
    "create_topic_default",
    "create_contact_property_created",
    "create_contact_property_uncertain",
    "create_contact_property_provider_rejected",
    "create_contact_property_defect",
    "create_contact_property_retry",
    "create_contact_property_default",
    "create_webhook_created",
    "create_webhook_provider_rejected",
    "create_webhook_defect",
    "create_webhook_uncertain",
    "create_webhook_retry",
    "create_webhook_default",
    "create_event_created",
    "create_event_provider_rejected",
    "create_event_defect",
    "create_event_uncertain",
    "create_event_retry",
    "create_event_default",
    "create_broadcast_created",
    "create_broadcast_uncertain",
    "create_broadcast_provider_rejected",
    "create_broadcast_defect",
    "create_broadcast_retry",
    "create_broadcast_default",
    "create_template_created",
    "create_template_provider_rejected",
    "create_template_defect",
    "create_template_uncertain",
    "create_template_retry",
    "create_template_default",
    "create_automation_created",
    "create_automation_provider_rejected",
    "create_automation_defect",
    "create_automation_uncertain",
    "create_automation_retry",
    "create_automation_default",
]
