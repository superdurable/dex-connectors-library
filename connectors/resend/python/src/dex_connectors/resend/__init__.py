# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Resend email operations for Dex connector Steps."""

from .client import (
    CONNECTOR_ID,
    DEFECT,
    FOUND,
    GET_EMAIL_DEFINITION,
    INVALID_RESPONSE,
    NOT_FOUND,
    PROVIDER_REJECTED,
    SEND_EMAIL_DEFINITION,
    SENT,
    Client,
    Config,
    Credentials,
    GetEmailOperation,
    SendEmailOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import AccountUsage as AccountUsage
from .models import AccountUsageEmails as AccountUsageEmails
from .models import Automation as Automation
from .models import AutomationConnection as AutomationConnection
from .models import AutomationPage as AutomationPage
from .models import AutomationReference as AutomationReference
from .models import AutomationRun as AutomationRun
from .models import AutomationRunPage as AutomationRunPage
from .models import AutomationStatus as AutomationStatus
from .models import AutomationStep as AutomationStep
from .models import BatchAddSuppressionsInput as BatchAddSuppressionsInput
from .models import BatchRemoveSuppressionsInput as BatchRemoveSuppressionsInput
from .models import Broadcast as Broadcast
from .models import BroadcastClickedLink as BroadcastClickedLink
from .models import BroadcastClickedLinkPage as BroadcastClickedLinkPage
from .models import BroadcastPage as BroadcastPage
from .models import BroadcastRecipient as BroadcastRecipient
from .models import BroadcastRecipientPage as BroadcastRecipientPage
from .models import BroadcastReference as BroadcastReference
from .models import CancelBroadcastInput as CancelBroadcastInput
from .models import CancelScheduledEmailInput as CancelScheduledEmailInput
from .models import ChangeInboxThreadLabelsInput as ChangeInboxThreadLabelsInput
from .models import Contact as Contact
from .models import ContactImport as ContactImport
from .models import ContactImportCounts as ContactImportCounts
from .models import ContactImportPage as ContactImportPage
from .models import ContactPage as ContactPage
from .models import ContactProperty as ContactProperty
from .models import ContactPropertyPage as ContactPropertyPage
from .models import ContactPropertyReference as ContactPropertyReference
from .models import ContactReference as ContactReference
from .models import ContactSegmentInput as ContactSegmentInput
from .models import ContactSegmentReference as ContactSegmentReference
from .models import ContactTopic as ContactTopic
from .models import ContactTopicPage as ContactTopicPage
from .models import ContactTopicSubscription as ContactTopicSubscription
from .models import CreateAutomationInput as CreateAutomationInput
from .models import CreateBroadcastInput as CreateBroadcastInput
from .models import CreateContactInput as CreateContactInput
from .models import CreateContactPropertyInput as CreateContactPropertyInput
from .models import CreateDomainClaimInput as CreateDomainClaimInput
from .models import CreateDomainInput as CreateDomainInput
from .models import CreateEventInput as CreateEventInput
from .models import CreateInboxDraftInput as CreateInboxDraftInput
from .models import CreateInboxInput as CreateInboxInput
from .models import CreateInboxLabelInput as CreateInboxLabelInput
from .models import CreateSegmentInput as CreateSegmentInput
from .models import CreateSuppressionInput as CreateSuppressionInput
from .models import CreateTemplateInput as CreateTemplateInput
from .models import CreateTopicInput as CreateTopicInput
from .models import CreateWebhookInput as CreateWebhookInput
from .models import DeleteAutomationInput as DeleteAutomationInput
from .models import DeleteBroadcastInput as DeleteBroadcastInput
from .models import DeleteContactInput as DeleteContactInput
from .models import DeleteContactPropertyInput as DeleteContactPropertyInput
from .models import DeletedAutomation as DeletedAutomation
from .models import DeletedBroadcast as DeletedBroadcast
from .models import DeletedContact as DeletedContact
from .models import DeletedContactProperty as DeletedContactProperty
from .models import DeletedDomain as DeletedDomain
from .models import DeletedEvent as DeletedEvent
from .models import DeletedInbox as DeletedInbox
from .models import DeletedInboxDraft as DeletedInboxDraft
from .models import DeletedInboxLabel as DeletedInboxLabel
from .models import DeletedInboxThread as DeletedInboxThread
from .models import DeleteDomainInput as DeleteDomainInput
from .models import DeletedSegment as DeletedSegment
from .models import DeletedSuppression as DeletedSuppression
from .models import DeletedTemplate as DeletedTemplate
from .models import DeletedTopic as DeletedTopic
from .models import DeletedWebhook as DeletedWebhook
from .models import DeleteEventInput as DeleteEventInput
from .models import DeleteInboxDraftInput as DeleteInboxDraftInput
from .models import DeleteInboxInput as DeleteInboxInput
from .models import DeleteInboxLabelInput as DeleteInboxLabelInput
from .models import DeleteInboxThreadInput as DeleteInboxThreadInput
from .models import DeleteSegmentInput as DeleteSegmentInput
from .models import DeleteSuppressionInput as DeleteSuppressionInput
from .models import DeleteTemplateInput as DeleteTemplateInput
from .models import DeleteTopicInput as DeleteTopicInput
from .models import DeleteWebhookInput as DeleteWebhookInput
from .models import Domain as Domain
from .models import DomainClaim as DomainClaim
from .models import DomainClaimRecord as DomainClaimRecord
from .models import DomainPage as DomainPage
from .models import DomainReference as DomainReference
from .models import DuplicateAutomationInput as DuplicateAutomationInput
from .models import DuplicateBroadcastInput as DuplicateBroadcastInput
from .models import DuplicateTemplateInput as DuplicateTemplateInput
from .models import Email, GetEmailInput, SendEmailInput, SentEmail
from .models import EmailAttachment as EmailAttachment
from .models import EmailAttachmentPage as EmailAttachmentPage
from .models import EmailMetrics as EmailMetrics
from .models import EmailPage as EmailPage
from .models import EmailReference as EmailReference
from .models import Event as Event
from .models import EventPage as EventPage
from .models import EventReference as EventReference
from .models import EventSendReference as EventSendReference
from .models import ForwardInboxThreadEmailInput as ForwardInboxThreadEmailInput
from .models import GetAutomationInput as GetAutomationInput
from .models import GetAutomationRunInput as GetAutomationRunInput
from .models import GetBroadcastInput as GetBroadcastInput
from .models import GetContactImportInput as GetContactImportInput
from .models import GetContactInput as GetContactInput
from .models import GetContactPropertyInput as GetContactPropertyInput
from .models import GetContactTopicsInput as GetContactTopicsInput
from .models import GetDomainClaimInput as GetDomainClaimInput
from .models import GetDomainInput as GetDomainInput
from .models import GetEmailAttachmentInput as GetEmailAttachmentInput
from .models import GetEmailMetricsInput as GetEmailMetricsInput
from .models import GetEventInput as GetEventInput
from .models import GetInboxAgentInput as GetInboxAgentInput
from .models import GetInboxDraftInput as GetInboxDraftInput
from .models import GetInboxInput as GetInboxInput
from .models import GetInboxThreadEmailInput as GetInboxThreadEmailInput
from .models import GetInboxThreadInput as GetInboxThreadInput
from .models import GetLogInput as GetLogInput
from .models import GetReceivedEmailAttachmentInput as GetReceivedEmailAttachmentInput
from .models import GetReceivedEmailInput as GetReceivedEmailInput
from .models import GetSegmentInput as GetSegmentInput
from .models import GetSuppressionInput as GetSuppressionInput
from .models import GetTemplateInput as GetTemplateInput
from .models import GetTopicInput as GetTopicInput
from .models import GetUsageInput as GetUsageInput
from .models import GetWebhookEventInput as GetWebhookEventInput
from .models import GetWebhookInput as GetWebhookInput
from .models import Inbox as Inbox
from .models import InboxAgentReference as InboxAgentReference
from .models import InboxAgentSettings as InboxAgentSettings
from .models import InboxDraft as InboxDraft
from .models import InboxDraftPage as InboxDraftPage
from .models import InboxDraftReference as InboxDraftReference
from .models import InboxLabel as InboxLabel
from .models import InboxLabelList as InboxLabelList
from .models import InboxLabelReference as InboxLabelReference
from .models import InboxPage as InboxPage
from .models import InboxReference as InboxReference
from .models import InboxThread as InboxThread
from .models import InboxThreadEmail as InboxThreadEmail
from .models import InboxThreadEmailPage as InboxThreadEmailPage
from .models import InboxThreadLabelList as InboxThreadLabelList
from .models import InboxThreadPage as InboxThreadPage
from .models import InboxThreadReference as InboxThreadReference
from .models import ListAutomationRunsInput as ListAutomationRunsInput
from .models import ListAutomationsInput as ListAutomationsInput
from .models import ListBroadcastClickedLinksInput as ListBroadcastClickedLinksInput
from .models import ListBroadcastRecipientsInput as ListBroadcastRecipientsInput
from .models import ListBroadcastsInput as ListBroadcastsInput
from .models import ListContactImportsInput as ListContactImportsInput
from .models import ListContactPropertiesInput as ListContactPropertiesInput
from .models import ListContactSegmentsInput as ListContactSegmentsInput
from .models import ListContactsInput as ListContactsInput
from .models import ListDomainsInput as ListDomainsInput
from .models import ListEmailAttachmentsInput as ListEmailAttachmentsInput
from .models import ListEmailsInput as ListEmailsInput
from .models import ListEventsInput as ListEventsInput
from .models import ListInboxDraftsInput as ListInboxDraftsInput
from .models import ListInboxesInput as ListInboxesInput
from .models import ListInboxLabelsInput as ListInboxLabelsInput
from .models import ListInboxThreadEmailsInput as ListInboxThreadEmailsInput
from .models import ListInboxThreadsInput as ListInboxThreadsInput
from .models import ListLogsInput as ListLogsInput
from .models import ListReceivedEmailAttachmentsInput as ListReceivedEmailAttachmentsInput
from .models import ListReceivedEmailsInput as ListReceivedEmailsInput
from .models import ListSegmentContactsInput as ListSegmentContactsInput
from .models import ListSegmentsInput as ListSegmentsInput
from .models import ListSuppressionsInput as ListSuppressionsInput
from .models import ListTemplatesInput as ListTemplatesInput
from .models import ListTopicsInput as ListTopicsInput
from .models import ListWebhookEventAttemptsInput as ListWebhookEventAttemptsInput
from .models import ListWebhookEventsInput as ListWebhookEventsInput
from .models import ListWebhooksInput as ListWebhooksInput
from .models import PublishTemplateInput as PublishTemplateInput
from .models import ReceivedEmail as ReceivedEmail
from .models import ReceivedEmailPage as ReceivedEmailPage
from .models import RemovedContactSegment as RemovedContactSegment
from .models import RemovedSuppressionBatch as RemovedSuppressionBatch
from .models import RemoveInboxThreadLabelInput as RemoveInboxThreadLabelInput
from .models import ReplayWebhookEventInput as ReplayWebhookEventInput
from .models import ReplyInboxThreadEmailInput as ReplyInboxThreadEmailInput
from .models import RequestLog as RequestLog
from .models import RequestLogPage as RequestLogPage
from .models import SearchInboxThreadsInput as SearchInboxThreadsInput
from .models import Segment as Segment
from .models import SegmentPage as SegmentPage
from .models import SegmentReference as SegmentReference
from .models import SendBatchEmailsInput as SendBatchEmailsInput
from .models import SendBroadcastInput as SendBroadcastInput
from .models import SendEventInput as SendEventInput
from .models import SendInboxDraftInput as SendInboxDraftInput
from .models import SentEmailPage as SentEmailPage
from .models import SentInboxDraft as SentInboxDraft
from .models import SentInboxThreadEmail as SentInboxThreadEmail
from .models import StopAutomationInput as StopAutomationInput
from .models import Suppression as Suppression
from .models import SuppressionBatch as SuppressionBatch
from .models import SuppressionPage as SuppressionPage
from .models import SuppressionReference as SuppressionReference
from .models import Template as Template
from .models import TemplatePage as TemplatePage
from .models import TemplateReference as TemplateReference
from .models import TemplateVariable as TemplateVariable
from .models import Topic as Topic
from .models import TopicPage as TopicPage
from .models import TopicReference as TopicReference
from .models import UpdateAutomationInput as UpdateAutomationInput
from .models import UpdateBroadcastInput as UpdateBroadcastInput
from .models import UpdateContactInput as UpdateContactInput
from .models import UpdateContactPropertyInput as UpdateContactPropertyInput
from .models import UpdateContactTopicsInput as UpdateContactTopicsInput
from .models import UpdatedContactTopics as UpdatedContactTopics
from .models import UpdateDomainInput as UpdateDomainInput
from .models import UpdateEventInput as UpdateEventInput
from .models import UpdateInboxAgentInput as UpdateInboxAgentInput
from .models import UpdateInboxDraftInput as UpdateInboxDraftInput
from .models import UpdateInboxInput as UpdateInboxInput
from .models import UpdateInboxLabelInput as UpdateInboxLabelInput
from .models import UpdateInboxThreadInput as UpdateInboxThreadInput
from .models import UpdateScheduledEmailInput as UpdateScheduledEmailInput
from .models import UpdateSegmentInput as UpdateSegmentInput
from .models import UpdateTemplateInput as UpdateTemplateInput
from .models import UpdateTopicInput as UpdateTopicInput
from .models import UpdateWebhookInput as UpdateWebhookInput
from .models import UsageCounters as UsageCounters
from .models import VerifyDomainClaimInput as VerifyDomainClaimInput
from .models import VerifyDomainInput as VerifyDomainInput
from .models import Webhook as Webhook
from .models import WebhookEvent as WebhookEvent
from .models import WebhookEventAttempt as WebhookEventAttempt
from .models import WebhookEventAttemptPage as WebhookEventAttemptPage
from .models import WebhookEventPage as WebhookEventPage
from .models import WebhookPage as WebhookPage
from .models import WebhookReference as WebhookReference
from .steps import new_add_contact_to_segment_step as new_add_contact_to_segment_step
from .steps import new_add_inbox_thread_labels_step as new_add_inbox_thread_labels_step
from .steps import new_batch_add_suppressions_step as new_batch_add_suppressions_step
from .steps import new_batch_remove_suppressions_step as new_batch_remove_suppressions_step
from .steps import new_cancel_broadcast_step as new_cancel_broadcast_step
from .steps import new_cancel_scheduled_email_step as new_cancel_scheduled_email_step
from .steps import new_create_automation_step as new_create_automation_step
from .steps import new_create_broadcast_step as new_create_broadcast_step
from .steps import new_create_contact_property_step as new_create_contact_property_step
from .steps import new_create_contact_step as new_create_contact_step
from .steps import new_create_domain_claim_step as new_create_domain_claim_step
from .steps import new_create_domain_step as new_create_domain_step
from .steps import new_create_event_step as new_create_event_step
from .steps import new_create_inbox_draft_step as new_create_inbox_draft_step
from .steps import new_create_inbox_label_step as new_create_inbox_label_step
from .steps import new_create_inbox_step as new_create_inbox_step
from .steps import new_create_segment_step as new_create_segment_step
from .steps import new_create_suppression_step as new_create_suppression_step
from .steps import new_create_template_step as new_create_template_step
from .steps import new_create_topic_step as new_create_topic_step
from .steps import new_create_webhook_step as new_create_webhook_step
from .steps import new_delete_automation_step as new_delete_automation_step
from .steps import new_delete_broadcast_step as new_delete_broadcast_step
from .steps import new_delete_contact_property_step as new_delete_contact_property_step
from .steps import new_delete_contact_step as new_delete_contact_step
from .steps import new_delete_domain_step as new_delete_domain_step
from .steps import new_delete_event_step as new_delete_event_step
from .steps import new_delete_inbox_draft_step as new_delete_inbox_draft_step
from .steps import new_delete_inbox_label_step as new_delete_inbox_label_step
from .steps import new_delete_inbox_step as new_delete_inbox_step
from .steps import new_delete_inbox_thread_step as new_delete_inbox_thread_step
from .steps import new_delete_segment_step as new_delete_segment_step
from .steps import new_delete_suppression_step as new_delete_suppression_step
from .steps import new_delete_template_step as new_delete_template_step
from .steps import new_delete_topic_step as new_delete_topic_step
from .steps import new_delete_webhook_step as new_delete_webhook_step
from .steps import new_duplicate_automation_step as new_duplicate_automation_step
from .steps import new_duplicate_broadcast_step as new_duplicate_broadcast_step
from .steps import new_duplicate_template_step as new_duplicate_template_step
from .steps import new_forward_inbox_thread_email_step as new_forward_inbox_thread_email_step
from .steps import new_get_automation_run_step as new_get_automation_run_step
from .steps import new_get_automation_step as new_get_automation_step
from .steps import new_get_broadcast_step as new_get_broadcast_step
from .steps import new_get_contact_import_step as new_get_contact_import_step
from .steps import new_get_contact_property_step as new_get_contact_property_step
from .steps import new_get_contact_step as new_get_contact_step
from .steps import new_get_contact_topics_step as new_get_contact_topics_step
from .steps import new_get_domain_claim_step as new_get_domain_claim_step
from .steps import new_get_domain_step as new_get_domain_step
from .steps import new_get_email_attachment_step as new_get_email_attachment_step
from .steps import new_get_email_metrics_step as new_get_email_metrics_step
from .steps import new_get_email_step, new_send_email_step
from .steps import new_get_event_step as new_get_event_step
from .steps import new_get_inbox_agent_step as new_get_inbox_agent_step
from .steps import new_get_inbox_draft_step as new_get_inbox_draft_step
from .steps import new_get_inbox_step as new_get_inbox_step
from .steps import new_get_inbox_thread_email_step as new_get_inbox_thread_email_step
from .steps import new_get_inbox_thread_step as new_get_inbox_thread_step
from .steps import new_get_log_step as new_get_log_step
from .steps import new_get_received_email_attachment_step as new_get_received_email_attachment_step
from .steps import new_get_received_email_step as new_get_received_email_step
from .steps import new_get_segment_step as new_get_segment_step
from .steps import new_get_suppression_step as new_get_suppression_step
from .steps import new_get_template_step as new_get_template_step
from .steps import new_get_topic_step as new_get_topic_step
from .steps import new_get_usage_step as new_get_usage_step
from .steps import new_get_webhook_event_step as new_get_webhook_event_step
from .steps import new_get_webhook_step as new_get_webhook_step
from .steps import new_list_automation_runs_step as new_list_automation_runs_step
from .steps import new_list_automations_step as new_list_automations_step
from .steps import new_list_broadcast_clicked_links_step as new_list_broadcast_clicked_links_step
from .steps import new_list_broadcast_recipients_step as new_list_broadcast_recipients_step
from .steps import new_list_broadcasts_step as new_list_broadcasts_step
from .steps import new_list_contact_imports_step as new_list_contact_imports_step
from .steps import new_list_contact_properties_step as new_list_contact_properties_step
from .steps import new_list_contact_segments_step as new_list_contact_segments_step
from .steps import new_list_contacts_step as new_list_contacts_step
from .steps import new_list_domains_step as new_list_domains_step
from .steps import new_list_email_attachments_step as new_list_email_attachments_step
from .steps import new_list_emails_step as new_list_emails_step
from .steps import new_list_events_step as new_list_events_step
from .steps import new_list_inbox_drafts_step as new_list_inbox_drafts_step
from .steps import new_list_inbox_labels_step as new_list_inbox_labels_step
from .steps import new_list_inbox_thread_emails_step as new_list_inbox_thread_emails_step
from .steps import new_list_inbox_threads_step as new_list_inbox_threads_step
from .steps import new_list_inboxes_step as new_list_inboxes_step
from .steps import new_list_logs_step as new_list_logs_step
from .steps import new_list_received_email_attachments_step as new_list_received_email_attachments_step
from .steps import new_list_received_emails_step as new_list_received_emails_step
from .steps import new_list_segment_contacts_step as new_list_segment_contacts_step
from .steps import new_list_segments_step as new_list_segments_step
from .steps import new_list_suppressions_step as new_list_suppressions_step
from .steps import new_list_templates_step as new_list_templates_step
from .steps import new_list_topics_step as new_list_topics_step
from .steps import new_list_webhook_event_attempts_step as new_list_webhook_event_attempts_step
from .steps import new_list_webhook_events_step as new_list_webhook_events_step
from .steps import new_list_webhooks_step as new_list_webhooks_step
from .steps import new_publish_template_step as new_publish_template_step
from .steps import new_remove_contact_from_segment_step as new_remove_contact_from_segment_step
from .steps import new_remove_inbox_thread_label_step as new_remove_inbox_thread_label_step
from .steps import new_replay_webhook_event_step as new_replay_webhook_event_step
from .steps import new_reply_inbox_thread_email_step as new_reply_inbox_thread_email_step
from .steps import new_search_inbox_threads_step as new_search_inbox_threads_step
from .steps import new_send_batch_emails_step as new_send_batch_emails_step
from .steps import new_send_broadcast_step as new_send_broadcast_step
from .steps import new_send_event_step as new_send_event_step
from .steps import new_send_inbox_draft_step as new_send_inbox_draft_step
from .steps import new_set_inbox_thread_labels_step as new_set_inbox_thread_labels_step
from .steps import new_stop_automation_step as new_stop_automation_step
from .steps import new_update_automation_step as new_update_automation_step
from .steps import new_update_broadcast_step as new_update_broadcast_step
from .steps import new_update_contact_property_step as new_update_contact_property_step
from .steps import new_update_contact_step as new_update_contact_step
from .steps import new_update_contact_topics_step as new_update_contact_topics_step
from .steps import new_update_domain_step as new_update_domain_step
from .steps import new_update_event_step as new_update_event_step
from .steps import new_update_inbox_agent_step as new_update_inbox_agent_step
from .steps import new_update_inbox_draft_step as new_update_inbox_draft_step
from .steps import new_update_inbox_label_step as new_update_inbox_label_step
from .steps import new_update_inbox_step as new_update_inbox_step
from .steps import new_update_inbox_thread_step as new_update_inbox_thread_step
from .steps import new_update_scheduled_email_step as new_update_scheduled_email_step
from .steps import new_update_segment_step as new_update_segment_step
from .steps import new_update_template_step as new_update_template_step
from .steps import new_update_topic_step as new_update_topic_step
from .steps import new_update_webhook_step as new_update_webhook_step
from .steps import new_verify_domain_claim_step as new_verify_domain_claim_step
from .steps import new_verify_domain_step as new_verify_domain_step

__all__ = [
    "Automation",
    "AutomationPage",
    "AutomationRun",
    "AutomationRunPage",
    "Broadcast",
    "BroadcastClickedLink",
    "BroadcastClickedLinkPage",
    "BroadcastPage",
    "Contact",
    "ContactImport",
    "ContactImportCounts",
    "ContactImportPage",
    "ContactPage",
    "ContactTopic",
    "ContactTopicPage",
    "Domain",
    "DomainClaim",
    "DomainClaimRecord",
    "DomainPage",
    "EmailAttachment",
    "EmailAttachmentPage",
    "EmailPage",
    "GetAutomationInput",
    "GetAutomationRunInput",
    "GetBroadcastInput",
    "GetContactImportInput",
    "GetContactInput",
    "GetContactTopicsInput",
    "GetDomainClaimInput",
    "GetDomainInput",
    "GetEmailAttachmentInput",
    "GetInboxAgentInput",
    "GetInboxInput",
    "GetInboxThreadInput",
    "ListInboxThreadsInput",
    "SearchInboxThreadsInput",
    "ListInboxThreadEmailsInput",
    "GetInboxThreadEmailInput",
    "ListInboxDraftsInput",
    "GetInboxDraftInput",
    "ListBroadcastRecipientsInput",
    "InboxThread",
    "InboxThreadPage",
    "InboxThreadEmail",
    "InboxThreadEmailPage",
    "InboxDraft",
    "InboxDraftPage",
    "BroadcastRecipient",
    "BroadcastRecipientPage",
    "new_list_inbox_threads_step",
    "new_search_inbox_threads_step",
    "new_list_inbox_thread_emails_step",
    "new_get_inbox_thread_email_step",
    "new_list_inbox_drafts_step",
    "new_get_inbox_draft_step",
    "new_list_broadcast_recipients_step",
    "GetContactPropertyInput",
    "ListContactPropertiesInput",
    "GetEventInput",
    "ListEventsInput",
    "ContactProperty",
    "ContactPropertyPage",
    "Event",
    "EventPage",
    "new_get_contact_property_step",
    "new_list_contact_properties_step",
    "new_get_event_step",
    "new_list_events_step",
    "GetUsageInput",
    "GetEmailMetricsInput",
    "AccountUsage",
    "EmailMetrics",
    "AccountUsageEmails",
    "UsageCounters",
    "new_get_usage_step",
    "new_get_email_metrics_step",
    "DeleteContactInput",
    "DeleteDomainInput",
    "DeleteTopicInput",
    "DeleteSegmentInput",
    "DeleteContactPropertyInput",
    "DeleteBroadcastInput",
    "DeleteTemplateInput",
    "DeleteSuppressionInput",
    "DeleteWebhookInput",
    "DeleteEventInput",
    "DeleteAutomationInput",
    "DeleteInboxInput",
    "DeleteInboxLabelInput",
    "DeleteInboxThreadInput",
    "DeleteInboxDraftInput",
    "DeletedContact",
    "DeletedDomain",
    "DeletedTopic",
    "DeletedSegment",
    "DeletedContactProperty",
    "DeletedBroadcast",
    "DeletedTemplate",
    "DeletedSuppression",
    "DeletedWebhook",
    "DeletedEvent",
    "DeletedAutomation",
    "DeletedInbox",
    "DeletedInboxLabel",
    "DeletedInboxThread",
    "DeletedInboxDraft",
    "new_delete_contact_step",
    "new_delete_domain_step",
    "new_delete_topic_step",
    "new_delete_segment_step",
    "new_delete_contact_property_step",
    "new_delete_broadcast_step",
    "new_delete_template_step",
    "new_delete_suppression_step",
    "new_delete_webhook_step",
    "new_delete_event_step",
    "new_delete_automation_step",
    "new_delete_inbox_step",
    "new_delete_inbox_label_step",
    "new_delete_inbox_thread_step",
    "new_delete_inbox_draft_step",
    "StopAutomationInput",
    "PublishTemplateInput",
    "CancelBroadcastInput",
    "VerifyDomainInput",
    "CancelScheduledEmailInput",
    "VerifyDomainClaimInput",
    "AutomationStatus",
    "TemplateReference",
    "BroadcastReference",
    "DomainReference",
    "EmailReference",
    "new_stop_automation_step",
    "new_publish_template_step",
    "new_cancel_broadcast_step",
    "new_verify_domain_step",
    "new_cancel_scheduled_email_step",
    "new_verify_domain_claim_step",
    "ContactSegmentInput",
    "ContactSegmentReference",
    "RemovedContactSegment",
    "new_add_contact_to_segment_step",
    "new_remove_contact_from_segment_step",
    "UpdateContactInput",
    "UpdateDomainInput",
    "UpdateSegmentInput",
    "UpdateTopicInput",
    "UpdateInboxLabelInput",
    "ContactReference",
    "SegmentReference",
    "TopicReference",
    "InboxLabelReference",
    "new_update_contact_step",
    "new_update_domain_step",
    "new_update_segment_step",
    "new_update_topic_step",
    "new_update_inbox_label_step",
    "UpdateInboxInput",
    "InboxReference",
    "new_update_inbox_step",
    "UpdateInboxThreadInput",
    "ChangeInboxThreadLabelsInput",
    "RemoveInboxThreadLabelInput",
    "InboxThreadLabelList",
    "new_update_inbox_thread_step",
    "new_add_inbox_thread_labels_step",
    "new_set_inbox_thread_labels_step",
    "new_remove_inbox_thread_label_step",
    "UpdateInboxAgentInput",
    "InboxAgentReference",
    "new_update_inbox_agent_step",
    "UpdateBroadcastInput",
    "UpdateWebhookInput",
    "UpdateInboxDraftInput",
    "WebhookReference",
    "InboxDraftReference",
    "new_update_broadcast_step",
    "new_update_webhook_step",
    "new_update_inbox_draft_step",
    "UpdateEventInput",
    "EventReference",
    "new_update_event_step",
    "UpdateScheduledEmailInput",
    "UpdateContactPropertyInput",
    "ContactPropertyReference",
    "new_update_scheduled_email_step",
    "new_update_contact_property_step",
    "ContactTopicSubscription",
    "UpdateContactTopicsInput",
    "UpdatedContactTopics",
    "new_update_contact_topics_step",
    "UpdateTemplateInput",
    "UpdateAutomationInput",
    "BatchRemoveSuppressionsInput",
    "AutomationReference",
    "RemovedSuppressionBatch",
    "TemplateVariable",
    "AutomationStep",
    "AutomationConnection",
    "new_update_template_step",
    "new_update_automation_step",
    "new_batch_remove_suppressions_step",
    "ReplyInboxThreadEmailInput",
    "ForwardInboxThreadEmailInput",
    "CreateInboxDraftInput",
    "SendInboxDraftInput",
    "SentInboxThreadEmail",
    "SentInboxDraft",
    "new_reply_inbox_thread_email_step",
    "new_forward_inbox_thread_email_step",
    "new_create_inbox_draft_step",
    "new_send_inbox_draft_step",
    "DuplicateAutomationInput",
    "DuplicateBroadcastInput",
    "DuplicateTemplateInput",
    "ReplayWebhookEventInput",
    "SendEventInput",
    "EventSendReference",
    "new_duplicate_automation_step",
    "new_duplicate_broadcast_step",
    "new_duplicate_template_step",
    "new_replay_webhook_event_step",
    "new_send_event_step",
    "CreateContactInput",
    "CreateInboxInput",
    "CreateSuppressionInput",
    "BatchAddSuppressionsInput",
    "SendBroadcastInput",
    "SuppressionReference",
    "SuppressionBatch",
    "new_create_contact_step",
    "new_create_inbox_step",
    "new_create_suppression_step",
    "new_batch_add_suppressions_step",
    "new_send_broadcast_step",
    "CreateDomainInput",
    "CreateDomainClaimInput",
    "CreateInboxLabelInput",
    "CreateSegmentInput",
    "CreateTopicInput",
    "CreateContactPropertyInput",
    "new_create_domain_step",
    "new_create_domain_claim_step",
    "new_create_inbox_label_step",
    "new_create_segment_step",
    "new_create_topic_step",
    "new_create_contact_property_step",
    "CreateWebhookInput",
    "new_create_webhook_step",
    "CreateEventInput",
    "new_create_event_step",
    "CreateBroadcastInput",
    "CreateTemplateInput",
    "CreateAutomationInput",
    "new_create_broadcast_step",
    "new_create_template_step",
    "new_create_automation_step",
    "GetLogInput",
    "GetReceivedEmailAttachmentInput",
    "GetReceivedEmailInput",
    "GetSegmentInput",
    "GetSuppressionInput",
    "GetTemplateInput",
    "GetTopicInput",
    "GetWebhookEventInput",
    "GetWebhookInput",
    "Inbox",
    "InboxAgentSettings",
    "InboxLabel",
    "InboxLabelList",
    "InboxPage",
    "InboxThreadReference",
    "ListAutomationRunsInput",
    "ListAutomationsInput",
    "ListBroadcastClickedLinksInput",
    "ListBroadcastsInput",
    "ListContactImportsInput",
    "ListContactSegmentsInput",
    "ListContactsInput",
    "ListDomainsInput",
    "ListEmailAttachmentsInput",
    "ListEmailsInput",
    "ListInboxLabelsInput",
    "ListInboxesInput",
    "ListLogsInput",
    "ListReceivedEmailAttachmentsInput",
    "ListReceivedEmailsInput",
    "ListSegmentContactsInput",
    "ListSegmentsInput",
    "ListSuppressionsInput",
    "ListTemplatesInput",
    "ListTopicsInput",
    "ListWebhookEventAttemptsInput",
    "ListWebhookEventsInput",
    "ListWebhooksInput",
    "ReceivedEmail",
    "ReceivedEmailPage",
    "RequestLog",
    "RequestLogPage",
    "Segment",
    "SegmentPage",
    "Suppression",
    "SuppressionPage",
    "Template",
    "TemplatePage",
    "Topic",
    "TopicPage",
    "Webhook",
    "WebhookEvent",
    "WebhookEventAttempt",
    "WebhookEventAttemptPage",
    "WebhookEventPage",
    "WebhookPage",
    "new_get_automation_run_step",
    "new_get_automation_step",
    "new_get_broadcast_step",
    "new_get_contact_import_step",
    "new_get_contact_step",
    "new_get_contact_topics_step",
    "new_get_domain_claim_step",
    "new_get_domain_step",
    "new_get_email_attachment_step",
    "new_get_inbox_agent_step",
    "new_get_inbox_step",
    "new_get_inbox_thread_step",
    "new_get_log_step",
    "new_get_received_email_attachment_step",
    "new_get_received_email_step",
    "new_get_segment_step",
    "new_get_suppression_step",
    "new_get_template_step",
    "new_get_topic_step",
    "new_get_webhook_event_step",
    "new_get_webhook_step",
    "new_list_automation_runs_step",
    "new_list_automations_step",
    "new_list_broadcast_clicked_links_step",
    "new_list_broadcasts_step",
    "new_list_contact_imports_step",
    "new_list_contact_segments_step",
    "new_list_contacts_step",
    "new_list_domains_step",
    "new_list_email_attachments_step",
    "new_list_emails_step",
    "new_list_inbox_labels_step",
    "new_list_inboxes_step",
    "new_list_logs_step",
    "new_list_received_email_attachments_step",
    "new_list_received_emails_step",
    "new_list_segment_contacts_step",
    "new_list_segments_step",
    "new_list_suppressions_step",
    "new_list_templates_step",
    "new_list_topics_step",
    "new_list_webhook_event_attempts_step",
    "new_list_webhook_events_step",
    "new_list_webhooks_step",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "Email",
    "GetEmailInput",
    "GetEmailOperation",
    "SendEmailInput",
    "SendEmailOperation",
    "SentEmail",
    "new_connection",
    "new_connection_with_operations",
    "new_get_email_step",
    "new_project_connection",
    "SendBatchEmailsInput",
    "SentEmailPage",
    "new_send_batch_emails_step",
    "new_send_email_step",
    "CONNECTOR_ID",
    "DEFECT",
    "FOUND",
    "GET_EMAIL_DEFINITION",
    "INVALID_RESPONSE",
    "NOT_FOUND",
    "PROVIDER_REJECTED",
    "SEND_EMAIL_DEFINITION",
    "SENT",
]
