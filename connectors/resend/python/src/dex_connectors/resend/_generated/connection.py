# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ADD_CONTACT_TO_SEGMENT_DEFINITION, ADD_INBOX_THREAD_LABELS_DEFINITION, BATCH_ADD_SUPPRESSIONS_DEFINITION, BATCH_REMOVE_SUPPRESSIONS_DEFINITION, CANCEL_BROADCAST_DEFINITION, CANCEL_SCHEDULED_EMAIL_DEFINITION, CREATE_AUTOMATION_DEFINITION, CREATE_BROADCAST_DEFINITION, CREATE_CONTACT_DEFINITION, CREATE_CONTACT_PROPERTY_DEFINITION, CREATE_DOMAIN_CLAIM_DEFINITION, CREATE_DOMAIN_DEFINITION, CREATE_EVENT_DEFINITION, CREATE_INBOX_DEFINITION, CREATE_INBOX_DRAFT_DEFINITION, CREATE_INBOX_LABEL_DEFINITION, CREATE_SEGMENT_DEFINITION, CREATE_SUPPRESSION_DEFINITION, CREATE_TEMPLATE_DEFINITION, CREATE_TOPIC_DEFINITION, CREATE_WEBHOOK_DEFINITION, DELETE_AUTOMATION_DEFINITION, DELETE_BROADCAST_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_CONTACT_PROPERTY_DEFINITION, DELETE_DOMAIN_DEFINITION, DELETE_EVENT_DEFINITION, DELETE_INBOX_DEFINITION, DELETE_INBOX_DRAFT_DEFINITION, DELETE_INBOX_LABEL_DEFINITION, DELETE_INBOX_THREAD_DEFINITION, DELETE_SEGMENT_DEFINITION, DELETE_SUPPRESSION_DEFINITION, DELETE_TEMPLATE_DEFINITION, DELETE_TOPIC_DEFINITION, DELETE_WEBHOOK_DEFINITION, DUPLICATE_AUTOMATION_DEFINITION, DUPLICATE_BROADCAST_DEFINITION, DUPLICATE_TEMPLATE_DEFINITION, FORWARD_INBOX_THREAD_EMAIL_DEFINITION, GET_AUTOMATION_DEFINITION, GET_AUTOMATION_RUN_DEFINITION, GET_BROADCAST_DEFINITION, GET_CONTACT_DEFINITION, GET_CONTACT_IMPORT_DEFINITION, GET_CONTACT_PROPERTY_DEFINITION, GET_CONTACT_TOPICS_DEFINITION, GET_DOMAIN_CLAIM_DEFINITION, GET_DOMAIN_DEFINITION, GET_EMAIL_ATTACHMENT_DEFINITION, GET_EMAIL_DEFINITION, GET_EMAIL_METRICS_DEFINITION, GET_EVENT_DEFINITION, GET_INBOX_AGENT_DEFINITION, GET_INBOX_DEFINITION, GET_INBOX_DRAFT_DEFINITION, GET_INBOX_THREAD_DEFINITION, GET_INBOX_THREAD_EMAIL_DEFINITION, GET_LOG_DEFINITION, GET_RECEIVED_EMAIL_ATTACHMENT_DEFINITION, GET_RECEIVED_EMAIL_DEFINITION, GET_SEGMENT_DEFINITION, GET_SUPPRESSION_DEFINITION, GET_TEMPLATE_DEFINITION, GET_TOPIC_DEFINITION, GET_USAGE_DEFINITION, GET_WEBHOOK_DEFINITION, GET_WEBHOOK_EVENT_DEFINITION, LIST_AUTOMATIONS_DEFINITION, LIST_AUTOMATION_RUNS_DEFINITION, LIST_BROADCASTS_DEFINITION, LIST_BROADCAST_CLICKED_LINKS_DEFINITION, LIST_BROADCAST_RECIPIENTS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_IMPORTS_DEFINITION, LIST_CONTACT_PROPERTIES_DEFINITION, LIST_CONTACT_SEGMENTS_DEFINITION, LIST_DOMAINS_DEFINITION, LIST_EMAILS_DEFINITION, LIST_EMAIL_ATTACHMENTS_DEFINITION, LIST_EVENTS_DEFINITION, LIST_INBOXES_DEFINITION, LIST_INBOX_DRAFTS_DEFINITION, LIST_INBOX_LABELS_DEFINITION, LIST_INBOX_THREADS_DEFINITION, LIST_INBOX_THREAD_EMAILS_DEFINITION, LIST_LOGS_DEFINITION, LIST_RECEIVED_EMAILS_DEFINITION, LIST_RECEIVED_EMAIL_ATTACHMENTS_DEFINITION, LIST_SEGMENTS_DEFINITION, LIST_SEGMENT_CONTACTS_DEFINITION, LIST_SUPPRESSIONS_DEFINITION, LIST_TEMPLATES_DEFINITION, LIST_TOPICS_DEFINITION, LIST_WEBHOOKS_DEFINITION, LIST_WEBHOOK_EVENTS_DEFINITION, LIST_WEBHOOK_EVENT_ATTEMPTS_DEFINITION, PUBLISH_TEMPLATE_DEFINITION, REMOVE_CONTACT_FROM_SEGMENT_DEFINITION, REMOVE_INBOX_THREAD_LABEL_DEFINITION, REPLAY_WEBHOOK_EVENT_DEFINITION, REPLY_INBOX_THREAD_EMAIL_DEFINITION, SEARCH_INBOX_THREADS_DEFINITION, SEND_BATCH_EMAILS_DEFINITION, SEND_BROADCAST_DEFINITION, SEND_EMAIL_DEFINITION, SEND_EVENT_DEFINITION, SEND_INBOX_DRAFT_DEFINITION, SET_INBOX_THREAD_LABELS_DEFINITION, STOP_AUTOMATION_DEFINITION, UPDATE_AUTOMATION_DEFINITION, UPDATE_BROADCAST_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_CONTACT_PROPERTY_DEFINITION, UPDATE_CONTACT_TOPICS_DEFINITION, UPDATE_DOMAIN_DEFINITION, UPDATE_EVENT_DEFINITION, UPDATE_INBOX_AGENT_DEFINITION, UPDATE_INBOX_DEFINITION, UPDATE_INBOX_DRAFT_DEFINITION, UPDATE_INBOX_LABEL_DEFINITION, UPDATE_INBOX_THREAD_DEFINITION, UPDATE_SCHEDULED_EMAIL_DEFINITION, UPDATE_SEGMENT_DEFINITION, UPDATE_TEMPLATE_DEFINITION, UPDATE_TOPIC_DEFINITION, UPDATE_WEBHOOK_DEFINITION, VERIFY_DOMAIN_CLAIM_DEFINITION, VERIFY_DOMAIN_DEFINITION
from ..models import AccountUsage, Automation, AutomationPage, AutomationReference, AutomationRun, AutomationRunPage, AutomationStatus, BatchAddSuppressionsInput, BatchRemoveSuppressionsInput, Broadcast, BroadcastClickedLinkPage, BroadcastPage, BroadcastRecipientPage, BroadcastReference, CancelBroadcastInput, CancelScheduledEmailInput, ChangeInboxThreadLabelsInput, Contact, ContactImport, ContactImportPage, ContactPage, ContactProperty, ContactPropertyPage, ContactPropertyReference, ContactReference, ContactSegmentInput, ContactSegmentReference, ContactTopicPage, CreateAutomationInput, CreateBroadcastInput, CreateContactInput, CreateContactPropertyInput, CreateDomainClaimInput, CreateDomainInput, CreateEventInput, CreateInboxDraftInput, CreateInboxInput, CreateInboxLabelInput, CreateSegmentInput, CreateSuppressionInput, CreateTemplateInput, CreateTopicInput, CreateWebhookInput, DeleteAutomationInput, DeleteBroadcastInput, DeleteContactInput, DeleteContactPropertyInput, DeleteDomainInput, DeleteEventInput, DeleteInboxDraftInput, DeleteInboxInput, DeleteInboxLabelInput, DeleteInboxThreadInput, DeleteSegmentInput, DeleteSuppressionInput, DeleteTemplateInput, DeleteTopicInput, DeleteWebhookInput, DeletedAutomation, DeletedBroadcast, DeletedContact, DeletedContactProperty, DeletedDomain, DeletedEvent, DeletedInbox, DeletedInboxDraft, DeletedInboxLabel, DeletedInboxThread, DeletedSegment, DeletedSuppression, DeletedTemplate, DeletedTopic, DeletedWebhook, Domain, DomainClaim, DomainPage, DomainReference, DuplicateAutomationInput, DuplicateBroadcastInput, DuplicateTemplateInput, Email, EmailAttachment, EmailAttachmentPage, EmailMetrics, EmailPage, EmailReference, Event, EventPage, EventReference, EventSendReference, ForwardInboxThreadEmailInput, GetAutomationInput, GetAutomationRunInput, GetBroadcastInput, GetContactImportInput, GetContactInput, GetContactPropertyInput, GetContactTopicsInput, GetDomainClaimInput, GetDomainInput, GetEmailAttachmentInput, GetEmailInput, GetEmailMetricsInput, GetEventInput, GetInboxAgentInput, GetInboxDraftInput, GetInboxInput, GetInboxThreadEmailInput, GetInboxThreadInput, GetLogInput, GetReceivedEmailAttachmentInput, GetReceivedEmailInput, GetSegmentInput, GetSuppressionInput, GetTemplateInput, GetTopicInput, GetUsageInput, GetWebhookEventInput, GetWebhookInput, Inbox, InboxAgentReference, InboxAgentSettings, InboxDraft, InboxDraftPage, InboxDraftReference, InboxLabelList, InboxLabelReference, InboxPage, InboxReference, InboxThreadEmail, InboxThreadEmailPage, InboxThreadLabelList, InboxThreadPage, InboxThreadReference, ListAutomationRunsInput, ListAutomationsInput, ListBroadcastClickedLinksInput, ListBroadcastRecipientsInput, ListBroadcastsInput, ListContactImportsInput, ListContactPropertiesInput, ListContactSegmentsInput, ListContactsInput, ListDomainsInput, ListEmailAttachmentsInput, ListEmailsInput, ListEventsInput, ListInboxDraftsInput, ListInboxLabelsInput, ListInboxThreadEmailsInput, ListInboxThreadsInput, ListInboxesInput, ListLogsInput, ListReceivedEmailAttachmentsInput, ListReceivedEmailsInput, ListSegmentContactsInput, ListSegmentsInput, ListSuppressionsInput, ListTemplatesInput, ListTopicsInput, ListWebhookEventAttemptsInput, ListWebhookEventsInput, ListWebhooksInput, PublishTemplateInput, ReceivedEmail, ReceivedEmailPage, RemoveInboxThreadLabelInput, RemovedContactSegment, RemovedSuppressionBatch, ReplayWebhookEventInput, ReplyInboxThreadEmailInput, RequestLog, RequestLogPage, SearchInboxThreadsInput, Segment, SegmentPage, SegmentReference, SendBatchEmailsInput, SendBroadcastInput, SendEmailInput, SendEventInput, SendInboxDraftInput, SentEmail, SentEmailPage, SentInboxDraft, SentInboxThreadEmail, StopAutomationInput, Suppression, SuppressionBatch, SuppressionPage, SuppressionReference, Template, TemplatePage, TemplateReference, Topic, TopicPage, TopicReference, UpdateAutomationInput, UpdateBroadcastInput, UpdateContactInput, UpdateContactPropertyInput, UpdateContactTopicsInput, UpdateDomainInput, UpdateEventInput, UpdateInboxAgentInput, UpdateInboxDraftInput, UpdateInboxInput, UpdateInboxLabelInput, UpdateInboxThreadInput, UpdateScheduledEmailInput, UpdateSegmentInput, UpdateTemplateInput, UpdateTopicInput, UpdateWebhookInput, UpdatedContactTopics, VerifyDomainClaimInput, VerifyDomainInput, Webhook, WebhookEvent, WebhookEventAttemptPage, WebhookEventPage, WebhookPage, WebhookReference

class Connection:

    __slots__ = ('_send_email', '_get_email', '_list_emails', '_get_topic', '_list_topics', '_list_email_attachments', '_get_email_attachment', '_list_received_emails', '_get_received_email', '_list_received_email_attachments', '_get_received_email_attachment', '_get_segment', '_list_segments', '_list_segment_contacts', '_list_contact_segments', '_get_contact_topics', '_list_contact_imports', '_get_contact_import', '_get_broadcast', '_list_broadcasts', '_list_broadcast_clicked_links', '_get_contact', '_list_contacts', '_get_domain', '_list_domains', '_list_logs', '_get_log', '_get_template', '_list_templates', '_list_suppressions', '_get_suppression', '_get_webhook', '_list_webhooks', '_list_webhook_events', '_get_webhook_event', '_list_webhook_event_attempts', '_get_automation', '_list_automations', '_list_automation_runs', '_get_automation_run', '_get_inbox', '_list_inboxes', '_get_inbox_agent', '_list_inbox_labels', '_get_inbox_thread', '_get_domain_claim', '_list_inbox_threads', '_search_inbox_threads', '_list_inbox_thread_emails', '_get_inbox_thread_email', '_list_inbox_drafts', '_get_inbox_draft', '_list_broadcast_recipients', '_get_contact_property', '_list_contact_properties', '_get_event', '_list_events', '_get_usage', '_get_email_metrics', '_delete_contact', '_delete_domain', '_delete_topic', '_delete_segment', '_delete_contact_property', '_delete_broadcast', '_delete_template', '_delete_suppression', '_delete_webhook', '_delete_event', '_delete_automation', '_delete_inbox', '_delete_inbox_label', '_delete_inbox_thread', '_delete_inbox_draft', '_stop_automation', '_publish_template', '_cancel_broadcast', '_verify_domain', '_cancel_scheduled_email', '_verify_domain_claim', '_add_contact_to_segment', '_remove_contact_from_segment', '_update_contact', '_update_domain', '_update_segment', '_update_topic', '_update_inbox_label', '_update_inbox', '_update_inbox_thread', '_add_inbox_thread_labels', '_set_inbox_thread_labels', '_remove_inbox_thread_label', '_update_inbox_agent', '_update_broadcast', '_update_webhook', '_update_inbox_draft', '_update_event', '_update_scheduled_email', '_update_contact_property', '_update_contact_topics', '_send_batch_emails', '_update_template', '_update_automation', '_batch_remove_suppressions', '_reply_inbox_thread_email', '_forward_inbox_thread_email', '_create_inbox_draft', '_send_inbox_draft', '_duplicate_automation', '_duplicate_broadcast', '_duplicate_template', '_replay_webhook_event', '_send_event', '_create_contact', '_create_inbox', '_create_suppression', '_batch_add_suppressions', '_send_broadcast', '_create_domain', '_create_domain_claim', '_create_inbox_label', '_create_segment', '_create_topic', '_create_contact_property', '_create_webhook', '_create_event', '_create_broadcast', '_create_template', '_create_automation', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        send_email: Mutation[SendEmailInput, SentEmail],
        get_email: Query[GetEmailInput, Email],
        list_emails: Query[ListEmailsInput, EmailPage],
        get_topic: Query[GetTopicInput, Topic],
        list_topics: Query[ListTopicsInput, TopicPage],
        list_email_attachments: Query[ListEmailAttachmentsInput, EmailAttachmentPage],
        get_email_attachment: Query[GetEmailAttachmentInput, EmailAttachment],
        list_received_emails: Query[ListReceivedEmailsInput, ReceivedEmailPage],
        get_received_email: Query[GetReceivedEmailInput, ReceivedEmail],
        list_received_email_attachments: Query[ListReceivedEmailAttachmentsInput, EmailAttachmentPage],
        get_received_email_attachment: Query[GetReceivedEmailAttachmentInput, EmailAttachment],
        get_segment: Query[GetSegmentInput, Segment],
        list_segments: Query[ListSegmentsInput, SegmentPage],
        list_segment_contacts: Query[ListSegmentContactsInput, ContactPage],
        list_contact_segments: Query[ListContactSegmentsInput, SegmentPage],
        get_contact_topics: Query[GetContactTopicsInput, ContactTopicPage],
        list_contact_imports: Query[ListContactImportsInput, ContactImportPage],
        get_contact_import: Query[GetContactImportInput, ContactImport],
        get_broadcast: Query[GetBroadcastInput, Broadcast],
        list_broadcasts: Query[ListBroadcastsInput, BroadcastPage],
        list_broadcast_clicked_links: Query[ListBroadcastClickedLinksInput, BroadcastClickedLinkPage],
        get_contact: Query[GetContactInput, Contact],
        list_contacts: Query[ListContactsInput, ContactPage],
        get_domain: Query[GetDomainInput, Domain],
        list_domains: Query[ListDomainsInput, DomainPage],
        list_logs: Query[ListLogsInput, RequestLogPage],
        get_log: Query[GetLogInput, RequestLog],
        get_template: Query[GetTemplateInput, Template],
        list_templates: Query[ListTemplatesInput, TemplatePage],
        list_suppressions: Query[ListSuppressionsInput, SuppressionPage],
        get_suppression: Query[GetSuppressionInput, Suppression],
        get_webhook: Query[GetWebhookInput, Webhook],
        list_webhooks: Query[ListWebhooksInput, WebhookPage],
        list_webhook_events: Query[ListWebhookEventsInput, WebhookEventPage],
        get_webhook_event: Query[GetWebhookEventInput, WebhookEvent],
        list_webhook_event_attempts: Query[ListWebhookEventAttemptsInput, WebhookEventAttemptPage],
        get_automation: Query[GetAutomationInput, Automation],
        list_automations: Query[ListAutomationsInput, AutomationPage],
        list_automation_runs: Query[ListAutomationRunsInput, AutomationRunPage],
        get_automation_run: Query[GetAutomationRunInput, AutomationRun],
        get_inbox: Query[GetInboxInput, Inbox],
        list_inboxes: Query[ListInboxesInput, InboxPage],
        get_inbox_agent: Query[GetInboxAgentInput, InboxAgentSettings],
        list_inbox_labels: Query[ListInboxLabelsInput, InboxLabelList],
        get_inbox_thread: Query[GetInboxThreadInput, InboxThreadReference],
        get_domain_claim: Query[GetDomainClaimInput, DomainClaim],
        list_inbox_threads: Query[ListInboxThreadsInput, InboxThreadPage],
        search_inbox_threads: Query[SearchInboxThreadsInput, InboxThreadPage],
        list_inbox_thread_emails: Query[ListInboxThreadEmailsInput, InboxThreadEmailPage],
        get_inbox_thread_email: Query[GetInboxThreadEmailInput, InboxThreadEmail],
        list_inbox_drafts: Query[ListInboxDraftsInput, InboxDraftPage],
        get_inbox_draft: Query[GetInboxDraftInput, InboxDraft],
        list_broadcast_recipients: Query[ListBroadcastRecipientsInput, BroadcastRecipientPage],
        get_contact_property: Query[GetContactPropertyInput, ContactProperty],
        list_contact_properties: Query[ListContactPropertiesInput, ContactPropertyPage],
        get_event: Query[GetEventInput, Event],
        list_events: Query[ListEventsInput, EventPage],
        get_usage: Query[GetUsageInput, AccountUsage],
        get_email_metrics: Query[GetEmailMetricsInput, EmailMetrics],
        delete_contact: Mutation[DeleteContactInput, DeletedContact],
        delete_domain: Mutation[DeleteDomainInput, DeletedDomain],
        delete_topic: Mutation[DeleteTopicInput, DeletedTopic],
        delete_segment: Mutation[DeleteSegmentInput, DeletedSegment],
        delete_contact_property: Mutation[DeleteContactPropertyInput, DeletedContactProperty],
        delete_broadcast: Mutation[DeleteBroadcastInput, DeletedBroadcast],
        delete_template: Mutation[DeleteTemplateInput, DeletedTemplate],
        delete_suppression: Mutation[DeleteSuppressionInput, DeletedSuppression],
        delete_webhook: Mutation[DeleteWebhookInput, DeletedWebhook],
        delete_event: Mutation[DeleteEventInput, DeletedEvent],
        delete_automation: Mutation[DeleteAutomationInput, DeletedAutomation],
        delete_inbox: Mutation[DeleteInboxInput, DeletedInbox],
        delete_inbox_label: Mutation[DeleteInboxLabelInput, DeletedInboxLabel],
        delete_inbox_thread: Mutation[DeleteInboxThreadInput, DeletedInboxThread],
        delete_inbox_draft: Mutation[DeleteInboxDraftInput, DeletedInboxDraft],
        stop_automation: Mutation[StopAutomationInput, AutomationStatus],
        publish_template: Mutation[PublishTemplateInput, TemplateReference],
        cancel_broadcast: Mutation[CancelBroadcastInput, BroadcastReference],
        verify_domain: Mutation[VerifyDomainInput, DomainReference],
        cancel_scheduled_email: Mutation[CancelScheduledEmailInput, EmailReference],
        verify_domain_claim: Mutation[VerifyDomainClaimInput, DomainClaim],
        add_contact_to_segment: Mutation[ContactSegmentInput, ContactSegmentReference],
        remove_contact_from_segment: Mutation[ContactSegmentInput, RemovedContactSegment],
        update_contact: Mutation[UpdateContactInput, ContactReference],
        update_domain: Mutation[UpdateDomainInput, DomainReference],
        update_segment: Mutation[UpdateSegmentInput, SegmentReference],
        update_topic: Mutation[UpdateTopicInput, TopicReference],
        update_inbox_label: Mutation[UpdateInboxLabelInput, InboxLabelReference],
        update_inbox: Mutation[UpdateInboxInput, InboxReference],
        update_inbox_thread: Mutation[UpdateInboxThreadInput, InboxThreadReference],
        add_inbox_thread_labels: Mutation[ChangeInboxThreadLabelsInput, InboxThreadLabelList],
        set_inbox_thread_labels: Mutation[ChangeInboxThreadLabelsInput, InboxThreadLabelList],
        remove_inbox_thread_label: Mutation[RemoveInboxThreadLabelInput, InboxThreadLabelList],
        update_inbox_agent: Mutation[UpdateInboxAgentInput, InboxAgentReference],
        update_broadcast: Mutation[UpdateBroadcastInput, BroadcastReference],
        update_webhook: Mutation[UpdateWebhookInput, WebhookReference],
        update_inbox_draft: Mutation[UpdateInboxDraftInput, InboxDraftReference],
        update_event: Mutation[UpdateEventInput, EventReference],
        update_scheduled_email: Mutation[UpdateScheduledEmailInput, EmailReference],
        update_contact_property: Mutation[UpdateContactPropertyInput, ContactPropertyReference],
        update_contact_topics: Mutation[UpdateContactTopicsInput, UpdatedContactTopics],
        send_batch_emails: Mutation[SendBatchEmailsInput, SentEmailPage],
        update_template: Mutation[UpdateTemplateInput, TemplateReference],
        update_automation: Mutation[UpdateAutomationInput, AutomationReference],
        batch_remove_suppressions: Mutation[BatchRemoveSuppressionsInput, RemovedSuppressionBatch],
        reply_inbox_thread_email: Mutation[ReplyInboxThreadEmailInput, SentInboxThreadEmail],
        forward_inbox_thread_email: Mutation[ForwardInboxThreadEmailInput, SentInboxThreadEmail],
        create_inbox_draft: Mutation[CreateInboxDraftInput, InboxDraftReference],
        send_inbox_draft: Mutation[SendInboxDraftInput, SentInboxDraft],
        duplicate_automation: Mutation[DuplicateAutomationInput, AutomationReference],
        duplicate_broadcast: Mutation[DuplicateBroadcastInput, BroadcastReference],
        duplicate_template: Mutation[DuplicateTemplateInput, TemplateReference],
        replay_webhook_event: Mutation[ReplayWebhookEventInput, WebhookEvent],
        send_event: Mutation[SendEventInput, EventSendReference],
        create_contact: Mutation[CreateContactInput, ContactReference],
        create_inbox: Mutation[CreateInboxInput, InboxReference],
        create_suppression: Mutation[CreateSuppressionInput, SuppressionReference],
        batch_add_suppressions: Mutation[BatchAddSuppressionsInput, SuppressionBatch],
        send_broadcast: Mutation[SendBroadcastInput, BroadcastReference],
        create_domain: Mutation[CreateDomainInput, DomainReference],
        create_domain_claim: Mutation[CreateDomainClaimInput, DomainClaim],
        create_inbox_label: Mutation[CreateInboxLabelInput, InboxLabelReference],
        create_segment: Mutation[CreateSegmentInput, SegmentReference],
        create_topic: Mutation[CreateTopicInput, TopicReference],
        create_contact_property: Mutation[CreateContactPropertyInput, ContactPropertyReference],
        create_webhook: Mutation[CreateWebhookInput, WebhookReference],
        create_event: Mutation[CreateEventInput, EventReference],
        create_broadcast: Mutation[CreateBroadcastInput, BroadcastReference],
        create_template: Mutation[CreateTemplateInput, TemplateReference],
        create_automation: Mutation[CreateAutomationInput, AutomationReference],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or send_email is None or get_email is None or list_emails is None or get_topic is None or list_topics is None or list_email_attachments is None or get_email_attachment is None or list_received_emails is None or get_received_email is None or list_received_email_attachments is None or get_received_email_attachment is None or get_segment is None or list_segments is None or list_segment_contacts is None or list_contact_segments is None or get_contact_topics is None or list_contact_imports is None or get_contact_import is None or get_broadcast is None or list_broadcasts is None or list_broadcast_clicked_links is None or get_contact is None or list_contacts is None or get_domain is None or list_domains is None or list_logs is None or get_log is None or get_template is None or list_templates is None or list_suppressions is None or get_suppression is None or get_webhook is None or list_webhooks is None or list_webhook_events is None or get_webhook_event is None or list_webhook_event_attempts is None or get_automation is None or list_automations is None or list_automation_runs is None or get_automation_run is None or get_inbox is None or list_inboxes is None or get_inbox_agent is None or list_inbox_labels is None or get_inbox_thread is None or get_domain_claim is None or list_inbox_threads is None or search_inbox_threads is None or list_inbox_thread_emails is None or get_inbox_thread_email is None or list_inbox_drafts is None or get_inbox_draft is None or list_broadcast_recipients is None or get_contact_property is None or list_contact_properties is None or get_event is None or list_events is None or get_usage is None or get_email_metrics is None or delete_contact is None or delete_domain is None or delete_topic is None or delete_segment is None or delete_contact_property is None or delete_broadcast is None or delete_template is None or delete_suppression is None or delete_webhook is None or delete_event is None or delete_automation is None or delete_inbox is None or delete_inbox_label is None or delete_inbox_thread is None or delete_inbox_draft is None or stop_automation is None or publish_template is None or cancel_broadcast is None or verify_domain is None or cancel_scheduled_email is None or verify_domain_claim is None or add_contact_to_segment is None or remove_contact_from_segment is None or update_contact is None or update_domain is None or update_segment is None or update_topic is None or update_inbox_label is None or update_inbox is None or update_inbox_thread is None or add_inbox_thread_labels is None or set_inbox_thread_labels is None or remove_inbox_thread_label is None or update_inbox_agent is None or update_broadcast is None or update_webhook is None or update_inbox_draft is None or update_event is None or update_scheduled_email is None or update_contact_property is None or update_contact_topics is None or send_batch_emails is None or update_template is None or update_automation is None or batch_remove_suppressions is None or reply_inbox_thread_email is None or forward_inbox_thread_email is None or create_inbox_draft is None or send_inbox_draft is None or duplicate_automation is None or duplicate_broadcast is None or duplicate_template is None or replay_webhook_event is None or send_event is None or create_contact is None or create_inbox is None or create_suppression is None or batch_add_suppressions is None or send_broadcast is None or create_domain is None or create_domain_claim is None or create_inbox_label is None or create_segment is None or create_topic is None or create_contact_property is None or create_webhook is None or create_event is None or create_broadcast is None or create_template is None or create_automation is None:
            raise ValueError("Resend connection provider and operations are required")
        if send_email.definition().operation != SEND_EMAIL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_email.definition().operation != GET_EMAIL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_emails.definition().operation != LIST_EMAILS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_topic.definition().operation != GET_TOPIC_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_topics.definition().operation != LIST_TOPICS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_email_attachments.definition().operation != LIST_EMAIL_ATTACHMENTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_email_attachment.definition().operation != GET_EMAIL_ATTACHMENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_received_emails.definition().operation != LIST_RECEIVED_EMAILS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_received_email.definition().operation != GET_RECEIVED_EMAIL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_received_email_attachments.definition().operation != LIST_RECEIVED_EMAIL_ATTACHMENTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_received_email_attachment.definition().operation != GET_RECEIVED_EMAIL_ATTACHMENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_segment.definition().operation != GET_SEGMENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_segments.definition().operation != LIST_SEGMENTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_segment_contacts.definition().operation != LIST_SEGMENT_CONTACTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_contact_segments.definition().operation != LIST_CONTACT_SEGMENTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_contact_topics.definition().operation != GET_CONTACT_TOPICS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_contact_imports.definition().operation != LIST_CONTACT_IMPORTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_contact_import.definition().operation != GET_CONTACT_IMPORT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_broadcast.definition().operation != GET_BROADCAST_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_broadcasts.definition().operation != LIST_BROADCASTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_broadcast_clicked_links.definition().operation != LIST_BROADCAST_CLICKED_LINKS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_domain.definition().operation != GET_DOMAIN_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_domains.definition().operation != LIST_DOMAINS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_logs.definition().operation != LIST_LOGS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_log.definition().operation != GET_LOG_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_template.definition().operation != GET_TEMPLATE_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_templates.definition().operation != LIST_TEMPLATES_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_suppressions.definition().operation != LIST_SUPPRESSIONS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_suppression.definition().operation != GET_SUPPRESSION_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_webhook.definition().operation != GET_WEBHOOK_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_webhooks.definition().operation != LIST_WEBHOOKS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_webhook_events.definition().operation != LIST_WEBHOOK_EVENTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_webhook_event.definition().operation != GET_WEBHOOK_EVENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_webhook_event_attempts.definition().operation != LIST_WEBHOOK_EVENT_ATTEMPTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_automation.definition().operation != GET_AUTOMATION_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_automations.definition().operation != LIST_AUTOMATIONS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_automation_runs.definition().operation != LIST_AUTOMATION_RUNS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_automation_run.definition().operation != GET_AUTOMATION_RUN_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_inbox.definition().operation != GET_INBOX_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_inboxes.definition().operation != LIST_INBOXES_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_inbox_agent.definition().operation != GET_INBOX_AGENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_inbox_labels.definition().operation != LIST_INBOX_LABELS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_inbox_thread.definition().operation != GET_INBOX_THREAD_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_domain_claim.definition().operation != GET_DOMAIN_CLAIM_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_inbox_threads.definition().operation != LIST_INBOX_THREADS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if search_inbox_threads.definition().operation != SEARCH_INBOX_THREADS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_inbox_thread_emails.definition().operation != LIST_INBOX_THREAD_EMAILS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_inbox_thread_email.definition().operation != GET_INBOX_THREAD_EMAIL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_inbox_drafts.definition().operation != LIST_INBOX_DRAFTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_inbox_draft.definition().operation != GET_INBOX_DRAFT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_broadcast_recipients.definition().operation != LIST_BROADCAST_RECIPIENTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_contact_property.definition().operation != GET_CONTACT_PROPERTY_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_contact_properties.definition().operation != LIST_CONTACT_PROPERTIES_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_event.definition().operation != GET_EVENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if list_events.definition().operation != LIST_EVENTS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_usage.definition().operation != GET_USAGE_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if get_email_metrics.definition().operation != GET_EMAIL_METRICS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_contact.definition().operation != DELETE_CONTACT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_domain.definition().operation != DELETE_DOMAIN_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_topic.definition().operation != DELETE_TOPIC_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_segment.definition().operation != DELETE_SEGMENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_contact_property.definition().operation != DELETE_CONTACT_PROPERTY_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_broadcast.definition().operation != DELETE_BROADCAST_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_template.definition().operation != DELETE_TEMPLATE_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_suppression.definition().operation != DELETE_SUPPRESSION_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_webhook.definition().operation != DELETE_WEBHOOK_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_event.definition().operation != DELETE_EVENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_automation.definition().operation != DELETE_AUTOMATION_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_inbox.definition().operation != DELETE_INBOX_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_inbox_label.definition().operation != DELETE_INBOX_LABEL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_inbox_thread.definition().operation != DELETE_INBOX_THREAD_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if delete_inbox_draft.definition().operation != DELETE_INBOX_DRAFT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if stop_automation.definition().operation != STOP_AUTOMATION_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if publish_template.definition().operation != PUBLISH_TEMPLATE_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if cancel_broadcast.definition().operation != CANCEL_BROADCAST_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if verify_domain.definition().operation != VERIFY_DOMAIN_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if cancel_scheduled_email.definition().operation != CANCEL_SCHEDULED_EMAIL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if verify_domain_claim.definition().operation != VERIFY_DOMAIN_CLAIM_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if add_contact_to_segment.definition().operation != ADD_CONTACT_TO_SEGMENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if remove_contact_from_segment.definition().operation != REMOVE_CONTACT_FROM_SEGMENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_contact.definition().operation != UPDATE_CONTACT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_domain.definition().operation != UPDATE_DOMAIN_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_segment.definition().operation != UPDATE_SEGMENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_topic.definition().operation != UPDATE_TOPIC_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_inbox_label.definition().operation != UPDATE_INBOX_LABEL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_inbox.definition().operation != UPDATE_INBOX_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_inbox_thread.definition().operation != UPDATE_INBOX_THREAD_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if add_inbox_thread_labels.definition().operation != ADD_INBOX_THREAD_LABELS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if set_inbox_thread_labels.definition().operation != SET_INBOX_THREAD_LABELS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if remove_inbox_thread_label.definition().operation != REMOVE_INBOX_THREAD_LABEL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_inbox_agent.definition().operation != UPDATE_INBOX_AGENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_broadcast.definition().operation != UPDATE_BROADCAST_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_webhook.definition().operation != UPDATE_WEBHOOK_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_inbox_draft.definition().operation != UPDATE_INBOX_DRAFT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_event.definition().operation != UPDATE_EVENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_scheduled_email.definition().operation != UPDATE_SCHEDULED_EMAIL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_contact_property.definition().operation != UPDATE_CONTACT_PROPERTY_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_contact_topics.definition().operation != UPDATE_CONTACT_TOPICS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if send_batch_emails.definition().operation != SEND_BATCH_EMAILS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_template.definition().operation != UPDATE_TEMPLATE_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if update_automation.definition().operation != UPDATE_AUTOMATION_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if batch_remove_suppressions.definition().operation != BATCH_REMOVE_SUPPRESSIONS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if reply_inbox_thread_email.definition().operation != REPLY_INBOX_THREAD_EMAIL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if forward_inbox_thread_email.definition().operation != FORWARD_INBOX_THREAD_EMAIL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_inbox_draft.definition().operation != CREATE_INBOX_DRAFT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if send_inbox_draft.definition().operation != SEND_INBOX_DRAFT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if duplicate_automation.definition().operation != DUPLICATE_AUTOMATION_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if duplicate_broadcast.definition().operation != DUPLICATE_BROADCAST_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if duplicate_template.definition().operation != DUPLICATE_TEMPLATE_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if replay_webhook_event.definition().operation != REPLAY_WEBHOOK_EVENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if send_event.definition().operation != SEND_EVENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_contact.definition().operation != CREATE_CONTACT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_inbox.definition().operation != CREATE_INBOX_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_suppression.definition().operation != CREATE_SUPPRESSION_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if batch_add_suppressions.definition().operation != BATCH_ADD_SUPPRESSIONS_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if send_broadcast.definition().operation != SEND_BROADCAST_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_domain.definition().operation != CREATE_DOMAIN_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_domain_claim.definition().operation != CREATE_DOMAIN_CLAIM_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_inbox_label.definition().operation != CREATE_INBOX_LABEL_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_segment.definition().operation != CREATE_SEGMENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_topic.definition().operation != CREATE_TOPIC_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_contact_property.definition().operation != CREATE_CONTACT_PROPERTY_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_webhook.definition().operation != CREATE_WEBHOOK_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_event.definition().operation != CREATE_EVENT_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_broadcast.definition().operation != CREATE_BROADCAST_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_template.definition().operation != CREATE_TEMPLATE_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        if create_automation.definition().operation != CREATE_AUTOMATION_DEFINITION.operation:
            raise ValueError("Resend connection operation identity differs")
        self.reference = reference
        self._send_email = send_email
        self._get_email = get_email
        self._list_emails = list_emails
        self._get_topic = get_topic
        self._list_topics = list_topics
        self._list_email_attachments = list_email_attachments
        self._get_email_attachment = get_email_attachment
        self._list_received_emails = list_received_emails
        self._get_received_email = get_received_email
        self._list_received_email_attachments = list_received_email_attachments
        self._get_received_email_attachment = get_received_email_attachment
        self._get_segment = get_segment
        self._list_segments = list_segments
        self._list_segment_contacts = list_segment_contacts
        self._list_contact_segments = list_contact_segments
        self._get_contact_topics = get_contact_topics
        self._list_contact_imports = list_contact_imports
        self._get_contact_import = get_contact_import
        self._get_broadcast = get_broadcast
        self._list_broadcasts = list_broadcasts
        self._list_broadcast_clicked_links = list_broadcast_clicked_links
        self._get_contact = get_contact
        self._list_contacts = list_contacts
        self._get_domain = get_domain
        self._list_domains = list_domains
        self._list_logs = list_logs
        self._get_log = get_log
        self._get_template = get_template
        self._list_templates = list_templates
        self._list_suppressions = list_suppressions
        self._get_suppression = get_suppression
        self._get_webhook = get_webhook
        self._list_webhooks = list_webhooks
        self._list_webhook_events = list_webhook_events
        self._get_webhook_event = get_webhook_event
        self._list_webhook_event_attempts = list_webhook_event_attempts
        self._get_automation = get_automation
        self._list_automations = list_automations
        self._list_automation_runs = list_automation_runs
        self._get_automation_run = get_automation_run
        self._get_inbox = get_inbox
        self._list_inboxes = list_inboxes
        self._get_inbox_agent = get_inbox_agent
        self._list_inbox_labels = list_inbox_labels
        self._get_inbox_thread = get_inbox_thread
        self._get_domain_claim = get_domain_claim
        self._list_inbox_threads = list_inbox_threads
        self._search_inbox_threads = search_inbox_threads
        self._list_inbox_thread_emails = list_inbox_thread_emails
        self._get_inbox_thread_email = get_inbox_thread_email
        self._list_inbox_drafts = list_inbox_drafts
        self._get_inbox_draft = get_inbox_draft
        self._list_broadcast_recipients = list_broadcast_recipients
        self._get_contact_property = get_contact_property
        self._list_contact_properties = list_contact_properties
        self._get_event = get_event
        self._list_events = list_events
        self._get_usage = get_usage
        self._get_email_metrics = get_email_metrics
        self._delete_contact = delete_contact
        self._delete_domain = delete_domain
        self._delete_topic = delete_topic
        self._delete_segment = delete_segment
        self._delete_contact_property = delete_contact_property
        self._delete_broadcast = delete_broadcast
        self._delete_template = delete_template
        self._delete_suppression = delete_suppression
        self._delete_webhook = delete_webhook
        self._delete_event = delete_event
        self._delete_automation = delete_automation
        self._delete_inbox = delete_inbox
        self._delete_inbox_label = delete_inbox_label
        self._delete_inbox_thread = delete_inbox_thread
        self._delete_inbox_draft = delete_inbox_draft
        self._stop_automation = stop_automation
        self._publish_template = publish_template
        self._cancel_broadcast = cancel_broadcast
        self._verify_domain = verify_domain
        self._cancel_scheduled_email = cancel_scheduled_email
        self._verify_domain_claim = verify_domain_claim
        self._add_contact_to_segment = add_contact_to_segment
        self._remove_contact_from_segment = remove_contact_from_segment
        self._update_contact = update_contact
        self._update_domain = update_domain
        self._update_segment = update_segment
        self._update_topic = update_topic
        self._update_inbox_label = update_inbox_label
        self._update_inbox = update_inbox
        self._update_inbox_thread = update_inbox_thread
        self._add_inbox_thread_labels = add_inbox_thread_labels
        self._set_inbox_thread_labels = set_inbox_thread_labels
        self._remove_inbox_thread_label = remove_inbox_thread_label
        self._update_inbox_agent = update_inbox_agent
        self._update_broadcast = update_broadcast
        self._update_webhook = update_webhook
        self._update_inbox_draft = update_inbox_draft
        self._update_event = update_event
        self._update_scheduled_email = update_scheduled_email
        self._update_contact_property = update_contact_property
        self._update_contact_topics = update_contact_topics
        self._send_batch_emails = send_batch_emails
        self._update_template = update_template
        self._update_automation = update_automation
        self._batch_remove_suppressions = batch_remove_suppressions
        self._reply_inbox_thread_email = reply_inbox_thread_email
        self._forward_inbox_thread_email = forward_inbox_thread_email
        self._create_inbox_draft = create_inbox_draft
        self._send_inbox_draft = send_inbox_draft
        self._duplicate_automation = duplicate_automation
        self._duplicate_broadcast = duplicate_broadcast
        self._duplicate_template = duplicate_template
        self._replay_webhook_event = replay_webhook_event
        self._send_event = send_event
        self._create_contact = create_contact
        self._create_inbox = create_inbox
        self._create_suppression = create_suppression
        self._batch_add_suppressions = batch_add_suppressions
        self._send_broadcast = send_broadcast
        self._create_domain = create_domain
        self._create_domain_claim = create_domain_claim
        self._create_inbox_label = create_inbox_label
        self._create_segment = create_segment
        self._create_topic = create_topic
        self._create_contact_property = create_contact_property
        self._create_webhook = create_webhook
        self._create_event = create_event
        self._create_broadcast = create_broadcast
        self._create_template = create_template
        self._create_automation = create_automation
        self._client = client

    def send_email(self) -> Mutation[SendEmailInput, SentEmail]:
        return self._send_email

    def get_email(self) -> Query[GetEmailInput, Email]:
        return self._get_email

    def list_emails(self) -> Query[ListEmailsInput, EmailPage]:
        return self._list_emails

    def get_topic(self) -> Query[GetTopicInput, Topic]:
        return self._get_topic

    def list_topics(self) -> Query[ListTopicsInput, TopicPage]:
        return self._list_topics

    def list_email_attachments(self) -> Query[ListEmailAttachmentsInput, EmailAttachmentPage]:
        return self._list_email_attachments

    def get_email_attachment(self) -> Query[GetEmailAttachmentInput, EmailAttachment]:
        return self._get_email_attachment

    def list_received_emails(self) -> Query[ListReceivedEmailsInput, ReceivedEmailPage]:
        return self._list_received_emails

    def get_received_email(self) -> Query[GetReceivedEmailInput, ReceivedEmail]:
        return self._get_received_email

    def list_received_email_attachments(self) -> Query[ListReceivedEmailAttachmentsInput, EmailAttachmentPage]:
        return self._list_received_email_attachments

    def get_received_email_attachment(self) -> Query[GetReceivedEmailAttachmentInput, EmailAttachment]:
        return self._get_received_email_attachment

    def get_segment(self) -> Query[GetSegmentInput, Segment]:
        return self._get_segment

    def list_segments(self) -> Query[ListSegmentsInput, SegmentPage]:
        return self._list_segments

    def list_segment_contacts(self) -> Query[ListSegmentContactsInput, ContactPage]:
        return self._list_segment_contacts

    def list_contact_segments(self) -> Query[ListContactSegmentsInput, SegmentPage]:
        return self._list_contact_segments

    def get_contact_topics(self) -> Query[GetContactTopicsInput, ContactTopicPage]:
        return self._get_contact_topics

    def list_contact_imports(self) -> Query[ListContactImportsInput, ContactImportPage]:
        return self._list_contact_imports

    def get_contact_import(self) -> Query[GetContactImportInput, ContactImport]:
        return self._get_contact_import

    def get_broadcast(self) -> Query[GetBroadcastInput, Broadcast]:
        return self._get_broadcast

    def list_broadcasts(self) -> Query[ListBroadcastsInput, BroadcastPage]:
        return self._list_broadcasts

    def list_broadcast_clicked_links(self) -> Query[ListBroadcastClickedLinksInput, BroadcastClickedLinkPage]:
        return self._list_broadcast_clicked_links

    def get_contact(self) -> Query[GetContactInput, Contact]:
        return self._get_contact

    def list_contacts(self) -> Query[ListContactsInput, ContactPage]:
        return self._list_contacts

    def get_domain(self) -> Query[GetDomainInput, Domain]:
        return self._get_domain

    def list_domains(self) -> Query[ListDomainsInput, DomainPage]:
        return self._list_domains

    def list_logs(self) -> Query[ListLogsInput, RequestLogPage]:
        return self._list_logs

    def get_log(self) -> Query[GetLogInput, RequestLog]:
        return self._get_log

    def get_template(self) -> Query[GetTemplateInput, Template]:
        return self._get_template

    def list_templates(self) -> Query[ListTemplatesInput, TemplatePage]:
        return self._list_templates

    def list_suppressions(self) -> Query[ListSuppressionsInput, SuppressionPage]:
        return self._list_suppressions

    def get_suppression(self) -> Query[GetSuppressionInput, Suppression]:
        return self._get_suppression

    def get_webhook(self) -> Query[GetWebhookInput, Webhook]:
        return self._get_webhook

    def list_webhooks(self) -> Query[ListWebhooksInput, WebhookPage]:
        return self._list_webhooks

    def list_webhook_events(self) -> Query[ListWebhookEventsInput, WebhookEventPage]:
        return self._list_webhook_events

    def get_webhook_event(self) -> Query[GetWebhookEventInput, WebhookEvent]:
        return self._get_webhook_event

    def list_webhook_event_attempts(self) -> Query[ListWebhookEventAttemptsInput, WebhookEventAttemptPage]:
        return self._list_webhook_event_attempts

    def get_automation(self) -> Query[GetAutomationInput, Automation]:
        return self._get_automation

    def list_automations(self) -> Query[ListAutomationsInput, AutomationPage]:
        return self._list_automations

    def list_automation_runs(self) -> Query[ListAutomationRunsInput, AutomationRunPage]:
        return self._list_automation_runs

    def get_automation_run(self) -> Query[GetAutomationRunInput, AutomationRun]:
        return self._get_automation_run

    def get_inbox(self) -> Query[GetInboxInput, Inbox]:
        return self._get_inbox

    def list_inboxes(self) -> Query[ListInboxesInput, InboxPage]:
        return self._list_inboxes

    def get_inbox_agent(self) -> Query[GetInboxAgentInput, InboxAgentSettings]:
        return self._get_inbox_agent

    def list_inbox_labels(self) -> Query[ListInboxLabelsInput, InboxLabelList]:
        return self._list_inbox_labels

    def get_inbox_thread(self) -> Query[GetInboxThreadInput, InboxThreadReference]:
        return self._get_inbox_thread

    def get_domain_claim(self) -> Query[GetDomainClaimInput, DomainClaim]:
        return self._get_domain_claim

    def list_inbox_threads(self) -> Query[ListInboxThreadsInput, InboxThreadPage]:
        return self._list_inbox_threads

    def search_inbox_threads(self) -> Query[SearchInboxThreadsInput, InboxThreadPage]:
        return self._search_inbox_threads

    def list_inbox_thread_emails(self) -> Query[ListInboxThreadEmailsInput, InboxThreadEmailPage]:
        return self._list_inbox_thread_emails

    def get_inbox_thread_email(self) -> Query[GetInboxThreadEmailInput, InboxThreadEmail]:
        return self._get_inbox_thread_email

    def list_inbox_drafts(self) -> Query[ListInboxDraftsInput, InboxDraftPage]:
        return self._list_inbox_drafts

    def get_inbox_draft(self) -> Query[GetInboxDraftInput, InboxDraft]:
        return self._get_inbox_draft

    def list_broadcast_recipients(self) -> Query[ListBroadcastRecipientsInput, BroadcastRecipientPage]:
        return self._list_broadcast_recipients

    def get_contact_property(self) -> Query[GetContactPropertyInput, ContactProperty]:
        return self._get_contact_property

    def list_contact_properties(self) -> Query[ListContactPropertiesInput, ContactPropertyPage]:
        return self._list_contact_properties

    def get_event(self) -> Query[GetEventInput, Event]:
        return self._get_event

    def list_events(self) -> Query[ListEventsInput, EventPage]:
        return self._list_events

    def get_usage(self) -> Query[GetUsageInput, AccountUsage]:
        return self._get_usage

    def get_email_metrics(self) -> Query[GetEmailMetricsInput, EmailMetrics]:
        return self._get_email_metrics

    def delete_contact(self) -> Mutation[DeleteContactInput, DeletedContact]:
        return self._delete_contact

    def delete_domain(self) -> Mutation[DeleteDomainInput, DeletedDomain]:
        return self._delete_domain

    def delete_topic(self) -> Mutation[DeleteTopicInput, DeletedTopic]:
        return self._delete_topic

    def delete_segment(self) -> Mutation[DeleteSegmentInput, DeletedSegment]:
        return self._delete_segment

    def delete_contact_property(self) -> Mutation[DeleteContactPropertyInput, DeletedContactProperty]:
        return self._delete_contact_property

    def delete_broadcast(self) -> Mutation[DeleteBroadcastInput, DeletedBroadcast]:
        return self._delete_broadcast

    def delete_template(self) -> Mutation[DeleteTemplateInput, DeletedTemplate]:
        return self._delete_template

    def delete_suppression(self) -> Mutation[DeleteSuppressionInput, DeletedSuppression]:
        return self._delete_suppression

    def delete_webhook(self) -> Mutation[DeleteWebhookInput, DeletedWebhook]:
        return self._delete_webhook

    def delete_event(self) -> Mutation[DeleteEventInput, DeletedEvent]:
        return self._delete_event

    def delete_automation(self) -> Mutation[DeleteAutomationInput, DeletedAutomation]:
        return self._delete_automation

    def delete_inbox(self) -> Mutation[DeleteInboxInput, DeletedInbox]:
        return self._delete_inbox

    def delete_inbox_label(self) -> Mutation[DeleteInboxLabelInput, DeletedInboxLabel]:
        return self._delete_inbox_label

    def delete_inbox_thread(self) -> Mutation[DeleteInboxThreadInput, DeletedInboxThread]:
        return self._delete_inbox_thread

    def delete_inbox_draft(self) -> Mutation[DeleteInboxDraftInput, DeletedInboxDraft]:
        return self._delete_inbox_draft

    def stop_automation(self) -> Mutation[StopAutomationInput, AutomationStatus]:
        return self._stop_automation

    def publish_template(self) -> Mutation[PublishTemplateInput, TemplateReference]:
        return self._publish_template

    def cancel_broadcast(self) -> Mutation[CancelBroadcastInput, BroadcastReference]:
        return self._cancel_broadcast

    def verify_domain(self) -> Mutation[VerifyDomainInput, DomainReference]:
        return self._verify_domain

    def cancel_scheduled_email(self) -> Mutation[CancelScheduledEmailInput, EmailReference]:
        return self._cancel_scheduled_email

    def verify_domain_claim(self) -> Mutation[VerifyDomainClaimInput, DomainClaim]:
        return self._verify_domain_claim

    def add_contact_to_segment(self) -> Mutation[ContactSegmentInput, ContactSegmentReference]:
        return self._add_contact_to_segment

    def remove_contact_from_segment(self) -> Mutation[ContactSegmentInput, RemovedContactSegment]:
        return self._remove_contact_from_segment

    def update_contact(self) -> Mutation[UpdateContactInput, ContactReference]:
        return self._update_contact

    def update_domain(self) -> Mutation[UpdateDomainInput, DomainReference]:
        return self._update_domain

    def update_segment(self) -> Mutation[UpdateSegmentInput, SegmentReference]:
        return self._update_segment

    def update_topic(self) -> Mutation[UpdateTopicInput, TopicReference]:
        return self._update_topic

    def update_inbox_label(self) -> Mutation[UpdateInboxLabelInput, InboxLabelReference]:
        return self._update_inbox_label

    def update_inbox(self) -> Mutation[UpdateInboxInput, InboxReference]:
        return self._update_inbox

    def update_inbox_thread(self) -> Mutation[UpdateInboxThreadInput, InboxThreadReference]:
        return self._update_inbox_thread

    def add_inbox_thread_labels(self) -> Mutation[ChangeInboxThreadLabelsInput, InboxThreadLabelList]:
        return self._add_inbox_thread_labels

    def set_inbox_thread_labels(self) -> Mutation[ChangeInboxThreadLabelsInput, InboxThreadLabelList]:
        return self._set_inbox_thread_labels

    def remove_inbox_thread_label(self) -> Mutation[RemoveInboxThreadLabelInput, InboxThreadLabelList]:
        return self._remove_inbox_thread_label

    def update_inbox_agent(self) -> Mutation[UpdateInboxAgentInput, InboxAgentReference]:
        return self._update_inbox_agent

    def update_broadcast(self) -> Mutation[UpdateBroadcastInput, BroadcastReference]:
        return self._update_broadcast

    def update_webhook(self) -> Mutation[UpdateWebhookInput, WebhookReference]:
        return self._update_webhook

    def update_inbox_draft(self) -> Mutation[UpdateInboxDraftInput, InboxDraftReference]:
        return self._update_inbox_draft

    def update_event(self) -> Mutation[UpdateEventInput, EventReference]:
        return self._update_event

    def update_scheduled_email(self) -> Mutation[UpdateScheduledEmailInput, EmailReference]:
        return self._update_scheduled_email

    def update_contact_property(self) -> Mutation[UpdateContactPropertyInput, ContactPropertyReference]:
        return self._update_contact_property

    def update_contact_topics(self) -> Mutation[UpdateContactTopicsInput, UpdatedContactTopics]:
        return self._update_contact_topics

    def send_batch_emails(self) -> Mutation[SendBatchEmailsInput, SentEmailPage]:
        return self._send_batch_emails

    def update_template(self) -> Mutation[UpdateTemplateInput, TemplateReference]:
        return self._update_template

    def update_automation(self) -> Mutation[UpdateAutomationInput, AutomationReference]:
        return self._update_automation

    def batch_remove_suppressions(self) -> Mutation[BatchRemoveSuppressionsInput, RemovedSuppressionBatch]:
        return self._batch_remove_suppressions

    def reply_inbox_thread_email(self) -> Mutation[ReplyInboxThreadEmailInput, SentInboxThreadEmail]:
        return self._reply_inbox_thread_email

    def forward_inbox_thread_email(self) -> Mutation[ForwardInboxThreadEmailInput, SentInboxThreadEmail]:
        return self._forward_inbox_thread_email

    def create_inbox_draft(self) -> Mutation[CreateInboxDraftInput, InboxDraftReference]:
        return self._create_inbox_draft

    def send_inbox_draft(self) -> Mutation[SendInboxDraftInput, SentInboxDraft]:
        return self._send_inbox_draft

    def duplicate_automation(self) -> Mutation[DuplicateAutomationInput, AutomationReference]:
        return self._duplicate_automation

    def duplicate_broadcast(self) -> Mutation[DuplicateBroadcastInput, BroadcastReference]:
        return self._duplicate_broadcast

    def duplicate_template(self) -> Mutation[DuplicateTemplateInput, TemplateReference]:
        return self._duplicate_template

    def replay_webhook_event(self) -> Mutation[ReplayWebhookEventInput, WebhookEvent]:
        return self._replay_webhook_event

    def send_event(self) -> Mutation[SendEventInput, EventSendReference]:
        return self._send_event

    def create_contact(self) -> Mutation[CreateContactInput, ContactReference]:
        return self._create_contact

    def create_inbox(self) -> Mutation[CreateInboxInput, InboxReference]:
        return self._create_inbox

    def create_suppression(self) -> Mutation[CreateSuppressionInput, SuppressionReference]:
        return self._create_suppression

    def batch_add_suppressions(self) -> Mutation[BatchAddSuppressionsInput, SuppressionBatch]:
        return self._batch_add_suppressions

    def send_broadcast(self) -> Mutation[SendBroadcastInput, BroadcastReference]:
        return self._send_broadcast

    def create_domain(self) -> Mutation[CreateDomainInput, DomainReference]:
        return self._create_domain

    def create_domain_claim(self) -> Mutation[CreateDomainClaimInput, DomainClaim]:
        return self._create_domain_claim

    def create_inbox_label(self) -> Mutation[CreateInboxLabelInput, InboxLabelReference]:
        return self._create_inbox_label

    def create_segment(self) -> Mutation[CreateSegmentInput, SegmentReference]:
        return self._create_segment

    def create_topic(self) -> Mutation[CreateTopicInput, TopicReference]:
        return self._create_topic

    def create_contact_property(self) -> Mutation[CreateContactPropertyInput, ContactPropertyReference]:
        return self._create_contact_property

    def create_webhook(self) -> Mutation[CreateWebhookInput, WebhookReference]:
        return self._create_webhook

    def create_event(self) -> Mutation[CreateEventInput, EventReference]:
        return self._create_event

    def create_broadcast(self) -> Mutation[CreateBroadcastInput, BroadcastReference]:
        return self._create_broadcast

    def create_template(self) -> Mutation[CreateTemplateInput, TemplateReference]:
        return self._create_template

    def create_automation(self) -> Mutation[CreateAutomationInput, AutomationReference]:
        return self._create_automation

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "resend.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Resend connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.resend.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Resend client is required")
    return Connection(reference, client.send_email(), client.get_email(), client.list_emails(), client.get_topic(), client.list_topics(), client.list_email_attachments(), client.get_email_attachment(), client.list_received_emails(), client.get_received_email(), client.list_received_email_attachments(), client.get_received_email_attachment(), client.get_segment(), client.list_segments(), client.list_segment_contacts(), client.list_contact_segments(), client.get_contact_topics(), client.list_contact_imports(), client.get_contact_import(), client.get_broadcast(), client.list_broadcasts(), client.list_broadcast_clicked_links(), client.get_contact(), client.list_contacts(), client.get_domain(), client.list_domains(), client.list_logs(), client.get_log(), client.get_template(), client.list_templates(), client.list_suppressions(), client.get_suppression(), client.get_webhook(), client.list_webhooks(), client.list_webhook_events(), client.get_webhook_event(), client.list_webhook_event_attempts(), client.get_automation(), client.list_automations(), client.list_automation_runs(), client.get_automation_run(), client.get_inbox(), client.list_inboxes(), client.get_inbox_agent(), client.list_inbox_labels(), client.get_inbox_thread(), client.get_domain_claim(), client.list_inbox_threads(), client.search_inbox_threads(), client.list_inbox_thread_emails(), client.get_inbox_thread_email(), client.list_inbox_drafts(), client.get_inbox_draft(), client.list_broadcast_recipients(), client.get_contact_property(), client.list_contact_properties(), client.get_event(), client.list_events(), client.get_usage(), client.get_email_metrics(), client.delete_contact(), client.delete_domain(), client.delete_topic(), client.delete_segment(), client.delete_contact_property(), client.delete_broadcast(), client.delete_template(), client.delete_suppression(), client.delete_webhook(), client.delete_event(), client.delete_automation(), client.delete_inbox(), client.delete_inbox_label(), client.delete_inbox_thread(), client.delete_inbox_draft(), client.stop_automation(), client.publish_template(), client.cancel_broadcast(), client.verify_domain(), client.cancel_scheduled_email(), client.verify_domain_claim(), client.add_contact_to_segment(), client.remove_contact_from_segment(), client.update_contact(), client.update_domain(), client.update_segment(), client.update_topic(), client.update_inbox_label(), client.update_inbox(), client.update_inbox_thread(), client.add_inbox_thread_labels(), client.set_inbox_thread_labels(), client.remove_inbox_thread_label(), client.update_inbox_agent(), client.update_broadcast(), client.update_webhook(), client.update_inbox_draft(), client.update_event(), client.update_scheduled_email(), client.update_contact_property(), client.update_contact_topics(), client.send_batch_emails(), client.update_template(), client.update_automation(), client.batch_remove_suppressions(), client.reply_inbox_thread_email(), client.forward_inbox_thread_email(), client.create_inbox_draft(), client.send_inbox_draft(), client.duplicate_automation(), client.duplicate_broadcast(), client.duplicate_template(), client.replay_webhook_event(), client.send_event(), client.create_contact(), client.create_inbox(), client.create_suppression(), client.batch_add_suppressions(), client.send_broadcast(), client.create_domain(), client.create_domain_claim(), client.create_inbox_label(), client.create_segment(), client.create_topic(), client.create_contact_property(), client.create_webhook(), client.create_event(), client.create_broadcast(), client.create_template(), client.create_automation(), client)

setattr(new_connection, '__module__', 'dex_connectors.resend.connection')


def new_connection_with_operations(
    send_email: Mutation[SendEmailInput, SentEmail],
    get_email: Query[GetEmailInput, Email],
    list_emails: Query[ListEmailsInput, EmailPage],
    get_topic: Query[GetTopicInput, Topic],
    list_topics: Query[ListTopicsInput, TopicPage],
    list_email_attachments: Query[ListEmailAttachmentsInput, EmailAttachmentPage],
    get_email_attachment: Query[GetEmailAttachmentInput, EmailAttachment],
    list_received_emails: Query[ListReceivedEmailsInput, ReceivedEmailPage],
    get_received_email: Query[GetReceivedEmailInput, ReceivedEmail],
    list_received_email_attachments: Query[ListReceivedEmailAttachmentsInput, EmailAttachmentPage],
    get_received_email_attachment: Query[GetReceivedEmailAttachmentInput, EmailAttachment],
    get_segment: Query[GetSegmentInput, Segment],
    list_segments: Query[ListSegmentsInput, SegmentPage],
    list_segment_contacts: Query[ListSegmentContactsInput, ContactPage],
    list_contact_segments: Query[ListContactSegmentsInput, SegmentPage],
    get_contact_topics: Query[GetContactTopicsInput, ContactTopicPage],
    list_contact_imports: Query[ListContactImportsInput, ContactImportPage],
    get_contact_import: Query[GetContactImportInput, ContactImport],
    get_broadcast: Query[GetBroadcastInput, Broadcast],
    list_broadcasts: Query[ListBroadcastsInput, BroadcastPage],
    list_broadcast_clicked_links: Query[ListBroadcastClickedLinksInput, BroadcastClickedLinkPage],
    get_contact: Query[GetContactInput, Contact],
    list_contacts: Query[ListContactsInput, ContactPage],
    get_domain: Query[GetDomainInput, Domain],
    list_domains: Query[ListDomainsInput, DomainPage],
    list_logs: Query[ListLogsInput, RequestLogPage],
    get_log: Query[GetLogInput, RequestLog],
    get_template: Query[GetTemplateInput, Template],
    list_templates: Query[ListTemplatesInput, TemplatePage],
    list_suppressions: Query[ListSuppressionsInput, SuppressionPage],
    get_suppression: Query[GetSuppressionInput, Suppression],
    get_webhook: Query[GetWebhookInput, Webhook],
    list_webhooks: Query[ListWebhooksInput, WebhookPage],
    list_webhook_events: Query[ListWebhookEventsInput, WebhookEventPage],
    get_webhook_event: Query[GetWebhookEventInput, WebhookEvent],
    list_webhook_event_attempts: Query[ListWebhookEventAttemptsInput, WebhookEventAttemptPage],
    get_automation: Query[GetAutomationInput, Automation],
    list_automations: Query[ListAutomationsInput, AutomationPage],
    list_automation_runs: Query[ListAutomationRunsInput, AutomationRunPage],
    get_automation_run: Query[GetAutomationRunInput, AutomationRun],
    get_inbox: Query[GetInboxInput, Inbox],
    list_inboxes: Query[ListInboxesInput, InboxPage],
    get_inbox_agent: Query[GetInboxAgentInput, InboxAgentSettings],
    list_inbox_labels: Query[ListInboxLabelsInput, InboxLabelList],
    get_inbox_thread: Query[GetInboxThreadInput, InboxThreadReference],
    get_domain_claim: Query[GetDomainClaimInput, DomainClaim],
    list_inbox_threads: Query[ListInboxThreadsInput, InboxThreadPage],
    search_inbox_threads: Query[SearchInboxThreadsInput, InboxThreadPage],
    list_inbox_thread_emails: Query[ListInboxThreadEmailsInput, InboxThreadEmailPage],
    get_inbox_thread_email: Query[GetInboxThreadEmailInput, InboxThreadEmail],
    list_inbox_drafts: Query[ListInboxDraftsInput, InboxDraftPage],
    get_inbox_draft: Query[GetInboxDraftInput, InboxDraft],
    list_broadcast_recipients: Query[ListBroadcastRecipientsInput, BroadcastRecipientPage],
    get_contact_property: Query[GetContactPropertyInput, ContactProperty],
    list_contact_properties: Query[ListContactPropertiesInput, ContactPropertyPage],
    get_event: Query[GetEventInput, Event],
    list_events: Query[ListEventsInput, EventPage],
    get_usage: Query[GetUsageInput, AccountUsage],
    get_email_metrics: Query[GetEmailMetricsInput, EmailMetrics],
    delete_contact: Mutation[DeleteContactInput, DeletedContact],
    delete_domain: Mutation[DeleteDomainInput, DeletedDomain],
    delete_topic: Mutation[DeleteTopicInput, DeletedTopic],
    delete_segment: Mutation[DeleteSegmentInput, DeletedSegment],
    delete_contact_property: Mutation[DeleteContactPropertyInput, DeletedContactProperty],
    delete_broadcast: Mutation[DeleteBroadcastInput, DeletedBroadcast],
    delete_template: Mutation[DeleteTemplateInput, DeletedTemplate],
    delete_suppression: Mutation[DeleteSuppressionInput, DeletedSuppression],
    delete_webhook: Mutation[DeleteWebhookInput, DeletedWebhook],
    delete_event: Mutation[DeleteEventInput, DeletedEvent],
    delete_automation: Mutation[DeleteAutomationInput, DeletedAutomation],
    delete_inbox: Mutation[DeleteInboxInput, DeletedInbox],
    delete_inbox_label: Mutation[DeleteInboxLabelInput, DeletedInboxLabel],
    delete_inbox_thread: Mutation[DeleteInboxThreadInput, DeletedInboxThread],
    delete_inbox_draft: Mutation[DeleteInboxDraftInput, DeletedInboxDraft],
    stop_automation: Mutation[StopAutomationInput, AutomationStatus],
    publish_template: Mutation[PublishTemplateInput, TemplateReference],
    cancel_broadcast: Mutation[CancelBroadcastInput, BroadcastReference],
    verify_domain: Mutation[VerifyDomainInput, DomainReference],
    cancel_scheduled_email: Mutation[CancelScheduledEmailInput, EmailReference],
    verify_domain_claim: Mutation[VerifyDomainClaimInput, DomainClaim],
    add_contact_to_segment: Mutation[ContactSegmentInput, ContactSegmentReference],
    remove_contact_from_segment: Mutation[ContactSegmentInput, RemovedContactSegment],
    update_contact: Mutation[UpdateContactInput, ContactReference],
    update_domain: Mutation[UpdateDomainInput, DomainReference],
    update_segment: Mutation[UpdateSegmentInput, SegmentReference],
    update_topic: Mutation[UpdateTopicInput, TopicReference],
    update_inbox_label: Mutation[UpdateInboxLabelInput, InboxLabelReference],
    update_inbox: Mutation[UpdateInboxInput, InboxReference],
    update_inbox_thread: Mutation[UpdateInboxThreadInput, InboxThreadReference],
    add_inbox_thread_labels: Mutation[ChangeInboxThreadLabelsInput, InboxThreadLabelList],
    set_inbox_thread_labels: Mutation[ChangeInboxThreadLabelsInput, InboxThreadLabelList],
    remove_inbox_thread_label: Mutation[RemoveInboxThreadLabelInput, InboxThreadLabelList],
    update_inbox_agent: Mutation[UpdateInboxAgentInput, InboxAgentReference],
    update_broadcast: Mutation[UpdateBroadcastInput, BroadcastReference],
    update_webhook: Mutation[UpdateWebhookInput, WebhookReference],
    update_inbox_draft: Mutation[UpdateInboxDraftInput, InboxDraftReference],
    update_event: Mutation[UpdateEventInput, EventReference],
    update_scheduled_email: Mutation[UpdateScheduledEmailInput, EmailReference],
    update_contact_property: Mutation[UpdateContactPropertyInput, ContactPropertyReference],
    update_contact_topics: Mutation[UpdateContactTopicsInput, UpdatedContactTopics],
    send_batch_emails: Mutation[SendBatchEmailsInput, SentEmailPage],
    update_template: Mutation[UpdateTemplateInput, TemplateReference],
    update_automation: Mutation[UpdateAutomationInput, AutomationReference],
    batch_remove_suppressions: Mutation[BatchRemoveSuppressionsInput, RemovedSuppressionBatch],
    reply_inbox_thread_email: Mutation[ReplyInboxThreadEmailInput, SentInboxThreadEmail],
    forward_inbox_thread_email: Mutation[ForwardInboxThreadEmailInput, SentInboxThreadEmail],
    create_inbox_draft: Mutation[CreateInboxDraftInput, InboxDraftReference],
    send_inbox_draft: Mutation[SendInboxDraftInput, SentInboxDraft],
    duplicate_automation: Mutation[DuplicateAutomationInput, AutomationReference],
    duplicate_broadcast: Mutation[DuplicateBroadcastInput, BroadcastReference],
    duplicate_template: Mutation[DuplicateTemplateInput, TemplateReference],
    replay_webhook_event: Mutation[ReplayWebhookEventInput, WebhookEvent],
    send_event: Mutation[SendEventInput, EventSendReference],
    create_contact: Mutation[CreateContactInput, ContactReference],
    create_inbox: Mutation[CreateInboxInput, InboxReference],
    create_suppression: Mutation[CreateSuppressionInput, SuppressionReference],
    batch_add_suppressions: Mutation[BatchAddSuppressionsInput, SuppressionBatch],
    send_broadcast: Mutation[SendBroadcastInput, BroadcastReference],
    create_domain: Mutation[CreateDomainInput, DomainReference],
    create_domain_claim: Mutation[CreateDomainClaimInput, DomainClaim],
    create_inbox_label: Mutation[CreateInboxLabelInput, InboxLabelReference],
    create_segment: Mutation[CreateSegmentInput, SegmentReference],
    create_topic: Mutation[CreateTopicInput, TopicReference],
    create_contact_property: Mutation[CreateContactPropertyInput, ContactPropertyReference],
    create_webhook: Mutation[CreateWebhookInput, WebhookReference],
    create_event: Mutation[CreateEventInput, EventReference],
    create_broadcast: Mutation[CreateBroadcastInput, BroadcastReference],
    create_template: Mutation[CreateTemplateInput, TemplateReference],
    create_automation: Mutation[CreateAutomationInput, AutomationReference],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, send_email, get_email, list_emails, get_topic, list_topics, list_email_attachments, get_email_attachment, list_received_emails, get_received_email, list_received_email_attachments, get_received_email_attachment, get_segment, list_segments, list_segment_contacts, list_contact_segments, get_contact_topics, list_contact_imports, get_contact_import, get_broadcast, list_broadcasts, list_broadcast_clicked_links, get_contact, list_contacts, get_domain, list_domains, list_logs, get_log, get_template, list_templates, list_suppressions, get_suppression, get_webhook, list_webhooks, list_webhook_events, get_webhook_event, list_webhook_event_attempts, get_automation, list_automations, list_automation_runs, get_automation_run, get_inbox, list_inboxes, get_inbox_agent, list_inbox_labels, get_inbox_thread, get_domain_claim, list_inbox_threads, search_inbox_threads, list_inbox_thread_emails, get_inbox_thread_email, list_inbox_drafts, get_inbox_draft, list_broadcast_recipients, get_contact_property, list_contact_properties, get_event, list_events, get_usage, get_email_metrics, delete_contact, delete_domain, delete_topic, delete_segment, delete_contact_property, delete_broadcast, delete_template, delete_suppression, delete_webhook, delete_event, delete_automation, delete_inbox, delete_inbox_label, delete_inbox_thread, delete_inbox_draft, stop_automation, publish_template, cancel_broadcast, verify_domain, cancel_scheduled_email, verify_domain_claim, add_contact_to_segment, remove_contact_from_segment, update_contact, update_domain, update_segment, update_topic, update_inbox_label, update_inbox, update_inbox_thread, add_inbox_thread_labels, set_inbox_thread_labels, remove_inbox_thread_label, update_inbox_agent, update_broadcast, update_webhook, update_inbox_draft, update_event, update_scheduled_email, update_contact_property, update_contact_topics, send_batch_emails, update_template, update_automation, batch_remove_suppressions, reply_inbox_thread_email, forward_inbox_thread_email, create_inbox_draft, send_inbox_draft, duplicate_automation, duplicate_broadcast, duplicate_template, replay_webhook_event, send_event, create_contact, create_inbox, create_suppression, batch_add_suppressions, send_broadcast, create_domain, create_domain_claim, create_inbox_label, create_segment, create_topic, create_contact_property, create_webhook, create_event, create_broadcast, create_template, create_automation)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.resend.connection')


class CredentialMaterialError(ValueError):
    "Stored Resend credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Resend stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Resend stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Resend credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Resend credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Resend connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Resend project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Resend project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.resend.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Resend configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Resend configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Resend configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Resend configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
