# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Resend provider calls and Go-compatible branch classification."""

import functools
import json
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from importlib import resources
from typing import Any, Generic, Protocol, TypeVar
from urllib.parse import quote

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
from dex_connectors.sdk import (
    Call,
    CallID,
    CredentialProvider,
    Failure,
    FailureKind,
    IdempotencyKey,
    Mutation,
    MutationAttempt,
    MutationDefinition,
    Query,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
from dex_connectors.sdk.projectconfig.broker import ConnectionNotSelectedError, CredentialBrokerRejectedError
from dex_connectors.sdk.projectconfig.storage import ObjectNotFoundError
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)
from dex_connectors.sdk.retry_policy import (
    default_connector_step_execute_retry_policy as default_connector_step_execute_retry_policy,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
)

from . import _inbox_message_fields, _resource_fields, _resource_paths, _update_fields, models
from ._generated import definitions
from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    FOUND as FOUND,
)
from ._generated.definitions import (
    GET_EMAIL_DEFINITION as GET_EMAIL_DEFINITION,
)
from ._generated.definitions import (
    GET_EMAIL_OPERATION_ID as GET_EMAIL_OPERATION_ID,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    NOT_FOUND as NOT_FOUND,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from ._generated.definitions import (
    SEND_EMAIL_DEFINITION as SEND_EMAIL_DEFINITION,
)
from ._generated.definitions import (
    SEND_EMAIL_OPERATION_ID as SEND_EMAIL_OPERATION_ID,
)
from ._generated.definitions import (
    SENT as SENT,
)
from .models import Email, GetEmailInput, SendEmailInput, SentEmail

_DEFAULT_BASE_URL = "https://api.resend.com"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152
# A resolve failure outside the terminal SDK credential errors; a later attempt may clear it.
_CREDENTIALS_TEMPORARILY_UNAVAILABLE = "connection credentials are temporarily unavailable; nothing was sent"

Input = TypeVar("Input")
Output = TypeVar("Output")


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Resend configuration is required")
        if credentials is None:
            raise ValueError("Resend credential source is required")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Resend timeout and max response bytes must be positive")
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def send_email(self) -> "SendEmailOperation":
        """Bind the keyed send Mutation to this client."""
        return SendEmailOperation(self)

    def send_batch_emails(self) -> Mutation[models.SendBatchEmailsInput, models.SentEmailPage]:
        """Deliver up to 100 ordered messages under one provider idempotency key."""
        return _ResourceMutation(
            self,
            definitions.SEND_BATCH_EMAILS_DEFINITION,
            models.SendBatchEmailsInput,
            models.SentEmailPage,
            lambda batch: "/emails/batch",
            _resource_fields.decode_sent_email_page,
            method="POST",
            success_branch="sent",
            uses_provider_key=True,
            request_fields=_batch_fields,
            verify_acknowledgement=_batch_size,
        )

    def get_email(self) -> "GetEmailOperation":
        """Bind the email lookup Query to this client."""
        return GetEmailOperation(self)

    def list_emails(self) -> Query[models.ListEmailsInput, models.EmailPage]:
        """Bind the listEmails query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_EMAILS_DEFINITION,
            models.ListEmailsInput,
            models.EmailPage,
            _resource_paths.list_emails,
            _resource_fields.decode_email_page,
            "listed",
        )

    def get_topic(self) -> Query[models.GetTopicInput, models.Topic]:
        """Bind the getTopic query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_TOPIC_DEFINITION,
            models.GetTopicInput,
            models.Topic,
            _resource_paths.get_topic,
            _resource_fields.decode_topic,
            "found",
            ("id", "name"),
        )

    def list_topics(self) -> Query[models.ListTopicsInput, models.TopicPage]:
        """Bind the listTopics query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_TOPICS_DEFINITION,
            models.ListTopicsInput,
            models.TopicPage,
            _resource_paths.list_topics,
            _resource_fields.decode_topic_page,
            "listed",
        )

    def list_email_attachments(self) -> Query[models.ListEmailAttachmentsInput, models.EmailAttachmentPage]:
        """Bind the listEmailAttachments query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_EMAIL_ATTACHMENTS_DEFINITION,
            models.ListEmailAttachmentsInput,
            models.EmailAttachmentPage,
            _resource_paths.list_email_attachments,
            _resource_fields.decode_email_attachment_page,
            "listed",
        )

    def get_email_attachment(self) -> Query[models.GetEmailAttachmentInput, models.EmailAttachment]:
        """Bind the getEmailAttachment query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_EMAIL_ATTACHMENT_DEFINITION,
            models.GetEmailAttachmentInput,
            models.EmailAttachment,
            _resource_paths.get_email_attachment,
            _resource_fields.decode_email_attachment,
            "found",
            ("id",),
        )

    def list_received_emails(self) -> Query[models.ListReceivedEmailsInput, models.ReceivedEmailPage]:
        """Bind the listReceivedEmails query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_RECEIVED_EMAILS_DEFINITION,
            models.ListReceivedEmailsInput,
            models.ReceivedEmailPage,
            _resource_paths.list_received_emails,
            _resource_fields.decode_received_email_page,
            "listed",
        )

    def get_received_email(self) -> Query[models.GetReceivedEmailInput, models.ReceivedEmail]:
        """Bind the getReceivedEmail query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_RECEIVED_EMAIL_DEFINITION,
            models.GetReceivedEmailInput,
            models.ReceivedEmail,
            _resource_paths.get_received_email,
            _resource_fields.decode_received_email,
            "found",
            ("id", "from_"),
        )

    def list_received_email_attachments(
        self,
    ) -> Query[models.ListReceivedEmailAttachmentsInput, models.EmailAttachmentPage]:
        """Bind the listReceivedEmailAttachments query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_RECEIVED_EMAIL_ATTACHMENTS_DEFINITION,
            models.ListReceivedEmailAttachmentsInput,
            models.EmailAttachmentPage,
            _resource_paths.list_received_email_attachments,
            _resource_fields.decode_email_attachment_page,
            "listed",
        )

    def get_received_email_attachment(
        self,
    ) -> Query[models.GetReceivedEmailAttachmentInput, models.EmailAttachment]:
        """Bind the getReceivedEmailAttachment query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_RECEIVED_EMAIL_ATTACHMENT_DEFINITION,
            models.GetReceivedEmailAttachmentInput,
            models.EmailAttachment,
            _resource_paths.get_received_email_attachment,
            _resource_fields.decode_email_attachment,
            "found",
            ("id",),
        )

    def get_segment(self) -> Query[models.GetSegmentInput, models.Segment]:
        """Bind the getSegment query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_SEGMENT_DEFINITION,
            models.GetSegmentInput,
            models.Segment,
            _resource_paths.get_segment,
            _resource_fields.decode_segment,
            "found",
            ("id", "name"),
        )

    def list_segments(self) -> Query[models.ListSegmentsInput, models.SegmentPage]:
        """Bind the listSegments query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_SEGMENTS_DEFINITION,
            models.ListSegmentsInput,
            models.SegmentPage,
            _resource_paths.list_segments,
            _resource_fields.decode_segment_page,
            "listed",
        )

    def list_segment_contacts(self) -> Query[models.ListSegmentContactsInput, models.ContactPage]:
        """Bind the listSegmentContacts query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_SEGMENT_CONTACTS_DEFINITION,
            models.ListSegmentContactsInput,
            models.ContactPage,
            _resource_paths.list_segment_contacts,
            _resource_fields.decode_contact_page,
            "listed",
        )

    def list_contact_segments(self) -> Query[models.ListContactSegmentsInput, models.SegmentPage]:
        """Bind the listContactSegments query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_CONTACT_SEGMENTS_DEFINITION,
            models.ListContactSegmentsInput,
            models.SegmentPage,
            _resource_paths.list_contact_segments,
            _resource_fields.decode_segment_page,
            "listed",
        )

    def get_contact_topics(self) -> Query[models.GetContactTopicsInput, models.ContactTopicPage]:
        """Bind the getContactTopics query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_CONTACT_TOPICS_DEFINITION,
            models.GetContactTopicsInput,
            models.ContactTopicPage,
            _resource_paths.get_contact_topics,
            _resource_fields.decode_contact_topic_page,
            "found",
        )

    def list_contact_imports(self) -> Query[models.ListContactImportsInput, models.ContactImportPage]:
        """Bind the listContactImports query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_CONTACT_IMPORTS_DEFINITION,
            models.ListContactImportsInput,
            models.ContactImportPage,
            _resource_paths.list_contact_imports,
            _resource_fields.decode_contact_import_page,
            "listed",
        )

    def get_contact_import(self) -> Query[models.GetContactImportInput, models.ContactImport]:
        """Bind the getContactImport query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_CONTACT_IMPORT_DEFINITION,
            models.GetContactImportInput,
            models.ContactImport,
            _resource_paths.get_contact_import,
            _resource_fields.decode_contact_import,
            "found",
            ("id", "status"),
        )

    def get_broadcast(self) -> Query[models.GetBroadcastInput, models.Broadcast]:
        """Bind the getBroadcast query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_BROADCAST_DEFINITION,
            models.GetBroadcastInput,
            models.Broadcast,
            _resource_paths.get_broadcast,
            _resource_fields.decode_broadcast,
            "found",
            ("id",),
        )

    def list_broadcasts(self) -> Query[models.ListBroadcastsInput, models.BroadcastPage]:
        """Bind the listBroadcasts query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_BROADCASTS_DEFINITION,
            models.ListBroadcastsInput,
            models.BroadcastPage,
            _resource_paths.list_broadcasts,
            _resource_fields.decode_broadcast_page,
            "listed",
        )

    def list_broadcast_clicked_links(
        self,
    ) -> Query[models.ListBroadcastClickedLinksInput, models.BroadcastClickedLinkPage]:
        """Bind the listBroadcastClickedLinks query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_BROADCAST_CLICKED_LINKS_DEFINITION,
            models.ListBroadcastClickedLinksInput,
            models.BroadcastClickedLinkPage,
            _resource_paths.list_broadcast_clicked_links,
            _resource_fields.decode_broadcast_clicked_link_page,
            "listed",
        )

    def get_contact(self) -> Query[models.GetContactInput, models.Contact]:
        """Bind the getContact query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_CONTACT_DEFINITION,
            models.GetContactInput,
            models.Contact,
            _resource_paths.get_contact,
            _resource_fields.decode_contact,
            "found",
            ("id", "email"),
        )

    def list_contacts(self) -> Query[models.ListContactsInput, models.ContactPage]:
        """Bind the listContacts query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_CONTACTS_DEFINITION,
            models.ListContactsInput,
            models.ContactPage,
            _resource_paths.list_contacts,
            _resource_fields.decode_contact_page,
            "listed",
        )

    def get_domain(self) -> Query[models.GetDomainInput, models.Domain]:
        """Bind the getDomain query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_DOMAIN_DEFINITION,
            models.GetDomainInput,
            models.Domain,
            _resource_paths.get_domain,
            _resource_fields.decode_domain,
            "found",
            ("id", "name"),
        )

    def list_domains(self) -> Query[models.ListDomainsInput, models.DomainPage]:
        """Bind the listDomains query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_DOMAINS_DEFINITION,
            models.ListDomainsInput,
            models.DomainPage,
            _resource_paths.list_domains,
            _resource_fields.decode_domain_page,
            "listed",
        )

    def list_logs(self) -> Query[models.ListLogsInput, models.RequestLogPage]:
        """Bind the listLogs query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_LOGS_DEFINITION,
            models.ListLogsInput,
            models.RequestLogPage,
            _resource_paths.list_logs,
            _resource_fields.decode_request_log_page,
            "listed",
        )

    def list_inbox_threads(self) -> Query[models.ListInboxThreadsInput, models.InboxThreadPage]:
        """Bind the listInboxThreads query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_INBOX_THREADS_DEFINITION,
            models.ListInboxThreadsInput,
            models.InboxThreadPage,
            _resource_paths.list_inbox_threads,
            _resource_fields.decode_inbox_thread_page,
            "listed",
        )

    def search_inbox_threads(self) -> Query[models.SearchInboxThreadsInput, models.InboxThreadPage]:
        """Bind the searchInboxThreads query to this client."""
        return _ResourceQuery(
            self,
            definitions.SEARCH_INBOX_THREADS_DEFINITION,
            models.SearchInboxThreadsInput,
            models.InboxThreadPage,
            _resource_paths.search_inbox_threads,
            _resource_fields.decode_inbox_thread_page,
            "listed",
        )

    def list_inbox_thread_emails(
        self,
    ) -> Query[models.ListInboxThreadEmailsInput, models.InboxThreadEmailPage]:
        """Bind the listInboxThreadEmails query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_INBOX_THREAD_EMAILS_DEFINITION,
            models.ListInboxThreadEmailsInput,
            models.InboxThreadEmailPage,
            _resource_paths.list_inbox_thread_emails,
            _resource_fields.decode_inbox_thread_email_page,
            "listed",
        )

    def get_inbox_thread_email(self) -> Query[models.GetInboxThreadEmailInput, models.InboxThreadEmail]:
        """Bind the getInboxThreadEmail query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_INBOX_THREAD_EMAIL_DEFINITION,
            models.GetInboxThreadEmailInput,
            models.InboxThreadEmail,
            _resource_paths.get_inbox_thread_email,
            _resource_fields.decode_inbox_thread_email,
            "found",
            ("id",),
        )

    def list_inbox_drafts(self) -> Query[models.ListInboxDraftsInput, models.InboxDraftPage]:
        """Bind the listInboxDrafts query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_INBOX_DRAFTS_DEFINITION,
            models.ListInboxDraftsInput,
            models.InboxDraftPage,
            _resource_paths.list_inbox_drafts,
            _resource_fields.decode_inbox_draft_page,
            "listed",
        )

    def get_inbox_draft(self) -> Query[models.GetInboxDraftInput, models.InboxDraft]:
        """Bind the getInboxDraft query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_INBOX_DRAFT_DEFINITION,
            models.GetInboxDraftInput,
            models.InboxDraft,
            _resource_paths.get_inbox_draft,
            _resource_fields.decode_inbox_draft,
            "found",
            ("id",),
        )

    def list_broadcast_recipients(
        self,
    ) -> Query[models.ListBroadcastRecipientsInput, models.BroadcastRecipientPage]:
        """Bind the listBroadcastRecipients query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_BROADCAST_RECIPIENTS_DEFINITION,
            models.ListBroadcastRecipientsInput,
            models.BroadcastRecipientPage,
            _resource_paths.list_broadcast_recipients,
            _resource_fields.decode_broadcast_recipient_page,
            "listed",
        )

    def get_contact_property(self) -> Query[models.GetContactPropertyInput, models.ContactProperty]:
        """Bind the getContactProperty query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_CONTACT_PROPERTY_DEFINITION,
            models.GetContactPropertyInput,
            models.ContactProperty,
            _resource_paths.get_contact_property,
            _resource_fields.decode_contact_property,
            "found",
            ("id", "key", "type"),
        )

    def list_contact_properties(self) -> Query[models.ListContactPropertiesInput, models.ContactPropertyPage]:
        """Bind the listContactProperties query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_CONTACT_PROPERTIES_DEFINITION,
            models.ListContactPropertiesInput,
            models.ContactPropertyPage,
            _resource_paths.list_contact_properties,
            _resource_fields.decode_contact_property_page,
            "listed",
        )

    def get_event(self) -> Query[models.GetEventInput, models.Event]:
        """Bind the getEvent query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_EVENT_DEFINITION,
            models.GetEventInput,
            lambda: models.Event(schema={}),
            _resource_paths.get_event,
            _resource_fields.decode_event,
            "found",
            ("id",),
        )

    def list_events(self) -> Query[models.ListEventsInput, models.EventPage]:
        """Bind the listEvents query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_EVENTS_DEFINITION,
            models.ListEventsInput,
            models.EventPage,
            _resource_paths.list_events,
            _resource_fields.decode_event_page,
            "listed",
        )

    def get_usage(self) -> Query[models.GetUsageInput, models.AccountUsage]:
        """Bind the getUsage query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_USAGE_DEFINITION,
            models.GetUsageInput,
            models.AccountUsage,
            _resource_paths.get_usage,
            _resource_fields.decode_account_usage,
            "found",
            project=_resource_fields.select_usage_period,
        )

    def get_email_metrics(self) -> Query[models.GetEmailMetricsInput, models.EmailMetrics]:
        """Bind the getEmailMetrics query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_EMAIL_METRICS_DEFINITION,
            models.GetEmailMetricsInput,
            lambda: models.EmailMetrics(totals={}),
            _resource_paths.get_email_metrics,
            _resource_fields.decode_email_metrics,
            "found",
        )

    def delete_contact(self) -> Mutation[models.DeleteContactInput, models.DeletedContact]:
        """Bind the deleteContact mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_CONTACT_DEFINITION,
            models.DeleteContactInput,
            models.DeletedContact,
            _resource_paths.delete_contact,
            _resource_fields.decode_deleted_contact,
        )

    def delete_domain(self) -> Mutation[models.DeleteDomainInput, models.DeletedDomain]:
        """Bind the deleteDomain mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_DOMAIN_DEFINITION,
            models.DeleteDomainInput,
            models.DeletedDomain,
            _resource_paths.delete_domain,
            _resource_fields.decode_deleted_domain,
        )

    def delete_topic(self) -> Mutation[models.DeleteTopicInput, models.DeletedTopic]:
        """Bind the deleteTopic mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_TOPIC_DEFINITION,
            models.DeleteTopicInput,
            models.DeletedTopic,
            _resource_paths.delete_topic,
            _resource_fields.decode_deleted_topic,
        )

    def delete_segment(self) -> Mutation[models.DeleteSegmentInput, models.DeletedSegment]:
        """Bind the deleteSegment mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_SEGMENT_DEFINITION,
            models.DeleteSegmentInput,
            models.DeletedSegment,
            _resource_paths.delete_segment,
            _resource_fields.decode_deleted_segment,
        )

    def delete_contact_property(
        self,
    ) -> Mutation[models.DeleteContactPropertyInput, models.DeletedContactProperty]:
        """Bind the deleteContactProperty mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_CONTACT_PROPERTY_DEFINITION,
            models.DeleteContactPropertyInput,
            models.DeletedContactProperty,
            _resource_paths.delete_contact_property,
            _resource_fields.decode_deleted_contact_property,
        )

    def delete_broadcast(self) -> Mutation[models.DeleteBroadcastInput, models.DeletedBroadcast]:
        """Bind the deleteBroadcast mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_BROADCAST_DEFINITION,
            models.DeleteBroadcastInput,
            models.DeletedBroadcast,
            _resource_paths.delete_broadcast,
            _resource_fields.decode_deleted_broadcast,
        )

    def delete_template(self) -> Mutation[models.DeleteTemplateInput, models.DeletedTemplate]:
        """Bind the deleteTemplate mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_TEMPLATE_DEFINITION,
            models.DeleteTemplateInput,
            models.DeletedTemplate,
            _resource_paths.delete_template,
            _resource_fields.decode_deleted_template,
        )

    def delete_suppression(self) -> Mutation[models.DeleteSuppressionInput, models.DeletedSuppression]:
        """Bind the deleteSuppression mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_SUPPRESSION_DEFINITION,
            models.DeleteSuppressionInput,
            models.DeletedSuppression,
            _resource_paths.delete_suppression,
            _resource_fields.decode_deleted_suppression,
        )

    def delete_webhook(self) -> Mutation[models.DeleteWebhookInput, models.DeletedWebhook]:
        """Bind the deleteWebhook mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_WEBHOOK_DEFINITION,
            models.DeleteWebhookInput,
            models.DeletedWebhook,
            _resource_paths.delete_webhook,
            _resource_fields.decode_deleted_webhook,
        )

    def delete_event(self) -> Mutation[models.DeleteEventInput, models.DeletedEvent]:
        """Bind the deleteEvent mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_EVENT_DEFINITION,
            models.DeleteEventInput,
            models.DeletedEvent,
            _resource_paths.delete_event,
            _resource_fields.decode_deleted_event,
        )

    def delete_automation(self) -> Mutation[models.DeleteAutomationInput, models.DeletedAutomation]:
        """Bind the deleteAutomation mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_AUTOMATION_DEFINITION,
            models.DeleteAutomationInput,
            models.DeletedAutomation,
            _resource_paths.delete_automation,
            _resource_fields.decode_deleted_automation,
        )

    def delete_inbox(self) -> Mutation[models.DeleteInboxInput, models.DeletedInbox]:
        """Bind the deleteInbox mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_INBOX_DEFINITION,
            models.DeleteInboxInput,
            models.DeletedInbox,
            _resource_paths.delete_inbox,
            _resource_fields.decode_deleted_inbox,
        )

    def delete_inbox_label(self) -> Mutation[models.DeleteInboxLabelInput, models.DeletedInboxLabel]:
        """Bind the deleteInboxLabel mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_INBOX_LABEL_DEFINITION,
            models.DeleteInboxLabelInput,
            models.DeletedInboxLabel,
            _resource_paths.delete_inbox_label,
            _resource_fields.decode_deleted_inbox_label,
        )

    def delete_inbox_thread(self) -> Mutation[models.DeleteInboxThreadInput, models.DeletedInboxThread]:
        """Bind the deleteInboxThread mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_INBOX_THREAD_DEFINITION,
            models.DeleteInboxThreadInput,
            models.DeletedInboxThread,
            _resource_paths.delete_inbox_thread,
            _resource_fields.decode_deleted_inbox_thread,
        )

    def delete_inbox_draft(self) -> Mutation[models.DeleteInboxDraftInput, models.DeletedInboxDraft]:
        """Bind the deleteInboxDraft mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.DELETE_INBOX_DRAFT_DEFINITION,
            models.DeleteInboxDraftInput,
            models.DeletedInboxDraft,
            _resource_paths.delete_inbox_draft,
            _resource_fields.decode_deleted_inbox_draft,
        )

    def stop_automation(self) -> Mutation[models.StopAutomationInput, models.AutomationStatus]:
        """Bind the stopAutomation mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.STOP_AUTOMATION_DEFINITION,
            models.StopAutomationInput,
            models.AutomationStatus,
            _resource_paths.stop_automation,
            _resource_fields.decode_automation_status,
            method="POST",
            success_branch="stopped",
        )

    def publish_template(self) -> Mutation[models.PublishTemplateInput, models.TemplateReference]:
        """Bind the publishTemplate mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.PUBLISH_TEMPLATE_DEFINITION,
            models.PublishTemplateInput,
            models.TemplateReference,
            _resource_paths.publish_template,
            _resource_fields.decode_template_reference,
            method="POST",
            success_branch="published",
        )

    def cancel_broadcast(self) -> Mutation[models.CancelBroadcastInput, models.BroadcastReference]:
        """Bind the cancelBroadcast mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.CANCEL_BROADCAST_DEFINITION,
            models.CancelBroadcastInput,
            models.BroadcastReference,
            _resource_paths.cancel_broadcast,
            _resource_fields.decode_broadcast_reference,
            method="POST",
            success_branch="cancelled",
        )

    def verify_domain(self) -> Mutation[models.VerifyDomainInput, models.DomainReference]:
        """Bind the verifyDomain mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.VERIFY_DOMAIN_DEFINITION,
            models.VerifyDomainInput,
            models.DomainReference,
            _resource_paths.verify_domain,
            _resource_fields.decode_domain_reference,
            method="POST",
            success_branch="verificationStarted",
        )

    def cancel_scheduled_email(self) -> Mutation[models.CancelScheduledEmailInput, models.EmailReference]:
        """Bind the cancelScheduledEmail mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.CANCEL_SCHEDULED_EMAIL_DEFINITION,
            models.CancelScheduledEmailInput,
            models.EmailReference,
            _resource_paths.cancel_scheduled_email,
            _resource_fields.decode_email_reference,
            method="POST",
            success_branch="cancelled",
        )

    def verify_domain_claim(self) -> Mutation[models.VerifyDomainClaimInput, models.DomainClaim]:
        """Bind the verifyDomainClaim mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.VERIFY_DOMAIN_CLAIM_DEFINITION,
            models.VerifyDomainClaimInput,
            models.DomainClaim,
            _resource_paths.verify_domain_claim,
            _resource_fields.decode_verified_domain_claim,
            method="POST",
            success_branch="verificationStarted",
        )

    def add_contact_to_segment(self) -> Mutation[models.ContactSegmentInput, models.ContactSegmentReference]:
        """Bind the addContactToSegment mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.ADD_CONTACT_TO_SEGMENT_DEFINITION,
            models.ContactSegmentInput,
            models.ContactSegmentReference,
            _resource_paths.contact_segment,
            _resource_fields.decode_contact_segment_reference,
            method="POST",
            success_branch="added",
        )

    def remove_contact_from_segment(
        self,
    ) -> Mutation[models.ContactSegmentInput, models.RemovedContactSegment]:
        """Bind the removeContactFromSegment mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.REMOVE_CONTACT_FROM_SEGMENT_DEFINITION,
            models.ContactSegmentInput,
            models.RemovedContactSegment,
            _resource_paths.contact_segment,
            _resource_fields.decode_removed_contact_segment,
            method="DELETE",
            success_branch="removed",
        )

    def update_contact(self) -> Mutation[models.UpdateContactInput, models.ContactReference]:
        """Bind the updateContact mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_CONTACT_DEFINITION,
            models.UpdateContactInput,
            models.ContactReference,
            _resource_paths.update_contact,
            _resource_fields.decode_contact_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_contact,
        )

    def update_domain(self) -> Mutation[models.UpdateDomainInput, models.DomainReference]:
        """Bind the updateDomain mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_DOMAIN_DEFINITION,
            models.UpdateDomainInput,
            models.DomainReference,
            _resource_paths.update_domain,
            _resource_fields.decode_domain_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_domain,
        )

    def update_segment(self) -> Mutation[models.UpdateSegmentInput, models.SegmentReference]:
        """Bind the updateSegment mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_SEGMENT_DEFINITION,
            models.UpdateSegmentInput,
            models.SegmentReference,
            _resource_paths.update_segment,
            _resource_fields.decode_segment_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_segment,
        )

    def update_topic(self) -> Mutation[models.UpdateTopicInput, models.TopicReference]:
        """Bind the updateTopic mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_TOPIC_DEFINITION,
            models.UpdateTopicInput,
            models.TopicReference,
            _resource_paths.update_topic,
            _resource_fields.decode_topic_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_topic,
        )

    def update_inbox_label(self) -> Mutation[models.UpdateInboxLabelInput, models.InboxLabelReference]:
        """Bind the updateInboxLabel mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_INBOX_LABEL_DEFINITION,
            models.UpdateInboxLabelInput,
            models.InboxLabelReference,
            _resource_paths.update_inbox_label,
            _resource_fields.decode_inbox_label_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_inbox_label,
        )

    def update_inbox(self) -> Mutation[models.UpdateInboxInput, models.InboxReference]:
        """Bind the updateInbox mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_INBOX_DEFINITION,
            models.UpdateInboxInput,
            models.InboxReference,
            _resource_paths.update_inbox,
            _resource_fields.decode_inbox_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_inbox,
        )

    def update_inbox_thread(self) -> Mutation[models.UpdateInboxThreadInput, models.InboxThreadReference]:
        """Bind the updateInboxThread mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_INBOX_THREAD_DEFINITION,
            models.UpdateInboxThreadInput,
            models.InboxThreadReference,
            _resource_paths.update_inbox_thread,
            _resource_fields.decode_updated_thread,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_inbox_thread,
        )

    def add_inbox_thread_labels(
        self,
    ) -> Mutation[models.ChangeInboxThreadLabelsInput, models.InboxThreadLabelList]:
        """Bind the addInboxThreadLabels mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.ADD_INBOX_THREAD_LABELS_DEFINITION,
            models.ChangeInboxThreadLabelsInput,
            models.InboxThreadLabelList,
            _resource_paths.change_inbox_thread_labels,
            _resource_fields.decode_thread_labels,
            method="POST",
            success_branch="updated",
            request_fields=_update_fields.add_inbox_thread_labels,
        )

    def set_inbox_thread_labels(
        self,
    ) -> Mutation[models.ChangeInboxThreadLabelsInput, models.InboxThreadLabelList]:
        """Bind the setInboxThreadLabels mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.SET_INBOX_THREAD_LABELS_DEFINITION,
            models.ChangeInboxThreadLabelsInput,
            models.InboxThreadLabelList,
            _resource_paths.change_inbox_thread_labels,
            _resource_fields.decode_thread_labels,
            method="PUT",
            success_branch="updated",
            request_fields=_update_fields.set_inbox_thread_labels,
        )

    def remove_inbox_thread_label(
        self,
    ) -> Mutation[models.RemoveInboxThreadLabelInput, models.InboxThreadLabelList]:
        """Bind the removeInboxThreadLabel mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.REMOVE_INBOX_THREAD_LABEL_DEFINITION,
            models.RemoveInboxThreadLabelInput,
            models.InboxThreadLabelList,
            _resource_paths.remove_inbox_thread_label,
            _resource_fields.decode_thread_labels,
            method="DELETE",
            success_branch="updated",
        )

    def update_inbox_agent(self) -> Mutation[models.UpdateInboxAgentInput, models.InboxAgentReference]:
        """Bind the updateInboxAgent mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_INBOX_AGENT_DEFINITION,
            models.UpdateInboxAgentInput,
            models.InboxAgentReference,
            _resource_paths.update_inbox_agent,
            _resource_fields.decode_inbox_agent_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_inbox_agent,
        )

    def update_broadcast(self) -> Mutation[models.UpdateBroadcastInput, models.BroadcastReference]:
        """Bind the updateBroadcast mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_BROADCAST_DEFINITION,
            models.UpdateBroadcastInput,
            models.BroadcastReference,
            _resource_paths.update_broadcast,
            _resource_fields.decode_broadcast_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_broadcast,
        )

    def update_webhook(self) -> Mutation[models.UpdateWebhookInput, models.WebhookReference]:
        """Bind the updateWebhook mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_WEBHOOK_DEFINITION,
            models.UpdateWebhookInput,
            models.WebhookReference,
            _resource_paths.update_webhook,
            _resource_fields.decode_webhook_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_webhook,
        )

    def update_inbox_draft(self) -> Mutation[models.UpdateInboxDraftInput, models.InboxDraftReference]:
        """Bind the updateInboxDraft mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_INBOX_DRAFT_DEFINITION,
            models.UpdateInboxDraftInput,
            models.InboxDraftReference,
            _resource_paths.update_inbox_draft,
            _resource_fields.decode_inbox_draft_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_inbox_draft,
        )

    def update_event(self) -> Mutation[models.UpdateEventInput, models.EventReference]:
        """Bind the updateEvent mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_EVENT_DEFINITION,
            models.UpdateEventInput,
            models.EventReference,
            _resource_paths.update_event,
            _resource_fields.decode_event_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_event,
        )

    def update_scheduled_email(self) -> Mutation[models.UpdateScheduledEmailInput, models.EmailReference]:
        """Bind the updateScheduledEmail mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_SCHEDULED_EMAIL_DEFINITION,
            models.UpdateScheduledEmailInput,
            models.EmailReference,
            _resource_paths.update_scheduled_email,
            _resource_fields.decode_email_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_scheduled_email,
        )

    def update_contact_property(
        self,
    ) -> Mutation[models.UpdateContactPropertyInput, models.ContactPropertyReference]:
        """Bind the updateContactProperty mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_CONTACT_PROPERTY_DEFINITION,
            models.UpdateContactPropertyInput,
            models.ContactPropertyReference,
            _resource_paths.update_contact_property,
            _resource_fields.decode_contact_property_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_contact_property,
        )

    def update_contact_topics(self) -> Mutation[models.UpdateContactTopicsInput, models.UpdatedContactTopics]:
        """Bind the updateContactTopics mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_CONTACT_TOPICS_DEFINITION,
            models.UpdateContactTopicsInput,
            models.UpdatedContactTopics,
            _resource_paths.update_contact_topics,
            _resource_fields.decode_updated_contact_topics,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_contact_topics,
        )

    def update_template(self) -> Mutation[models.UpdateTemplateInput, models.TemplateReference]:
        """Bind the updateTemplate mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_TEMPLATE_DEFINITION,
            models.UpdateTemplateInput,
            models.TemplateReference,
            _resource_paths.update_template,
            _resource_fields.decode_template_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_template,
        )

    def update_automation(self) -> Mutation[models.UpdateAutomationInput, models.AutomationReference]:
        """Bind the updateAutomation mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.UPDATE_AUTOMATION_DEFINITION,
            models.UpdateAutomationInput,
            models.AutomationReference,
            _resource_paths.update_automation,
            _resource_fields.decode_automation_reference,
            method="PATCH",
            success_branch="updated",
            request_fields=_update_fields.update_automation,
        )

    def batch_remove_suppressions(
        self,
    ) -> Mutation[models.BatchRemoveSuppressionsInput, models.RemovedSuppressionBatch]:
        """Bind the batchRemoveSuppressions mutation to this client."""
        return _ResourceMutation(
            self,
            definitions.BATCH_REMOVE_SUPPRESSIONS_DEFINITION,
            models.BatchRemoveSuppressionsInput,
            models.RemovedSuppressionBatch,
            lambda value: "/suppressions/batch/remove",
            _resource_fields.decode_removed_suppression_batch,
            method="POST",
            success_branch="removed",
            request_fields=_update_fields.batch_remove_suppressions,
        )

    def reply_inbox_thread_email(
        self,
    ) -> Mutation[models.ReplyInboxThreadEmailInput, models.SentInboxThreadEmail]:
        """Bind the replyInboxThreadEmail mutation with the Dex call ID as its provider key."""
        return _ResourceMutation(
            self,
            definitions.REPLY_INBOX_THREAD_EMAIL_DEFINITION,
            models.ReplyInboxThreadEmailInput,
            models.SentInboxThreadEmail,
            _resource_paths.reply_inbox_thread_email,
            _resource_fields.decode_sent_inbox_thread_email,
            method="POST",
            success_branch="sent",
            uses_provider_key=True,
            request_fields=_inbox_message_fields.reply_inbox_thread_email,
        )

    def forward_inbox_thread_email(
        self,
    ) -> Mutation[models.ForwardInboxThreadEmailInput, models.SentInboxThreadEmail]:
        """Bind the forwardInboxThreadEmail mutation with the Dex call ID as its provider key."""
        return _ResourceMutation(
            self,
            definitions.FORWARD_INBOX_THREAD_EMAIL_DEFINITION,
            models.ForwardInboxThreadEmailInput,
            models.SentInboxThreadEmail,
            _resource_paths.forward_inbox_thread_email,
            _resource_fields.decode_sent_inbox_thread_email,
            method="POST",
            success_branch="sent",
            uses_provider_key=True,
            request_fields=_inbox_message_fields.forward_inbox_thread_email,
        )

    def create_inbox_draft(self) -> Mutation[models.CreateInboxDraftInput, models.InboxDraftReference]:
        """Bind the createInboxDraft mutation with the Dex call ID as its provider key."""
        return _ResourceMutation(
            self,
            definitions.CREATE_INBOX_DRAFT_DEFINITION,
            models.CreateInboxDraftInput,
            models.InboxDraftReference,
            _resource_paths.create_inbox_draft,
            _resource_fields.decode_inbox_draft_reference,
            method="POST",
            success_branch="created",
            uses_provider_key=True,
            request_fields=_inbox_message_fields.create_inbox_draft,
        )

    def send_inbox_draft(self) -> Mutation[models.SendInboxDraftInput, models.SentInboxDraft]:
        """Bind the sendInboxDraft mutation with the Dex call ID as its provider key."""
        return _ResourceMutation(
            self,
            definitions.SEND_INBOX_DRAFT_DEFINITION,
            models.SendInboxDraftInput,
            models.SentInboxDraft,
            _resource_paths.send_inbox_draft,
            _resource_fields.decode_sent_inbox_draft,
            method="POST",
            success_branch="sent",
            uses_provider_key=True,
        )

    def duplicate_automation(self) -> Mutation[models.DuplicateAutomationInput, models.AutomationReference]:
        """Bind duplicateAutomation with the Step's durable limit on possible sends."""
        return _LimitedWrite(
            self,
            definitions.DUPLICATE_AUTOMATION_DEFINITION,
            models.DuplicateAutomationInput,
            models.AutomationReference,
            _resource_paths.duplicate_automation,
            _resource_fields.decode_automation_reference,
            success_branch="duplicated",
        )

    def duplicate_broadcast(self) -> Mutation[models.DuplicateBroadcastInput, models.BroadcastReference]:
        """Bind duplicateBroadcast with the Step's durable limit on possible sends."""
        return _LimitedWrite(
            self,
            definitions.DUPLICATE_BROADCAST_DEFINITION,
            models.DuplicateBroadcastInput,
            models.BroadcastReference,
            _resource_paths.duplicate_broadcast,
            _resource_fields.decode_broadcast_reference,
            success_branch="duplicated",
        )

    def duplicate_template(self) -> Mutation[models.DuplicateTemplateInput, models.TemplateReference]:
        """Bind duplicateTemplate with the Step's durable limit on possible sends."""
        return _LimitedWrite(
            self,
            definitions.DUPLICATE_TEMPLATE_DEFINITION,
            models.DuplicateTemplateInput,
            models.TemplateReference,
            _resource_paths.duplicate_template,
            _resource_fields.decode_template_reference,
            success_branch="duplicated",
        )

    def replay_webhook_event(self) -> Mutation[models.ReplayWebhookEventInput, models.WebhookEvent]:
        """Bind replayWebhookEvent with the Step's durable limit on possible sends."""
        return _LimitedWrite(
            self,
            definitions.REPLAY_WEBHOOK_EVENT_DEFINITION,
            models.ReplayWebhookEventInput,
            models.WebhookEvent,
            _resource_paths.replay_webhook_event,
            _resource_fields.decode_replayed_webhook_event,
            success_branch="replayed",
        )

    def send_event(self) -> Mutation[models.SendEventInput, models.EventSendReference]:
        """Bind sendEvent with the Step's durable limit on possible sends."""
        return _LimitedWrite(
            self,
            definitions.SEND_EVENT_DEFINITION,
            models.SendEventInput,
            models.EventSendReference,
            lambda _: "/events/send",
            _resource_fields.decode_event_send_reference,
            success_branch="sent",
            request_fields=_event_delivery_fields,
        )

    def create_contact(self) -> Mutation[models.CreateContactInput, models.ContactReference]:
        """Bind createContact with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_CONTACT_DEFINITION,
            models.CreateContactInput,
            models.ContactReference,
            lambda _: "/contacts",
            _resource_fields.decode_contact_reference,
            success_branch="created",
            request_fields=_update_fields.create_contact,
            read_back=_lookup_contact,
        )

    def create_inbox(self) -> Mutation[models.CreateInboxInput, models.InboxReference]:
        """Bind createInbox with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_INBOX_DEFINITION,
            models.CreateInboxInput,
            models.InboxReference,
            lambda _: "/inboxes",
            _resource_fields.decode_inbox_reference,
            success_branch="created",
            request_fields=_update_fields.create_inbox,
            read_back=_lookup_inbox,
        )

    def create_suppression(self) -> Mutation[models.CreateSuppressionInput, models.SuppressionReference]:
        """Bind createSuppression with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_SUPPRESSION_DEFINITION,
            models.CreateSuppressionInput,
            models.SuppressionReference,
            lambda _: "/suppressions",
            _resource_fields.decode_suppression_reference,
            success_branch="created",
            request_fields=_update_fields.create_suppression,
            read_back=_lookup_suppression,
        )

    def batch_add_suppressions(self) -> Mutation[models.BatchAddSuppressionsInput, models.SuppressionBatch]:
        """Bind batchAddSuppressions with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.BATCH_ADD_SUPPRESSIONS_DEFINITION,
            models.BatchAddSuppressionsInput,
            models.SuppressionBatch,
            lambda _: "/suppressions/batch/add",
            _resource_fields.decode_suppression_batch,
            success_branch="added",
            request_fields=_update_fields.batch_add_suppressions,
            read_back=_lookup_suppression_batch,
        )

    def send_broadcast(self) -> Mutation[models.SendBroadcastInput, models.BroadcastReference]:
        """Bind sendBroadcast with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.SEND_BROADCAST_DEFINITION,
            models.SendBroadcastInput,
            models.BroadcastReference,
            lambda x: f"/broadcasts/{_resource_paths._segment(x.id)}/send",
            _resource_fields.decode_broadcast_reference,
            success_branch="sent",
            request_fields=_update_fields.send_broadcast,
            read_back=_lookup_broadcast,
            accepts=lambda value, result: value.id == result.id,
        )

    def create_domain(self) -> Mutation[models.CreateDomainInput, models.DomainReference]:
        """Bind createDomain with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_DOMAIN_DEFINITION,
            models.CreateDomainInput,
            models.DomainReference,
            lambda _: "/domains",
            _resource_fields.decode_domain_reference,
            success_branch="created",
            request_fields=_update_fields.create_domain,
            read_back=_lookup_create_domain,
        )

    def create_domain_claim(self) -> Mutation[models.CreateDomainClaimInput, models.DomainClaim]:
        """Bind createDomainClaim with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_DOMAIN_CLAIM_DEFINITION,
            models.CreateDomainClaimInput,
            models.DomainClaim,
            lambda _: "/domains/claim",
            _resource_fields.decode_verified_domain_claim,
            success_branch="created",
            request_fields=_update_fields.create_domain_claim,
            read_back=_lookup_create_domain_claim,
        )

    def create_inbox_label(self) -> Mutation[models.CreateInboxLabelInput, models.InboxLabelReference]:
        """Bind createInboxLabel with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_INBOX_LABEL_DEFINITION,
            models.CreateInboxLabelInput,
            models.InboxLabelReference,
            lambda x: _resource_paths.list_inbox_labels(models.ListInboxLabelsInput(inbox_id=x.inbox_id)),
            _resource_fields.decode_inbox_label_reference,
            success_branch="created",
            request_fields=_update_fields.create_inbox_label,
            read_back=_lookup_create_inbox_label,
        )

    def create_segment(self) -> Mutation[models.CreateSegmentInput, models.SegmentReference]:
        """Bind createSegment with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_SEGMENT_DEFINITION,
            models.CreateSegmentInput,
            models.SegmentReference,
            lambda _: "/segments",
            _resource_fields.decode_segment_reference,
            success_branch="created",
            request_fields=_update_fields.create_segment,
            read_back=_lookup_create_segment,
        )

    def create_topic(self) -> Mutation[models.CreateTopicInput, models.TopicReference]:
        """Bind createTopic with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_TOPIC_DEFINITION,
            models.CreateTopicInput,
            models.TopicReference,
            lambda _: "/topics",
            _resource_fields.decode_topic_reference,
            success_branch="created",
            request_fields=_update_fields.create_topic,
            read_back=_lookup_create_topic,
        )

    def create_contact_property(
        self,
    ) -> Mutation[models.CreateContactPropertyInput, models.ContactPropertyReference]:
        """Bind createContactProperty with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_CONTACT_PROPERTY_DEFINITION,
            models.CreateContactPropertyInput,
            models.ContactPropertyReference,
            lambda _: "/contact-properties",
            _resource_fields.decode_contact_property_reference,
            success_branch="created",
            request_fields=_update_fields.create_contact_property,
            read_back=_lookup_create_contact_property,
        )

    def create_webhook(self) -> Mutation[models.CreateWebhookInput, models.WebhookReference]:
        """Bind createWebhook with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_WEBHOOK_DEFINITION,
            models.CreateWebhookInput,
            models.WebhookReference,
            lambda _: "/webhooks",
            _resource_fields.decode_webhook_reference,
            success_branch="created",
            request_fields=_update_fields.create_webhook,
            read_back=_lookup_create_webhook,
        )

    def create_event(self) -> Mutation[models.CreateEventInput, models.EventReference]:
        """Bind createEvent with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_EVENT_DEFINITION,
            models.CreateEventInput,
            models.EventReference,
            lambda _: "/events",
            _resource_fields.decode_event_reference,
            success_branch="created",
            request_fields=_update_fields.create_event,
            read_back=_lookup_create_event,
        )

    def create_broadcast(self) -> Mutation[models.CreateBroadcastInput, models.BroadcastReference]:
        """Bind createBroadcast with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_BROADCAST_DEFINITION,
            models.CreateBroadcastInput,
            models.BroadcastReference,
            lambda _: "/broadcasts",
            _resource_fields.decode_broadcast_reference,
            success_branch="created",
            request_fields=_update_fields.create_broadcast,
            read_back=_lookup_create_broadcast,
        )

    def create_template(self) -> Mutation[models.CreateTemplateInput, models.TemplateReference]:
        """Bind createTemplate with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_TEMPLATE_DEFINITION,
            models.CreateTemplateInput,
            models.TemplateReference,
            lambda _: "/templates",
            _resource_fields.decode_template_reference,
            success_branch="created",
            request_fields=_update_fields.create_template,
            read_back=_lookup_create_template,
        )

    def create_automation(self) -> Mutation[models.CreateAutomationInput, models.AutomationReference]:
        """Bind createAutomation with provider read-back and a bounded resend policy."""
        return _LimitedWrite(
            self,
            definitions.CREATE_AUTOMATION_DEFINITION,
            models.CreateAutomationInput,
            models.AutomationReference,
            lambda _: "/automations",
            _resource_fields.decode_automation_reference,
            success_branch="created",
            request_fields=_update_fields.create_automation,
            read_back=_lookup_create_automation,
        )

    def get_log(self) -> Query[models.GetLogInput, models.RequestLog]:
        """Bind the getLog query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_LOG_DEFINITION,
            models.GetLogInput,
            models.RequestLog,
            _resource_paths.get_log,
            _resource_fields.decode_request_log,
            "found",
            ("id",),
        )

    def get_template(self) -> Query[models.GetTemplateInput, models.Template]:
        """Bind the getTemplate query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_TEMPLATE_DEFINITION,
            models.GetTemplateInput,
            models.Template,
            _resource_paths.get_template,
            _resource_fields.decode_template,
            "found",
            ("id",),
        )

    def list_templates(self) -> Query[models.ListTemplatesInput, models.TemplatePage]:
        """Bind the listTemplates query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_TEMPLATES_DEFINITION,
            models.ListTemplatesInput,
            models.TemplatePage,
            _resource_paths.list_templates,
            _resource_fields.decode_template_page,
            "listed",
        )

    def list_suppressions(self) -> Query[models.ListSuppressionsInput, models.SuppressionPage]:
        """Bind the listSuppressions query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_SUPPRESSIONS_DEFINITION,
            models.ListSuppressionsInput,
            models.SuppressionPage,
            _resource_paths.list_suppressions,
            _resource_fields.decode_suppression_page,
            "listed",
        )

    def get_suppression(self) -> Query[models.GetSuppressionInput, models.Suppression]:
        """Bind the getSuppression query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_SUPPRESSION_DEFINITION,
            models.GetSuppressionInput,
            models.Suppression,
            _resource_paths.get_suppression,
            _resource_fields.decode_suppression,
            "found",
            ("id", "email"),
        )

    def get_webhook(self) -> Query[models.GetWebhookInput, models.Webhook]:
        """Bind the getWebhook query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_WEBHOOK_DEFINITION,
            models.GetWebhookInput,
            models.Webhook,
            _resource_paths.get_webhook,
            _resource_fields.decode_webhook,
            "found",
            ("id",),
        )

    def list_webhooks(self) -> Query[models.ListWebhooksInput, models.WebhookPage]:
        """Bind the listWebhooks query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_WEBHOOKS_DEFINITION,
            models.ListWebhooksInput,
            models.WebhookPage,
            _resource_paths.list_webhooks,
            _resource_fields.decode_webhook_page,
            "listed",
        )

    def list_webhook_events(self) -> Query[models.ListWebhookEventsInput, models.WebhookEventPage]:
        """Bind the listWebhookEvents query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_WEBHOOK_EVENTS_DEFINITION,
            models.ListWebhookEventsInput,
            models.WebhookEventPage,
            _resource_paths.list_webhook_events,
            _resource_fields.decode_webhook_event_page,
            "listed",
        )

    def get_webhook_event(self) -> Query[models.GetWebhookEventInput, models.WebhookEvent]:
        """Bind the getWebhookEvent query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_WEBHOOK_EVENT_DEFINITION,
            models.GetWebhookEventInput,
            models.WebhookEvent,
            _resource_paths.get_webhook_event,
            _resource_fields.decode_webhook_event,
            "found",
            ("id",),
        )

    def list_webhook_event_attempts(
        self,
    ) -> Query[models.ListWebhookEventAttemptsInput, models.WebhookEventAttemptPage]:
        """Bind the listWebhookEventAttempts query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_WEBHOOK_EVENT_ATTEMPTS_DEFINITION,
            models.ListWebhookEventAttemptsInput,
            models.WebhookEventAttemptPage,
            _resource_paths.list_webhook_event_attempts,
            _resource_fields.decode_webhook_event_attempt_page,
            "listed",
        )

    def get_automation(self) -> Query[models.GetAutomationInput, models.Automation]:
        """Bind the getAutomation query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_AUTOMATION_DEFINITION,
            models.GetAutomationInput,
            models.Automation,
            _resource_paths.get_automation,
            _resource_fields.decode_automation,
            "found",
            ("id",),
        )

    def list_automations(self) -> Query[models.ListAutomationsInput, models.AutomationPage]:
        """Bind the listAutomations query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_AUTOMATIONS_DEFINITION,
            models.ListAutomationsInput,
            models.AutomationPage,
            _resource_paths.list_automations,
            _resource_fields.decode_automation_page,
            "listed",
        )

    def list_automation_runs(self) -> Query[models.ListAutomationRunsInput, models.AutomationRunPage]:
        """Bind the listAutomationRuns query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_AUTOMATION_RUNS_DEFINITION,
            models.ListAutomationRunsInput,
            models.AutomationRunPage,
            _resource_paths.list_automation_runs,
            _resource_fields.decode_automation_run_page,
            "listed",
        )

    def get_automation_run(self) -> Query[models.GetAutomationRunInput, models.AutomationRun]:
        """Bind the getAutomationRun query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_AUTOMATION_RUN_DEFINITION,
            models.GetAutomationRunInput,
            models.AutomationRun,
            _resource_paths.get_automation_run,
            _resource_fields.decode_automation_run,
            "found",
            ("id",),
        )

    def get_inbox(self) -> Query[models.GetInboxInput, models.Inbox]:
        """Bind the getInbox query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_INBOX_DEFINITION,
            models.GetInboxInput,
            models.Inbox,
            _resource_paths.get_inbox,
            _resource_fields.decode_inbox,
            "found",
            ("id", "email_address"),
        )

    def list_inboxes(self) -> Query[models.ListInboxesInput, models.InboxPage]:
        """Bind the listInboxes query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_INBOXES_DEFINITION,
            models.ListInboxesInput,
            models.InboxPage,
            _resource_paths.list_inboxes,
            _resource_fields.decode_inbox_page,
            "listed",
        )

    def get_inbox_agent(self) -> Query[models.GetInboxAgentInput, models.InboxAgentSettings]:
        """Bind the getInboxAgent query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_INBOX_AGENT_DEFINITION,
            models.GetInboxAgentInput,
            models.InboxAgentSettings,
            _resource_paths.get_inbox_agent,
            _resource_fields.decode_inbox_agent_settings,
            "found",
        )

    def list_inbox_labels(self) -> Query[models.ListInboxLabelsInput, models.InboxLabelList]:
        """Bind the listInboxLabels query to this client."""
        return _ResourceQuery(
            self,
            definitions.LIST_INBOX_LABELS_DEFINITION,
            models.ListInboxLabelsInput,
            models.InboxLabelList,
            _resource_paths.list_inbox_labels,
            _resource_fields.decode_inbox_label_list,
            "listed",
        )

    def get_inbox_thread(self) -> Query[models.GetInboxThreadInput, models.InboxThreadReference]:
        """Bind the getInboxThread query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_INBOX_THREAD_DEFINITION,
            models.GetInboxThreadInput,
            models.InboxThreadReference,
            _resource_paths.get_inbox_thread,
            _resource_fields.decode_inbox_thread_reference,
            "found",
            ("id",),
        )

    def get_domain_claim(self) -> Query[models.GetDomainClaimInput, models.DomainClaim]:
        """Bind the getDomainClaim query to this client."""
        return _ResourceQuery(
            self,
            definitions.GET_DOMAIN_CLAIM_DEFINITION,
            models.GetDomainClaimInput,
            models.DomainClaim,
            _resource_paths.get_domain_claim,
            _resource_fields.decode_domain_claim,
            "found",
            ("id", "name"),
        )

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def _send(
        self, call: Call, method: str, path: str, body: bytes | None, extra_headers: dict[str, str]
    ) -> httpx.Response | str:
        request = await self._prepare_request(call, method, path, body, extra_headers)
        if isinstance(request, str):
            return request
        response, _ = await send_traced(self.http_client, request)
        return response

    async def _prepare_request(
        self, call: Call, method: str, path: str, body: bytes | None, extra_headers: dict[str, str]
    ) -> httpx.Request | str:
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            if _is_terminal_credential_error(error):
                return "connection credentials are unavailable"
            return _CREDENTIALS_TEMPORARILY_UNAVAILABLE
        try:
            key = credentials.api_key.reveal()
        except AttributeError:
            return "connection credentials are invalid"
        if not isinstance(key, str) or not key.strip() or not is_header_safe_credential(key):
            return "connection credentials are invalid"
        headers = {
            "Authorization": "Bearer " + key,
            "Accept": "application/json",
            "User-Agent": "superdurable-resend/0.1",
            **extra_headers,
        }
        if body is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(
                method, self.base_url + path, content=body, headers=headers
            )
        except (httpx.HTTPError, ValueError):
            return "Resend request could not be built"
        return request


class _LimitedWrite(Generic[Input, Output]):
    """Resend POSTs with a durable send cap and optional provider read-back."""

    def __init__(
        self,
        client: Client,
        definition: MutationDefinition,
        input_type: type[Input],
        empty: Callable[[], Output],
        path: Callable[[Input], str],
        decode: Callable[[object], Output],
        *,
        success_branch: str,
        request_fields: Callable[[Input], object] | None = None,
        read_back: Callable[[Client, Call, Input], Awaitable[None]] | None = None,
        accepts: Callable[[Input, Output], bool] | None = None,
    ) -> None:
        self._client = client
        self._definition = definition
        self._input_type = input_type
        self._empty = empty
        self._path = path
        self._decode = decode
        self._success_branch = success_branch
        self._request_fields = request_fields
        self._read_back = read_back
        self._accepts = accepts

    def definition(self) -> MutationDefinition:
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        return IdempotencyKey(call_id)

    def _retry(
        self, message: str, delay: float = 0, kind: FailureKind = FailureKind.AVAILABILITY
    ) -> MutationAttempt[Output]:
        return MutationAttempt.retry(_failure(self._definition.operation.operation_id, kind, message), delay)

    def _uncertain(self) -> MutationAttempt[Output]:
        failure = _failure(
            self._definition.operation.operation_id,
            FailureKind.TRANSPORT,
            "send cap reached without confirmation",
        )
        return MutationAttempt.uncertain(self._empty(), failure, Receipt())

    async def _can_finish_lookup(self, call: Call, input: Input) -> bool:
        if self._read_back is None:
            return True
        try:
            await self._read_back(self._client, call, input)
            return True
        except (_ResourceLookupUnavailable, ValueError, TypeError):
            return False

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        operation = self._definition.operation.operation_id
        try:
            if not isinstance(input, self._input_type):
                raise ValueError("invalid input type")
            path = self._path(input)
            fields = self._request_fields(input) if self._request_fields else None
            body = (
                None
                if fields is None
                else json.dumps(fields, allow_nan=False, ensure_ascii=False, separators=(",", ":")).encode()
            )
        except (ValueError, TypeError):
            return _mutation_branch(
                operation, DEFECT, self._empty(), FailureKind.VALIDATION, "invalid Resend write input"
            )
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _mutation_branch(
                operation, DEFECT, self._empty(), FailureKind.LOCAL_DEFECT, "dispatch fence is unavailable"
            )
        # The Go connector preserves an unreadable heartbeat and retries without sending.
        if call.context is not None and call.context.has_last_heartbeat_value():
            try:
                call.context.get_last_heartbeat_value(dict[str, Any])
            except Exception:
                return self._retry("create checkpoint cannot be read")
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry("create checkpoint cannot be trusted")
        if decision.kind in (DecisionKind.READ_BACK_REQUIRED, DecisionKind.READ_BACK_THEN_RESEND_ALLOWED):
            if not await self._can_finish_lookup(call, input):
                return self._retry("provider read-back is temporarily unavailable")
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return self._uncertain()
        request = await self._client._prepare_request(call, "POST", path, body, {})
        if isinstance(request, str):
            if decision.prior_send_upper_bound:
                return self._retry("connection unavailable after a possible create")
            try:
                await fence.record_not_sent()
            except Exception:
                return self._retry("no-send checkpoint unavailable")
            return _mutation_branch(operation, DEFECT, self._empty(), FailureKind.AUTHENTICATION, request)
        dispatch = _ResendWriteDispatch(self._client, request)
        try:
            await fence.dispatch(dispatch.send)
        except (CheckpointError, InsufficientAttemptTimeError):
            return self._retry("create dispatch did not start")
        except (ProviderTransportError, WriteWindowTimeoutError):
            pass  # Headers can still prove refusal when the response body was interrupted.
        status = dispatch.status
        if status in (429, 503):
            try:
                await fence.record_can_resend()
            except Exception:
                return self._retry("retry checkpoint unavailable")
            kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
            return self._retry("provider did not process create", dispatch.retry_after, kind)
        if isinstance(dispatch.content, bytes):
            try:
                value = json.loads(dispatch.content, parse_constant=_reject_json_constant)
                if status in (200, 201, 202):
                    confirmed = self._decode(value)
                    if self._accepts is None or self._accepts(input, confirmed):
                        return MutationAttempt.branch_result(self._success_branch, confirmed, Receipt())
                if (
                    decision.prior_send_upper_bound == 0
                    and status in _DEFINITE_REFUSAL_STATUSES
                    and _resource_fields.has_refusal_name(value)
                ):
                    try:
                        await fence.record_can_resend()
                    except Exception:
                        return self._retry("refusal checkpoint unavailable")
                    if status == 404 and any(
                        branch.id == NOT_FOUND for branch in (self._definition.branches or ())
                    ):
                        return _mutation_branch(
                            operation,
                            NOT_FOUND,
                            self._empty(),
                            FailureKind.NOT_FOUND,
                            "provider resource was not found",
                        )
                    return _mutation_branch(
                        operation,
                        PROVIDER_REJECTED,
                        self._empty(),
                        FailureKind.PROVIDER_REJECTION,
                        f"provider rejected the request with HTTP {status}",
                    )
            except (ValueError, TypeError):
                pass  # A malformed acknowledgement leaves the write unconfirmed.
        delay = dispatch.retry_after if status == 408 or status >= 500 or dispatch.content is None else 0
        if decision.prior_send_upper_bound + 1 >= call.max_sends:
            if not await self._can_finish_lookup(call, input):
                return self._retry("provider read-back is unavailable", delay)
            return self._uncertain()
        return self._retry("create outcome is unknown", delay)


class _ResendWriteDispatch:
    def __init__(self, client: Client, request: httpx.Request) -> None:
        self.client = client
        self.request = request
        self.status = 0
        self.retry_after = 0.0
        self.content: bytes | None = None

    async def send(self, deadline: datetime) -> None:
        response, _ = await send_traced(self.client.http_client, self.request)
        try:
            self.status = response.status_code
            self.retry_after = _retry_after_seconds(response)
            content = await _read_success_body(self.client, response)
            if isinstance(content, bytes):
                self.content = content
        finally:
            await response.aclose()


def _event_delivery_fields(value: models.SendEventInput) -> dict[str, object]:
    if not value.event.strip(_resource_paths._GO_SPACE) or bool(value.contact_id) == bool(value.email):
        raise ValueError("event and exactly one contact ID or email are required")
    result: dict[str, object] = {"event": value.event}
    if value.contact_id:
        result["contact_id"] = value.contact_id
    else:
        result["email"] = value.email
    if value.payload is not None:
        result["payload"] = value.payload
    return result


class _ResourceMutation(Generic[Input, Output]):
    def __init__(
        self,
        client: Client,
        definition: MutationDefinition,
        input_type: type[Input],
        empty: Callable[[], Output],
        path: Callable[[Input], str],
        decode: Callable[[object], Output],
        *,
        method: str = "DELETE",
        success_branch: str = "deleted",
        uses_provider_key: bool = False,
        verify_acknowledgement: Callable[[Input, Output], None] | None = None,
        request_fields: Callable[[Input], object] | None = None,
    ) -> None:
        self.client = client
        self._definition = definition
        self._input_type = input_type
        self._empty = empty
        self._path = path
        self._decode = decode
        self._uses_provider_key = uses_provider_key
        self._verify_acknowledgement = verify_acknowledgement
        self._method = method
        self._success_branch = success_branch
        self._request_fields = request_fields

    def definition(self) -> MutationDefinition:
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        operation = self._definition.operation.operation_id
        try:
            if not isinstance(input, self._input_type):
                raise ValueError("invalid Resend input")
            headers: dict[str, str] = {}
            if self._uses_provider_key:
                key = str(call.idempotency_key or "")
                if not key or len(key.encode()) > 256:
                    raise ValueError("invalid provider idempotency key")
                headers["Idempotency-Key"] = key
            path = self._path(input)
            body = (
                json.dumps(
                    self._request_fields(input), allow_nan=False, ensure_ascii=False, separators=(",", ":")
                ).encode()
                if self._request_fields
                else None
            )
        except (ValueError, TypeError):
            return _mutation_branch(
                operation,
                DEFECT,
                self._empty(),
                FailureKind.VALIDATION,
                "invalid Resend resource selection or fields",
            )
        try:
            response = await self.client._send(call, self._method, path, body, headers)
        except ProviderTransportError:
            return MutationAttempt.retry(
                _failure(operation, FailureKind.AVAILABILITY, "provider request failed")
            )
        if response == _CREDENTIALS_TEMPORARILY_UNAVAILABLE:
            return MutationAttempt.retry(_failure(operation, FailureKind.AVAILABILITY, response))
        if isinstance(response, str):
            return _mutation_branch(operation, DEFECT, self._empty(), FailureKind.AUTHENTICATION, response)
        try:
            status = response.status_code
            if status in (429, 408) or status >= 500:
                kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                return MutationAttempt.retry(
                    _failure(operation, kind, _retry_message(status)), _retry_after_seconds(response)
                )
            if status not in (200, 201, 202):
                if status in _DEFINITE_REFUSAL_STATUSES:
                    content = await _read_success_body(self.client, response)
                    if isinstance(content, bytes):
                        try:
                            refused = _resource_fields.has_refusal_name(
                                json.loads(content, parse_constant=_reject_json_constant)
                            )
                        except (ValueError, TypeError):
                            refused = False
                        if refused:
                            if status == 404 and any(
                                branch.id == NOT_FOUND for branch in (self._definition.branches or ())
                            ):
                                return _mutation_branch(
                                    operation,
                                    NOT_FOUND,
                                    self._empty(),
                                    FailureKind.NOT_FOUND,
                                    "provider resource was not found",
                                )
                            return _mutation_branch(
                                operation,
                                PROVIDER_REJECTED,
                                self._empty(),
                                FailureKind.PROVIDER_REJECTION,
                                f"provider rejected the request with HTTP {status}",
                            )
                return MutationAttempt.retry(
                    _failure(
                        operation,
                        FailureKind.AVAILABILITY,
                        f"provider answered HTTP {status}, so the outcome is unknown",
                    )
                )
            content = await _read_success_body(self.client, response)
            if isinstance(content, FailureKind):
                message = (
                    "provider response was interrupted"
                    if content == FailureKind.AVAILABILITY
                    else _invalid_message(content)
                )
                return MutationAttempt.retry(_failure(operation, content, message))
            try:
                value = self._decode(json.loads(content, parse_constant=_reject_json_constant))
                if self._verify_acknowledgement is not None:
                    self._verify_acknowledgement(input, value)
            except (ValueError, TypeError):
                return MutationAttempt.retry(
                    _failure(operation, FailureKind.PROTOCOL, _invalid_message(FailureKind.PROTOCOL))
                )
            return MutationAttempt.branch_result(self._success_branch, value, Receipt())
        finally:
            await response.aclose()


def _email_fields(message: SendEmailInput, batch: bool) -> dict[str, object]:
    def present(value: object) -> bool:
        return isinstance(value, str) and bool(value.strip(_resource_paths._GO_SPACE) if batch else value)

    if (
        not isinstance(message, SendEmailInput)
        or not all(present(field) for field in (message.from_address, message.subject, message.html))
        or not isinstance(message.to, (tuple, list))
        or not message.to
        or (batch and len(message.to) > 50)
        or not all(present(address) for address in message.to)
    ):
        raise ValueError("invalid email fields")
    return {
        "from": message.from_address,
        "to": list(message.to),
        "subject": message.subject,
        "html": message.html,
    }


def _batch_fields(batch: models.SendBatchEmailsInput) -> list[dict[str, object]]:
    if not isinstance(batch.emails, (tuple, list)) or not 1 <= len(batch.emails) <= 100:
        raise ValueError("invalid email batch size")
    return [_email_fields(message, True) for message in batch.emails]


def _batch_size(batch: models.SendBatchEmailsInput, page: models.SentEmailPage) -> None:
    if len(page.data) != len(batch.emails):
        raise ValueError("batch acknowledgement count differs")


class SendEmailOperation(_ResourceMutation[SendEmailInput, SentEmail]):
    """Send one HTML message keyed by the stable Dex call idempotency key."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Resend client is required")
        super().__init__(
            client,
            SEND_EMAIL_DEFINITION,
            SendEmailInput,
            SentEmail,
            lambda message: "/emails",
            _resource_fields.decode_sent_email,
            method="POST",
            success_branch="sent",
            uses_provider_key=True,
            request_fields=lambda message: _email_fields(message, False),
        )


class _ResourceQuery(Generic[Input, Output]):
    def __init__(
        self,
        client: Client,
        definition: QueryDefinition,
        input_type: type[Input],
        empty: Callable[[], Output],
        path: Callable[[Input], str],
        decode: Callable[[object], Output],
        success: str,
        required: tuple[str, ...] = (),
        project: Callable[[Input, Output], Output] | None = None,
    ) -> None:
        if client is None:
            raise ValueError("Resend client is required")
        self.client = client
        self._definition = definition
        self._input_type = input_type
        self._empty = empty
        self._path = path
        self._decode = decode
        self._success = success
        self._required = required
        self._project = project

    def definition(self) -> QueryDefinition:
        """Return this query's manifest identity, branches, and retry defaults."""
        return self._definition

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        """Read once and classify the provider outcome for Dex."""
        operation = self._definition.operation.operation_id
        empty = self._empty()
        try:
            if not isinstance(input, self._input_type):
                raise ValueError("invalid Resend query input")
            path = self._path(input)
        except (ValueError, TypeError):
            return _query_branch(
                operation, DEFECT, empty, FailureKind.VALIDATION, "invalid Resend query input"
            )
        try:
            response = await self.client._send(call, "GET", path, None, {})
        except ProviderTransportError:
            return QueryAttempt.retry(
                _failure(operation, FailureKind.AVAILABILITY, "provider request failed")
            )
        if response == _CREDENTIALS_TEMPORARILY_UNAVAILABLE:
            return QueryAttempt.retry(_failure(operation, FailureKind.AVAILABILITY, response))
        if isinstance(response, str):
            return _query_branch(operation, DEFECT, empty, FailureKind.AUTHENTICATION, response)
        try:
            status = response.status_code
            if status == 429 or status == 408 or status >= 500:
                kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                return QueryAttempt.retry(
                    _failure(operation, kind, _retry_message(status)), _retry_after_seconds(response)
                )
            if status == 404 and any(branch.id == NOT_FOUND for branch in (self._definition.branches or ())):
                return _query_branch(
                    operation, NOT_FOUND, empty, FailureKind.NOT_FOUND, "provider resource was not found"
                )
            if status != 200:
                return _query_branch(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected the request with HTTP {status}",
                )
            content = await _read_success_body(self.client, response)
            if isinstance(content, FailureKind):
                if content == FailureKind.AVAILABILITY:
                    return QueryAttempt.retry(
                        _failure(operation, content, "provider response was interrupted")
                    )
                return _query_branch(operation, INVALID_RESPONSE, empty, content, _invalid_message(content))
            try:
                document = json.loads(
                    content,
                    parse_constant=_reject_json_constant,
                )
                if not isinstance(document, dict):
                    raise ValueError("invalid Resend resource")
                result = self._decode(document)
                if self._project is not None:
                    result = self._project(input, result)
                if any(not getattr(result, field) for field in self._required):
                    raise ValueError("incomplete Resend resource")
            except (ValueError, TypeError, UnicodeDecodeError):
                return _query_branch(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.PROTOCOL,
                    _invalid_message(FailureKind.PROTOCOL),
                )
            return QueryAttempt.branch_result(self._success, result, Receipt())
        finally:
            await response.aclose()


def _reject_json_constant(value: str) -> None:
    raise ValueError("invalid Resend JSON number")


class GetEmailOperation(_ResourceQuery[GetEmailInput, Email]):
    """Read a stored email and return its public metadata."""

    def __init__(self, client: Client) -> None:
        super().__init__(
            client,
            GET_EMAIL_DEFINITION,
            GetEmailInput,
            Email,
            _resource_paths.get_email,
            _resource_fields.decode_email,
            FOUND,
            ("id",),
        )


async def _read_success_body(client: Client, response: httpx.Response) -> bytes | FailureKind:
    try:
        return await read_bounded_body(response, client.max_response_bytes)
    except BodyTooLargeError:
        return FailureKind.RESPONSE_TOO_LARGE
    except ProviderTransportError:
        return FailureKind.AVAILABILITY


def _retry_after_seconds(response: httpx.Response) -> float:
    return parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))


def _retry_message(status: int) -> str:
    if status == 429:
        return "provider rate limited the request"
    return "provider is temporarily unavailable"


def _invalid_message(kind: FailureKind) -> str:
    if kind == FailureKind.RESPONSE_TOO_LARGE:
        return "provider response exceeded the configured limit"
    return "provider response is incomplete or malformed"


_DEFINITE_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))


def _is_terminal_credential_error(error: BaseException) -> bool:
    """Report a resolve failure no later attempt clears; every other resolve error is transient."""
    # Imported here because the generated connection module imports this client.
    from ._generated.connection import is_credential_material_error

    return is_credential_material_error(error) or isinstance(
        error,
        (
            ReauthorizationRequiredError,
            ObjectNotFoundError,
            ConnectionNotSelectedError,
            CredentialBrokerRejectedError,
        ),
    )


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, CONNECTOR_ID, operation, message)


def _query_branch(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, value, Receipt(), _failure(operation, kind, message))


def _mutation_branch(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, value, Receipt(), _failure(operation, kind, message))


def _decode_object(content: bytes) -> dict[str, Any]:
    document = json.loads(content)
    if not isinstance(document, dict):
        raise ValueError
    return document


def _required_string(document: dict[str, Any], name: str) -> str:
    value = _optional_string(document, name)
    if not value:
        raise ValueError
    return value


def _optional_string(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


Config.__doc__ = "Resend HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Resend API key, resolved anew for every provider attempt."


class _ResourceLookupUnavailable(Exception):
    """The current provider state could not be established during recovery."""


async def _lookup_resource(
    client: Client, call: Call, path: str, *, allow_null_detail: bool = False
) -> object | None:
    try:
        response = await client._send(call, "GET", path, None, {})
        if isinstance(response, str):
            raise _ResourceLookupUnavailable
        try:
            if response.status_code == 404:
                return None
            if response.status_code != 200:
                raise _ResourceLookupUnavailable
            body = await _read_success_body(client, response)
            if not isinstance(body, bytes):
                raise _ResourceLookupUnavailable
            content = json.loads(body, parse_constant=_reject_json_constant)
            if allow_null_detail and content is None:
                return {}
            if not isinstance(content, dict):
                raise _ResourceLookupUnavailable
            return content
        finally:
            await response.aclose()
    except (ProviderTransportError, httpx.HTTPError, ValueError, UnicodeError) as error:
        raise _ResourceLookupUnavailable from error


async def _lookup_contact(client: Client, call: Call, data: models.CreateContactInput) -> None:
    value = await _lookup_resource(client, call, "/contacts/" + _resource_paths._segment(data.email))
    if value is not None:
        resource = _resource_fields.decode_contact(value)
        if not resource.id or not resource.email:
            raise _ResourceLookupUnavailable


async def _lookup_inbox(client: Client, call: Call, data: models.CreateInboxInput) -> None:
    value = await _lookup_resource(client, call, "/inboxes/" + _resource_paths._segment(data.email_address))
    if value is not None:
        resource = _resource_fields.decode_inbox(value)
        if not resource.id or not resource.email_address:
            raise _ResourceLookupUnavailable


async def _lookup_suppression(client: Client, call: Call, data: models.CreateSuppressionInput) -> None:
    value = await _lookup_resource(client, call, "/suppressions/" + _resource_paths._segment(data.email))
    if value is not None:
        resource = _resource_fields.decode_suppression(value)
        if not resource.id or not resource.email:
            raise _ResourceLookupUnavailable


def _same_folded_text(left: str, right: str) -> bool:
    return left.translate(_simple_fold_map()) == right.translate(_simple_fold_map())


@functools.cache
def _simple_fold_map() -> dict[int, str]:
    classes: list[str] = json.loads(
        resources.files("dex_connectors.resend")
        .joinpath("_generated", "data", "unicode-simple-fold.json")
        .read_bytes()
    )
    return {ord(character): group[0] for group in classes for character in group}


async def _lookup_suppression_batch(
    client: Client, call: Call, data: models.BatchAddSuppressionsInput
) -> None:
    for email in data.emails:
        value = await _lookup_resource(client, call, "/suppressions/" + _resource_paths._segment(email))
        if value is None:
            return
        suppression = _resource_fields.decode_suppression(value)
        if not suppression.id or not suppression.email:
            raise _ResourceLookupUnavailable
        if not _same_folded_text(suppression.email, email):
            return


async def _lookup_broadcast(client: Client, call: Call, data: models.SendBroadcastInput) -> None:
    value = await _lookup_resource(client, call, "/broadcasts/" + _resource_paths._segment(data.id))
    if value is not None and _resource_fields.decode_broadcast(value).id != data.id:
        raise _ResourceLookupUnavailable


class _ResourceWithID(Protocol):
    @property
    def id(self) -> str: ...


_PageRow = TypeVar("_PageRow", bound=_ResourceWithID, covariant=True)


class _ResourcePage(Protocol[_PageRow]):
    @property
    def data(self) -> tuple[_PageRow, ...]: ...

    @property
    def has_more(self) -> bool: ...


async def _collection_records(
    client: Client, call: Call, path: str, decode_page: Callable[[object], _ResourcePage[_PageRow]]
) -> AsyncIterator[_PageRow]:
    cursor = ""
    for _ in range(100):
        value = await _lookup_resource(client, call, path + _resource_paths._page(100, cursor))
        if value is None:
            raise _ResourceLookupUnavailable
        page = decode_page(value)
        for record in page.data:
            yield record
        if not page.has_more:
            return
        if not page.data or page.data[-1].id == cursor:
            raise _ResourceLookupUnavailable
        cursor = page.data[-1].id
    raise _ResourceLookupUnavailable


async def _lookup_create_segment(client: Client, call: Call, data: models.CreateSegmentInput) -> None:
    async for segment in _collection_records(client, call, "/segments", _resource_fields.decode_segment_page):
        if _same_folded_text(segment.name, data.name):
            return


async def _lookup_create_topic(client: Client, call: Call, data: models.CreateTopicInput) -> None:
    async for topic in _collection_records(client, call, "/topics", _resource_fields.decode_topic_page):
        if _same_folded_text(topic.name, data.name):
            return


async def _lookup_create_contact_property(
    client: Client, call: Call, data: models.CreateContactPropertyInput
) -> None:
    async for contact_property in _collection_records(
        client, call, "/contact-properties", _resource_fields.decode_contact_property_page
    ):
        if contact_property.key == data.key:
            return


async def _lookup_create_domain(client: Client, call: Call, data: models.CreateDomainInput) -> None:
    value = await _lookup_resource(client, call, "/domains")
    if value is not None:
        page = _resource_fields.decode_domain_page(value)
        if page.has_more and not any(
            domain.id and _same_folded_text(domain.name, data.name) for domain in page.data
        ):
            raise _ResourceLookupUnavailable


async def _lookup_create_domain_claim(
    client: Client, call: Call, data: models.CreateDomainClaimInput
) -> None:
    value = await _lookup_resource(client, call, "/domains")
    if value is None:
        return
    page = _resource_fields.decode_domain_page(value)
    for domain in page.data:
        if _same_folded_text(domain.name, data.name):
            path = _resource_paths.get_domain_claim(models.GetDomainClaimInput(domain_id=domain.id))
            claim = await _lookup_resource(client, call, path)
            if claim is not None:
                _resource_fields.decode_verified_domain_claim(claim)
            return
    if page.has_more:
        raise _ResourceLookupUnavailable


async def _lookup_create_inbox_label(client: Client, call: Call, data: models.CreateInboxLabelInput) -> None:
    path = _resource_paths.list_inbox_labels(models.ListInboxLabelsInput(inbox_id=data.inbox_id))
    value = await _lookup_resource(client, call, path)
    if value is not None:
        _resource_fields.decode_inbox_label_list(value)


async def _lookup_create_webhook(client: Client, call: Call, data: models.CreateWebhookInput) -> None:
    confirmed_id = ""
    async for webhook in _collection_records(client, call, "/webhooks", _resource_fields.decode_webhook_page):
        if webhook.endpoint == data.endpoint and webhook.events == data.events:
            if confirmed_id:
                return
            confirmed_id = webhook.id


async def _lookup_create_event(client: Client, call: Call, data: models.CreateEventInput) -> None:
    confirmed_id = ""
    async for event in _collection_records(
        client,
        call,
        "/events",
        functools.partial(_resource_fields.decode_event_page, preserve_nil_schema=True),
    ):
        if event.name == data.name and event.schema == data.schema:
            if confirmed_id:
                return
            confirmed_id = event.id


async def _lookup_detail(client: Client, call: Call, collection: str, identifier: str) -> object:
    value = await _lookup_resource(
        client, call, collection + "/" + quote(identifier, safe="$&+:=@"), allow_null_detail=True
    )
    if value is None:
        raise _ResourceLookupUnavailable
    return value


async def _lookup_create_broadcast(client: Client, call: Call, data: models.CreateBroadcastInput) -> None:
    async for broadcast in _collection_records(
        client, call, "/broadcasts", _resource_fields.decode_broadcast_page
    ):
        if broadcast.name == data.name:
            detail = await _lookup_detail(client, call, "/broadcasts", broadcast.id)
            _resource_fields.validate_broadcast_detail(detail)
            return


async def _lookup_create_template(client: Client, call: Call, data: models.CreateTemplateInput) -> None:
    confirmed_id = ""
    async for candidate in _collection_records(
        client, call, "/templates", _resource_fields.decode_template_page
    ):
        if candidate.name != data.name or (data.alias and candidate.alias != data.alias):
            continue
        detail = await _lookup_detail(client, call, "/templates", candidate.id)
        if _resource_fields.template_details_match(detail, data):
            if confirmed_id:
                return
            confirmed_id = candidate.id


async def _lookup_create_automation(client: Client, call: Call, data: models.CreateAutomationInput) -> None:
    confirmed_id = ""
    async for candidate in _collection_records(
        client, call, "/automations", _resource_fields.decode_automation_page
    ):
        if candidate.name != data.name or candidate.status != (data.status or "disabled"):
            continue
        detail = await _lookup_detail(client, call, "/automations", candidate.id)
        if _resource_fields.automation_details_match(detail, data):
            if confirmed_id:
                return
            confirmed_id = candidate.id
