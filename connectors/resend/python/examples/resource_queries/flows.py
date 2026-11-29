# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Register the operation-specific Resend Flows under stable names."""

from typing import Any

import dex

from dex_connectors.resend import Connection

from .add_contact_to_segment import AddContactToSegmentFlow
from .add_inbox_thread_labels import AddInboxThreadLabelsFlow
from .batch_add_suppressions import BatchAddSuppressionsFlow
from .batch_remove_suppressions import BatchRemoveSuppressionsFlow
from .cancel_broadcast import CancelBroadcastFlow
from .cancel_scheduled_email import CancelScheduledEmailFlow
from .create_automation import CreateAutomationFlow
from .create_broadcast import CreateBroadcastFlow
from .create_contact import CreateContactFlow
from .create_contact_property import CreateContactPropertyFlow
from .create_domain import CreateDomainFlow
from .create_domain_claim import CreateDomainClaimFlow
from .create_event import CreateEventFlow
from .create_inbox import CreateInboxFlow
from .create_inbox_draft import CreateInboxDraftFlow
from .create_inbox_label import CreateInboxLabelFlow
from .create_segment import CreateSegmentFlow
from .create_suppression import CreateSuppressionFlow
from .create_template import CreateTemplateFlow
from .create_topic import CreateTopicFlow
from .create_webhook import CreateWebhookFlow
from .delete_automation import DeleteAutomationFlow
from .delete_broadcast import DeleteBroadcastFlow
from .delete_contact import DeleteContactFlow
from .delete_contact_property import DeleteContactPropertyFlow
from .delete_domain import DeleteDomainFlow
from .delete_event import DeleteEventFlow
from .delete_inbox import DeleteInboxFlow
from .delete_inbox_draft import DeleteInboxDraftFlow
from .delete_inbox_label import DeleteInboxLabelFlow
from .delete_inbox_thread import DeleteInboxThreadFlow
from .delete_segment import DeleteSegmentFlow
from .delete_suppression import DeleteSuppressionFlow
from .delete_template import DeleteTemplateFlow
from .delete_topic import DeleteTopicFlow
from .delete_webhook import DeleteWebhookFlow
from .duplicate_automation import DuplicateAutomationFlow
from .duplicate_broadcast import DuplicateBroadcastFlow
from .duplicate_template import DuplicateTemplateFlow
from .forward_inbox_thread_email import ForwardInboxThreadEmailFlow
from .get_automation import GetAutomationFlow
from .get_automation_run import GetAutomationRunFlow
from .get_broadcast import GetBroadcastFlow
from .get_contact import GetContactFlow
from .get_contact_import import GetContactImportFlow
from .get_contact_property import GetContactPropertyFlow
from .get_contact_topics import GetContactTopicsFlow
from .get_domain import GetDomainFlow
from .get_domain_claim import GetDomainClaimFlow
from .get_email import GetEmailFlow
from .get_email_attachment import GetEmailAttachmentFlow
from .get_email_metrics import GetEmailMetricsFlow
from .get_event import GetEventFlow
from .get_inbox import GetInboxFlow
from .get_inbox_agent import GetInboxAgentFlow
from .get_inbox_draft import GetInboxDraftFlow
from .get_inbox_thread import GetInboxThreadFlow
from .get_inbox_thread_email import GetInboxThreadEmailFlow
from .get_log import GetLogFlow
from .get_received_email import GetReceivedEmailFlow
from .get_received_email_attachment import GetReceivedEmailAttachmentFlow
from .get_segment import GetSegmentFlow
from .get_suppression import GetSuppressionFlow
from .get_template import GetTemplateFlow
from .get_topic import GetTopicFlow
from .get_usage import GetUsageFlow
from .get_webhook import GetWebhookFlow
from .get_webhook_event import GetWebhookEventFlow
from .list_automation_runs import ListAutomationRunsFlow
from .list_automations import ListAutomationsFlow
from .list_broadcast_clicked_links import ListBroadcastClickedLinksFlow
from .list_broadcast_recipients import ListBroadcastRecipientsFlow
from .list_broadcasts import ListBroadcastsFlow
from .list_contact_imports import ListContactImportsFlow
from .list_contact_properties import ListContactPropertiesFlow
from .list_contact_segments import ListContactSegmentsFlow
from .list_contacts import ListContactsFlow
from .list_domains import ListDomainsFlow
from .list_email_attachments import ListEmailAttachmentsFlow
from .list_emails import ListEmailsFlow
from .list_events import ListEventsFlow
from .list_inbox_drafts import ListInboxDraftsFlow
from .list_inbox_labels import ListInboxLabelsFlow
from .list_inbox_thread_emails import ListInboxThreadEmailsFlow
from .list_inbox_threads import ListInboxThreadsFlow
from .list_inboxes import ListInboxesFlow
from .list_logs import ListLogsFlow
from .list_received_email_attachments import ListReceivedEmailAttachmentsFlow
from .list_received_emails import ListReceivedEmailsFlow
from .list_segment_contacts import ListSegmentContactsFlow
from .list_segments import ListSegmentsFlow
from .list_suppressions import ListSuppressionsFlow
from .list_templates import ListTemplatesFlow
from .list_topics import ListTopicsFlow
from .list_webhook_event_attempts import ListWebhookEventAttemptsFlow
from .list_webhook_events import ListWebhookEventsFlow
from .list_webhooks import ListWebhooksFlow
from .publish_template import PublishTemplateFlow
from .remove_contact_from_segment import RemoveContactFromSegmentFlow
from .remove_inbox_thread_label import RemoveInboxThreadLabelFlow
from .replay_webhook_event import ReplayWebhookEventFlow
from .reply_inbox_thread_email import ReplyInboxThreadEmailFlow
from .search_inbox_threads import SearchInboxThreadsFlow
from .send_batch_emails import SendBatchEmailsFlow
from .send_broadcast import SendBroadcastFlow
from .send_event import SendEventFlow
from .send_inbox_draft import SendInboxDraftFlow
from .set_inbox_thread_labels import SetInboxThreadLabelsFlow
from .stop_automation import StopAutomationFlow
from .update_automation import UpdateAutomationFlow
from .update_broadcast import UpdateBroadcastFlow
from .update_contact import UpdateContactFlow
from .update_contact_property import UpdateContactPropertyFlow
from .update_contact_topics import UpdateContactTopicsFlow
from .update_domain import UpdateDomainFlow
from .update_event import UpdateEventFlow
from .update_inbox import UpdateInboxFlow
from .update_inbox_agent import UpdateInboxAgentFlow
from .update_inbox_draft import UpdateInboxDraftFlow
from .update_inbox_label import UpdateInboxLabelFlow
from .update_inbox_thread import UpdateInboxThreadFlow
from .update_scheduled_email import UpdateScheduledEmailFlow
from .update_segment import UpdateSegmentFlow
from .update_template import UpdateTemplateFlow
from .update_topic import UpdateTopicFlow
from .update_webhook import UpdateWebhookFlow
from .verify_domain import VerifyDomainFlow
from .verify_domain_claim import VerifyDomainClaimFlow


def resource_flows(connection: Connection) -> dict[str, dex.Flow[Any]]:
    """Bind the available resource Flows to the named Resend connection."""
    return {
        "getEmail": GetEmailFlow(connection),
        "listEmails": ListEmailsFlow(connection),
        "getTopic": GetTopicFlow(connection),
        "listTopics": ListTopicsFlow(connection),
        "listEmailAttachments": ListEmailAttachmentsFlow(connection),
        "getEmailAttachment": GetEmailAttachmentFlow(connection),
        "listReceivedEmails": ListReceivedEmailsFlow(connection),
        "getReceivedEmail": GetReceivedEmailFlow(connection),
        "listReceivedEmailAttachments": ListReceivedEmailAttachmentsFlow(connection),
        "getReceivedEmailAttachment": GetReceivedEmailAttachmentFlow(connection),
        "getSegment": GetSegmentFlow(connection),
        "listSegments": ListSegmentsFlow(connection),
        "listSegmentContacts": ListSegmentContactsFlow(connection),
        "listContactSegments": ListContactSegmentsFlow(connection),
        "getContactTopics": GetContactTopicsFlow(connection),
        "listContactImports": ListContactImportsFlow(connection),
        "getContactImport": GetContactImportFlow(connection),
        "getBroadcast": GetBroadcastFlow(connection),
        "listBroadcasts": ListBroadcastsFlow(connection),
        "listBroadcastClickedLinks": ListBroadcastClickedLinksFlow(connection),
        "getContact": GetContactFlow(connection),
        "listContacts": ListContactsFlow(connection),
        "getDomain": GetDomainFlow(connection),
        "listDomains": ListDomainsFlow(connection),
        "listLogs": ListLogsFlow(connection),
        "listInboxThreads": ListInboxThreadsFlow(connection),
        "searchInboxThreads": SearchInboxThreadsFlow(connection),
        "listInboxThreadEmails": ListInboxThreadEmailsFlow(connection),
        "getInboxThreadEmail": GetInboxThreadEmailFlow(connection),
        "listInboxDrafts": ListInboxDraftsFlow(connection),
        "getInboxDraft": GetInboxDraftFlow(connection),
        "listBroadcastRecipients": ListBroadcastRecipientsFlow(connection),
        "getContactProperty": GetContactPropertyFlow(connection),
        "listContactProperties": ListContactPropertiesFlow(connection),
        "getEvent": GetEventFlow(connection),
        "listEvents": ListEventsFlow(connection),
        "getUsage": GetUsageFlow(connection),
        "getEmailMetrics": GetEmailMetricsFlow(connection),
        "deleteContact": DeleteContactFlow(connection),
        "deleteDomain": DeleteDomainFlow(connection),
        "deleteTopic": DeleteTopicFlow(connection),
        "deleteSegment": DeleteSegmentFlow(connection),
        "deleteContactProperty": DeleteContactPropertyFlow(connection),
        "deleteBroadcast": DeleteBroadcastFlow(connection),
        "deleteTemplate": DeleteTemplateFlow(connection),
        "deleteSuppression": DeleteSuppressionFlow(connection),
        "deleteWebhook": DeleteWebhookFlow(connection),
        "deleteEvent": DeleteEventFlow(connection),
        "deleteAutomation": DeleteAutomationFlow(connection),
        "deleteInbox": DeleteInboxFlow(connection),
        "deleteInboxLabel": DeleteInboxLabelFlow(connection),
        "deleteInboxThread": DeleteInboxThreadFlow(connection),
        "deleteInboxDraft": DeleteInboxDraftFlow(connection),
        "stopAutomation": StopAutomationFlow(connection),
        "publishTemplate": PublishTemplateFlow(connection),
        "cancelBroadcast": CancelBroadcastFlow(connection),
        "verifyDomain": VerifyDomainFlow(connection),
        "cancelScheduledEmail": CancelScheduledEmailFlow(connection),
        "verifyDomainClaim": VerifyDomainClaimFlow(connection),
        "addContactToSegment": AddContactToSegmentFlow(connection),
        "removeContactFromSegment": RemoveContactFromSegmentFlow(connection),
        "updateContact": UpdateContactFlow(connection),
        "updateDomain": UpdateDomainFlow(connection),
        "updateSegment": UpdateSegmentFlow(connection),
        "updateTopic": UpdateTopicFlow(connection),
        "updateInboxLabel": UpdateInboxLabelFlow(connection),
        "updateInbox": UpdateInboxFlow(connection),
        "updateInboxThread": UpdateInboxThreadFlow(connection),
        "addInboxThreadLabels": AddInboxThreadLabelsFlow(connection),
        "setInboxThreadLabels": SetInboxThreadLabelsFlow(connection),
        "removeInboxThreadLabel": RemoveInboxThreadLabelFlow(connection),
        "updateInboxAgent": UpdateInboxAgentFlow(connection),
        "updateBroadcast": UpdateBroadcastFlow(connection),
        "updateWebhook": UpdateWebhookFlow(connection),
        "updateInboxDraft": UpdateInboxDraftFlow(connection),
        "sendBatchEmails": SendBatchEmailsFlow(connection),
        "updateEvent": UpdateEventFlow(connection),
        "updateScheduledEmail": UpdateScheduledEmailFlow(connection),
        "updateContactProperty": UpdateContactPropertyFlow(connection),
        "updateContactTopics": UpdateContactTopicsFlow(connection),
        "updateTemplate": UpdateTemplateFlow(connection),
        "updateAutomation": UpdateAutomationFlow(connection),
        "batchRemoveSuppressions": BatchRemoveSuppressionsFlow(connection),
        "replyInboxThreadEmail": ReplyInboxThreadEmailFlow(connection),
        "forwardInboxThreadEmail": ForwardInboxThreadEmailFlow(connection),
        "createInboxDraft": CreateInboxDraftFlow(connection),
        "sendInboxDraft": SendInboxDraftFlow(connection),
        "duplicateAutomation": DuplicateAutomationFlow(connection),
        "duplicateBroadcast": DuplicateBroadcastFlow(connection),
        "duplicateTemplate": DuplicateTemplateFlow(connection),
        "replayWebhookEvent": ReplayWebhookEventFlow(connection),
        "sendEvent": SendEventFlow(connection),
        "createContact": CreateContactFlow(connection),
        "createInbox": CreateInboxFlow(connection),
        "createSuppression": CreateSuppressionFlow(connection),
        "batchAddSuppressions": BatchAddSuppressionsFlow(connection),
        "sendBroadcast": SendBroadcastFlow(connection),
        "createDomain": CreateDomainFlow(connection),
        "createDomainClaim": CreateDomainClaimFlow(connection),
        "createInboxLabel": CreateInboxLabelFlow(connection),
        "createSegment": CreateSegmentFlow(connection),
        "createTopic": CreateTopicFlow(connection),
        "createContactProperty": CreateContactPropertyFlow(connection),
        "createWebhook": CreateWebhookFlow(connection),
        "createEvent": CreateEventFlow(connection),
        "createBroadcast": CreateBroadcastFlow(connection),
        "createTemplate": CreateTemplateFlow(connection),
        "createAutomation": CreateAutomationFlow(connection),
        "getLog": GetLogFlow(connection),
        "getTemplate": GetTemplateFlow(connection),
        "listTemplates": ListTemplatesFlow(connection),
        "listSuppressions": ListSuppressionsFlow(connection),
        "getSuppression": GetSuppressionFlow(connection),
        "getWebhook": GetWebhookFlow(connection),
        "listWebhooks": ListWebhooksFlow(connection),
        "listWebhookEvents": ListWebhookEventsFlow(connection),
        "getWebhookEvent": GetWebhookEventFlow(connection),
        "listWebhookEventAttempts": ListWebhookEventAttemptsFlow(connection),
        "getAutomation": GetAutomationFlow(connection),
        "listAutomations": ListAutomationsFlow(connection),
        "listAutomationRuns": ListAutomationRunsFlow(connection),
        "getAutomationRun": GetAutomationRunFlow(connection),
        "getInbox": GetInboxFlow(connection),
        "listInboxes": ListInboxesFlow(connection),
        "getInboxAgent": GetInboxAgentFlow(connection),
        "listInboxLabels": ListInboxLabelsFlow(connection),
        "getInboxThread": GetInboxThreadFlow(connection),
        "getDomainClaim": GetDomainClaimFlow(connection),
    }
