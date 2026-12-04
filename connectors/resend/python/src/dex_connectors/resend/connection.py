# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Resend connection and project credential binding."""

from collections.abc import Callable
from typing import Any as Any
from typing import Generic, TypedDict, TypeVar, Unpack

import httpx as httpx
from dex_connectors.sdk import Call as Call
from dex_connectors.sdk import (
    CallID,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
)
from dex_connectors.sdk import ConnectionRef as ConnectionRef
from dex_connectors.sdk import Mutation as Mutation
from dex_connectors.sdk import Query as Query
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey as ConnectionKey
from dex_connectors.sdk.projectconfig import LoadedProject as LoadedProject

from . import models
from ._generated import definitions
from ._generated.connection import Connection as _GeneratedConnection
from ._generated.connection import _decode_config, _ProjectCredentialSource
from .client import CONNECTOR_ID as CONNECTOR_ID
from .client import GET_EMAIL_DEFINITION as GET_EMAIL_DEFINITION
from .client import SEND_EMAIL_DEFINITION as SEND_EMAIL_DEFINITION
from .client import Client as Client
from .client import Config as Config
from .client import Credentials as Credentials
from .models import Email as Email
from .models import GetEmailInput as GetEmailInput
from .models import SendEmailInput as SendEmailInput
from .models import SentEmail as SentEmail

Input = TypeVar("Input")
Output = TypeVar("Output")


class _OperationBindings(TypedDict, total=False):
    list_emails: Query[models.ListEmailsInput, models.EmailPage]
    get_topic: Query[models.GetTopicInput, models.Topic]
    list_topics: Query[models.ListTopicsInput, models.TopicPage]
    list_email_attachments: Query[models.ListEmailAttachmentsInput, models.EmailAttachmentPage]
    get_email_attachment: Query[models.GetEmailAttachmentInput, models.EmailAttachment]
    list_received_emails: Query[models.ListReceivedEmailsInput, models.ReceivedEmailPage]
    get_received_email: Query[models.GetReceivedEmailInput, models.ReceivedEmail]
    list_received_email_attachments: Query[
        models.ListReceivedEmailAttachmentsInput, models.EmailAttachmentPage
    ]
    get_received_email_attachment: Query[models.GetReceivedEmailAttachmentInput, models.EmailAttachment]
    get_segment: Query[models.GetSegmentInput, models.Segment]
    list_segments: Query[models.ListSegmentsInput, models.SegmentPage]
    list_segment_contacts: Query[models.ListSegmentContactsInput, models.ContactPage]
    list_contact_segments: Query[models.ListContactSegmentsInput, models.SegmentPage]
    get_contact_topics: Query[models.GetContactTopicsInput, models.ContactTopicPage]
    list_contact_imports: Query[models.ListContactImportsInput, models.ContactImportPage]
    get_contact_import: Query[models.GetContactImportInput, models.ContactImport]
    get_broadcast: Query[models.GetBroadcastInput, models.Broadcast]
    list_broadcasts: Query[models.ListBroadcastsInput, models.BroadcastPage]
    list_broadcast_clicked_links: Query[
        models.ListBroadcastClickedLinksInput, models.BroadcastClickedLinkPage
    ]
    get_contact: Query[models.GetContactInput, models.Contact]
    list_contacts: Query[models.ListContactsInput, models.ContactPage]
    get_domain: Query[models.GetDomainInput, models.Domain]
    list_domains: Query[models.ListDomainsInput, models.DomainPage]
    list_logs: Query[models.ListLogsInput, models.RequestLogPage]
    list_inbox_threads: Query[models.ListInboxThreadsInput, models.InboxThreadPage]
    search_inbox_threads: Query[models.SearchInboxThreadsInput, models.InboxThreadPage]
    list_inbox_thread_emails: Query[models.ListInboxThreadEmailsInput, models.InboxThreadEmailPage]
    get_inbox_thread_email: Query[models.GetInboxThreadEmailInput, models.InboxThreadEmail]
    list_inbox_drafts: Query[models.ListInboxDraftsInput, models.InboxDraftPage]
    get_inbox_draft: Query[models.GetInboxDraftInput, models.InboxDraft]
    list_broadcast_recipients: Query[models.ListBroadcastRecipientsInput, models.BroadcastRecipientPage]
    get_contact_property: Query[models.GetContactPropertyInput, models.ContactProperty]
    list_contact_properties: Query[models.ListContactPropertiesInput, models.ContactPropertyPage]
    get_event: Query[models.GetEventInput, models.Event]
    list_events: Query[models.ListEventsInput, models.EventPage]
    get_usage: Query[models.GetUsageInput, models.AccountUsage]
    get_email_metrics: Query[models.GetEmailMetricsInput, models.EmailMetrics]
    delete_contact: Mutation[models.DeleteContactInput, models.DeletedContact]
    delete_domain: Mutation[models.DeleteDomainInput, models.DeletedDomain]
    delete_topic: Mutation[models.DeleteTopicInput, models.DeletedTopic]
    delete_segment: Mutation[models.DeleteSegmentInput, models.DeletedSegment]
    delete_contact_property: Mutation[models.DeleteContactPropertyInput, models.DeletedContactProperty]
    delete_broadcast: Mutation[models.DeleteBroadcastInput, models.DeletedBroadcast]
    delete_template: Mutation[models.DeleteTemplateInput, models.DeletedTemplate]
    delete_suppression: Mutation[models.DeleteSuppressionInput, models.DeletedSuppression]
    delete_webhook: Mutation[models.DeleteWebhookInput, models.DeletedWebhook]
    delete_event: Mutation[models.DeleteEventInput, models.DeletedEvent]
    delete_automation: Mutation[models.DeleteAutomationInput, models.DeletedAutomation]
    delete_inbox: Mutation[models.DeleteInboxInput, models.DeletedInbox]
    delete_inbox_label: Mutation[models.DeleteInboxLabelInput, models.DeletedInboxLabel]
    delete_inbox_thread: Mutation[models.DeleteInboxThreadInput, models.DeletedInboxThread]
    delete_inbox_draft: Mutation[models.DeleteInboxDraftInput, models.DeletedInboxDraft]
    stop_automation: Mutation[models.StopAutomationInput, models.AutomationStatus]
    publish_template: Mutation[models.PublishTemplateInput, models.TemplateReference]
    cancel_broadcast: Mutation[models.CancelBroadcastInput, models.BroadcastReference]
    verify_domain: Mutation[models.VerifyDomainInput, models.DomainReference]
    cancel_scheduled_email: Mutation[models.CancelScheduledEmailInput, models.EmailReference]
    verify_domain_claim: Mutation[models.VerifyDomainClaimInput, models.DomainClaim]
    add_contact_to_segment: Mutation[models.ContactSegmentInput, models.ContactSegmentReference]
    remove_contact_from_segment: Mutation[models.ContactSegmentInput, models.RemovedContactSegment]
    update_contact: Mutation[models.UpdateContactInput, models.ContactReference]
    update_domain: Mutation[models.UpdateDomainInput, models.DomainReference]
    update_segment: Mutation[models.UpdateSegmentInput, models.SegmentReference]
    update_topic: Mutation[models.UpdateTopicInput, models.TopicReference]
    update_inbox_label: Mutation[models.UpdateInboxLabelInput, models.InboxLabelReference]
    update_inbox: Mutation[models.UpdateInboxInput, models.InboxReference]
    update_inbox_thread: Mutation[models.UpdateInboxThreadInput, models.InboxThreadReference]
    add_inbox_thread_labels: Mutation[models.ChangeInboxThreadLabelsInput, models.InboxThreadLabelList]
    set_inbox_thread_labels: Mutation[models.ChangeInboxThreadLabelsInput, models.InboxThreadLabelList]
    remove_inbox_thread_label: Mutation[models.RemoveInboxThreadLabelInput, models.InboxThreadLabelList]
    update_inbox_agent: Mutation[models.UpdateInboxAgentInput, models.InboxAgentReference]
    update_broadcast: Mutation[models.UpdateBroadcastInput, models.BroadcastReference]
    update_webhook: Mutation[models.UpdateWebhookInput, models.WebhookReference]
    update_inbox_draft: Mutation[models.UpdateInboxDraftInput, models.InboxDraftReference]
    send_batch_emails: Mutation[models.SendBatchEmailsInput, models.SentEmailPage]
    update_event: Mutation[models.UpdateEventInput, models.EventReference]
    update_scheduled_email: Mutation[models.UpdateScheduledEmailInput, models.EmailReference]
    update_contact_property: Mutation[models.UpdateContactPropertyInput, models.ContactPropertyReference]
    update_contact_topics: Mutation[models.UpdateContactTopicsInput, models.UpdatedContactTopics]
    update_template: Mutation[models.UpdateTemplateInput, models.TemplateReference]
    update_automation: Mutation[models.UpdateAutomationInput, models.AutomationReference]
    batch_remove_suppressions: Mutation[models.BatchRemoveSuppressionsInput, models.RemovedSuppressionBatch]
    reply_inbox_thread_email: Mutation[models.ReplyInboxThreadEmailInput, models.SentInboxThreadEmail]
    forward_inbox_thread_email: Mutation[models.ForwardInboxThreadEmailInput, models.SentInboxThreadEmail]
    create_inbox_draft: Mutation[models.CreateInboxDraftInput, models.InboxDraftReference]
    send_inbox_draft: Mutation[models.SendInboxDraftInput, models.SentInboxDraft]
    duplicate_automation: Mutation[models.DuplicateAutomationInput, models.AutomationReference]
    duplicate_broadcast: Mutation[models.DuplicateBroadcastInput, models.BroadcastReference]
    duplicate_template: Mutation[models.DuplicateTemplateInput, models.TemplateReference]
    replay_webhook_event: Mutation[models.ReplayWebhookEventInput, models.WebhookEvent]
    send_event: Mutation[models.SendEventInput, models.EventSendReference]
    create_contact: Mutation[models.CreateContactInput, models.ContactReference]
    create_inbox: Mutation[models.CreateInboxInput, models.InboxReference]
    create_suppression: Mutation[models.CreateSuppressionInput, models.SuppressionReference]
    batch_add_suppressions: Mutation[models.BatchAddSuppressionsInput, models.SuppressionBatch]
    send_broadcast: Mutation[models.SendBroadcastInput, models.BroadcastReference]
    create_domain: Mutation[models.CreateDomainInput, models.DomainReference]
    create_domain_claim: Mutation[models.CreateDomainClaimInput, models.DomainClaim]
    create_inbox_label: Mutation[models.CreateInboxLabelInput, models.InboxLabelReference]
    create_segment: Mutation[models.CreateSegmentInput, models.SegmentReference]
    create_topic: Mutation[models.CreateTopicInput, models.TopicReference]
    create_contact_property: Mutation[models.CreateContactPropertyInput, models.ContactPropertyReference]
    create_webhook: Mutation[models.CreateWebhookInput, models.WebhookReference]
    create_event: Mutation[models.CreateEventInput, models.EventReference]
    create_broadcast: Mutation[models.CreateBroadcastInput, models.BroadcastReference]
    create_template: Mutation[models.CreateTemplateInput, models.TemplateReference]
    create_automation: Mutation[models.CreateAutomationInput, models.AutomationReference]
    get_log: Query[models.GetLogInput, models.RequestLog]
    get_template: Query[models.GetTemplateInput, models.Template]
    list_templates: Query[models.ListTemplatesInput, models.TemplatePage]
    list_suppressions: Query[models.ListSuppressionsInput, models.SuppressionPage]
    get_suppression: Query[models.GetSuppressionInput, models.Suppression]
    get_webhook: Query[models.GetWebhookInput, models.Webhook]
    list_webhooks: Query[models.ListWebhooksInput, models.WebhookPage]
    list_webhook_events: Query[models.ListWebhookEventsInput, models.WebhookEventPage]
    get_webhook_event: Query[models.GetWebhookEventInput, models.WebhookEvent]
    list_webhook_event_attempts: Query[models.ListWebhookEventAttemptsInput, models.WebhookEventAttemptPage]
    get_automation: Query[models.GetAutomationInput, models.Automation]
    list_automations: Query[models.ListAutomationsInput, models.AutomationPage]
    list_automation_runs: Query[models.ListAutomationRunsInput, models.AutomationRunPage]
    get_automation_run: Query[models.GetAutomationRunInput, models.AutomationRun]
    get_inbox: Query[models.GetInboxInput, models.Inbox]
    list_inboxes: Query[models.ListInboxesInput, models.InboxPage]
    get_inbox_agent: Query[models.GetInboxAgentInput, models.InboxAgentSettings]
    list_inbox_labels: Query[models.ListInboxLabelsInput, models.InboxLabelList]
    get_inbox_thread: Query[models.GetInboxThreadInput, models.InboxThreadReference]
    get_domain_claim: Query[models.GetDomainClaimInput, models.DomainClaim]


class _UnboundQuery(Generic[Input, Output]):
    def __init__(self, definition: QueryDefinition) -> None:
        self._definition = definition

    def definition(self) -> QueryDefinition:
        return self._definition

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        raise ValueError(f"Resend query {self._definition.operation.operation_id} was not bound")


def _query(
    override: Query[Input, Output] | None,
    client: Client | None,
    factory: Callable[[Client], Query[Input, Output]],
    definition: QueryDefinition,
) -> Query[Input, Output]:
    if override is not None:
        return override
    if client is not None:
        return factory(client)
    return _UnboundQuery(definition)


class _UnboundMutation(Generic[Input, Output]):
    def __init__(self, definition: MutationDefinition) -> None:
        self._definition = definition

    def definition(self) -> MutationDefinition:
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        raise ValueError(f"Resend mutation {self._definition.operation.operation_id} was not bound")


def _mutation(
    override: Mutation[Input, Output] | None,
    client: Client | None,
    factory: Callable[[Client], Mutation[Input, Output]],
    definition: MutationDefinition,
) -> Mutation[Input, Output]:
    if override is not None:
        return override
    if client is not None:
        return factory(client)
    return _UnboundMutation(definition)


class Connection(_GeneratedConnection):
    """Named Resend operations. Explicit overrides take precedence over the client's operations."""

    __slots__ = ()

    def __init__(
        self,
        reference: ConnectionRef,
        send_email: Mutation[SendEmailInput, SentEmail],
        get_email: Query[GetEmailInput, Email],
        client: Client | None = None,
        **queries: Unpack[_OperationBindings],
    ) -> None:
        """Bind email operations and query overrides. A client supplies the remaining queries."""
        super().__init__(
            reference,
            send_email,
            get_email,
            list_emails=_query(
                queries.get("list_emails"), client, Client.list_emails, definitions.LIST_EMAILS_DEFINITION
            ),
            get_topic=_query(
                queries.get("get_topic"), client, Client.get_topic, definitions.GET_TOPIC_DEFINITION
            ),
            list_topics=_query(
                queries.get("list_topics"), client, Client.list_topics, definitions.LIST_TOPICS_DEFINITION
            ),
            list_email_attachments=_query(
                queries.get("list_email_attachments"),
                client,
                Client.list_email_attachments,
                definitions.LIST_EMAIL_ATTACHMENTS_DEFINITION,
            ),
            get_email_attachment=_query(
                queries.get("get_email_attachment"),
                client,
                Client.get_email_attachment,
                definitions.GET_EMAIL_ATTACHMENT_DEFINITION,
            ),
            list_received_emails=_query(
                queries.get("list_received_emails"),
                client,
                Client.list_received_emails,
                definitions.LIST_RECEIVED_EMAILS_DEFINITION,
            ),
            get_received_email=_query(
                queries.get("get_received_email"),
                client,
                Client.get_received_email,
                definitions.GET_RECEIVED_EMAIL_DEFINITION,
            ),
            list_received_email_attachments=_query(
                queries.get("list_received_email_attachments"),
                client,
                Client.list_received_email_attachments,
                definitions.LIST_RECEIVED_EMAIL_ATTACHMENTS_DEFINITION,
            ),
            get_received_email_attachment=_query(
                queries.get("get_received_email_attachment"),
                client,
                Client.get_received_email_attachment,
                definitions.GET_RECEIVED_EMAIL_ATTACHMENT_DEFINITION,
            ),
            get_segment=_query(
                queries.get("get_segment"), client, Client.get_segment, definitions.GET_SEGMENT_DEFINITION
            ),
            list_segments=_query(
                queries.get("list_segments"),
                client,
                Client.list_segments,
                definitions.LIST_SEGMENTS_DEFINITION,
            ),
            list_segment_contacts=_query(
                queries.get("list_segment_contacts"),
                client,
                Client.list_segment_contacts,
                definitions.LIST_SEGMENT_CONTACTS_DEFINITION,
            ),
            list_contact_segments=_query(
                queries.get("list_contact_segments"),
                client,
                Client.list_contact_segments,
                definitions.LIST_CONTACT_SEGMENTS_DEFINITION,
            ),
            get_contact_topics=_query(
                queries.get("get_contact_topics"),
                client,
                Client.get_contact_topics,
                definitions.GET_CONTACT_TOPICS_DEFINITION,
            ),
            list_contact_imports=_query(
                queries.get("list_contact_imports"),
                client,
                Client.list_contact_imports,
                definitions.LIST_CONTACT_IMPORTS_DEFINITION,
            ),
            get_contact_import=_query(
                queries.get("get_contact_import"),
                client,
                Client.get_contact_import,
                definitions.GET_CONTACT_IMPORT_DEFINITION,
            ),
            get_broadcast=_query(
                queries.get("get_broadcast"),
                client,
                Client.get_broadcast,
                definitions.GET_BROADCAST_DEFINITION,
            ),
            list_broadcasts=_query(
                queries.get("list_broadcasts"),
                client,
                Client.list_broadcasts,
                definitions.LIST_BROADCASTS_DEFINITION,
            ),
            list_broadcast_clicked_links=_query(
                queries.get("list_broadcast_clicked_links"),
                client,
                Client.list_broadcast_clicked_links,
                definitions.LIST_BROADCAST_CLICKED_LINKS_DEFINITION,
            ),
            get_contact=_query(
                queries.get("get_contact"), client, Client.get_contact, definitions.GET_CONTACT_DEFINITION
            ),
            list_contacts=_query(
                queries.get("list_contacts"),
                client,
                Client.list_contacts,
                definitions.LIST_CONTACTS_DEFINITION,
            ),
            get_domain=_query(
                queries.get("get_domain"), client, Client.get_domain, definitions.GET_DOMAIN_DEFINITION
            ),
            list_domains=_query(
                queries.get("list_domains"), client, Client.list_domains, definitions.LIST_DOMAINS_DEFINITION
            ),
            list_logs=_query(
                queries.get("list_logs"), client, Client.list_logs, definitions.LIST_LOGS_DEFINITION
            ),
            list_inbox_threads=_query(
                queries.get("list_inbox_threads"),
                client,
                Client.list_inbox_threads,
                definitions.LIST_INBOX_THREADS_DEFINITION,
            ),
            search_inbox_threads=_query(
                queries.get("search_inbox_threads"),
                client,
                Client.search_inbox_threads,
                definitions.SEARCH_INBOX_THREADS_DEFINITION,
            ),
            list_inbox_thread_emails=_query(
                queries.get("list_inbox_thread_emails"),
                client,
                Client.list_inbox_thread_emails,
                definitions.LIST_INBOX_THREAD_EMAILS_DEFINITION,
            ),
            get_inbox_thread_email=_query(
                queries.get("get_inbox_thread_email"),
                client,
                Client.get_inbox_thread_email,
                definitions.GET_INBOX_THREAD_EMAIL_DEFINITION,
            ),
            list_inbox_drafts=_query(
                queries.get("list_inbox_drafts"),
                client,
                Client.list_inbox_drafts,
                definitions.LIST_INBOX_DRAFTS_DEFINITION,
            ),
            get_inbox_draft=_query(
                queries.get("get_inbox_draft"),
                client,
                Client.get_inbox_draft,
                definitions.GET_INBOX_DRAFT_DEFINITION,
            ),
            list_broadcast_recipients=_query(
                queries.get("list_broadcast_recipients"),
                client,
                Client.list_broadcast_recipients,
                definitions.LIST_BROADCAST_RECIPIENTS_DEFINITION,
            ),
            get_contact_property=_query(
                queries.get("get_contact_property"),
                client,
                Client.get_contact_property,
                definitions.GET_CONTACT_PROPERTY_DEFINITION,
            ),
            list_contact_properties=_query(
                queries.get("list_contact_properties"),
                client,
                Client.list_contact_properties,
                definitions.LIST_CONTACT_PROPERTIES_DEFINITION,
            ),
            get_event=_query(
                queries.get("get_event"), client, Client.get_event, definitions.GET_EVENT_DEFINITION
            ),
            list_events=_query(
                queries.get("list_events"), client, Client.list_events, definitions.LIST_EVENTS_DEFINITION
            ),
            get_usage=_query(
                queries.get("get_usage"), client, Client.get_usage, definitions.GET_USAGE_DEFINITION
            ),
            get_email_metrics=_query(
                queries.get("get_email_metrics"),
                client,
                Client.get_email_metrics,
                definitions.GET_EMAIL_METRICS_DEFINITION,
            ),
            delete_contact=_mutation(
                queries.get("delete_contact"),
                client,
                Client.delete_contact,
                definitions.DELETE_CONTACT_DEFINITION,
            ),
            delete_domain=_mutation(
                queries.get("delete_domain"),
                client,
                Client.delete_domain,
                definitions.DELETE_DOMAIN_DEFINITION,
            ),
            delete_topic=_mutation(
                queries.get("delete_topic"), client, Client.delete_topic, definitions.DELETE_TOPIC_DEFINITION
            ),
            delete_segment=_mutation(
                queries.get("delete_segment"),
                client,
                Client.delete_segment,
                definitions.DELETE_SEGMENT_DEFINITION,
            ),
            delete_contact_property=_mutation(
                queries.get("delete_contact_property"),
                client,
                Client.delete_contact_property,
                definitions.DELETE_CONTACT_PROPERTY_DEFINITION,
            ),
            delete_broadcast=_mutation(
                queries.get("delete_broadcast"),
                client,
                Client.delete_broadcast,
                definitions.DELETE_BROADCAST_DEFINITION,
            ),
            delete_template=_mutation(
                queries.get("delete_template"),
                client,
                Client.delete_template,
                definitions.DELETE_TEMPLATE_DEFINITION,
            ),
            delete_suppression=_mutation(
                queries.get("delete_suppression"),
                client,
                Client.delete_suppression,
                definitions.DELETE_SUPPRESSION_DEFINITION,
            ),
            delete_webhook=_mutation(
                queries.get("delete_webhook"),
                client,
                Client.delete_webhook,
                definitions.DELETE_WEBHOOK_DEFINITION,
            ),
            delete_event=_mutation(
                queries.get("delete_event"), client, Client.delete_event, definitions.DELETE_EVENT_DEFINITION
            ),
            delete_automation=_mutation(
                queries.get("delete_automation"),
                client,
                Client.delete_automation,
                definitions.DELETE_AUTOMATION_DEFINITION,
            ),
            delete_inbox=_mutation(
                queries.get("delete_inbox"), client, Client.delete_inbox, definitions.DELETE_INBOX_DEFINITION
            ),
            delete_inbox_label=_mutation(
                queries.get("delete_inbox_label"),
                client,
                Client.delete_inbox_label,
                definitions.DELETE_INBOX_LABEL_DEFINITION,
            ),
            delete_inbox_thread=_mutation(
                queries.get("delete_inbox_thread"),
                client,
                Client.delete_inbox_thread,
                definitions.DELETE_INBOX_THREAD_DEFINITION,
            ),
            delete_inbox_draft=_mutation(
                queries.get("delete_inbox_draft"),
                client,
                Client.delete_inbox_draft,
                definitions.DELETE_INBOX_DRAFT_DEFINITION,
            ),
            stop_automation=_mutation(
                queries.get("stop_automation"),
                client,
                Client.stop_automation,
                definitions.STOP_AUTOMATION_DEFINITION,
            ),
            publish_template=_mutation(
                queries.get("publish_template"),
                client,
                Client.publish_template,
                definitions.PUBLISH_TEMPLATE_DEFINITION,
            ),
            cancel_broadcast=_mutation(
                queries.get("cancel_broadcast"),
                client,
                Client.cancel_broadcast,
                definitions.CANCEL_BROADCAST_DEFINITION,
            ),
            verify_domain=_mutation(
                queries.get("verify_domain"),
                client,
                Client.verify_domain,
                definitions.VERIFY_DOMAIN_DEFINITION,
            ),
            cancel_scheduled_email=_mutation(
                queries.get("cancel_scheduled_email"),
                client,
                Client.cancel_scheduled_email,
                definitions.CANCEL_SCHEDULED_EMAIL_DEFINITION,
            ),
            verify_domain_claim=_mutation(
                queries.get("verify_domain_claim"),
                client,
                Client.verify_domain_claim,
                definitions.VERIFY_DOMAIN_CLAIM_DEFINITION,
            ),
            add_contact_to_segment=_mutation(
                queries.get("add_contact_to_segment"),
                client,
                Client.add_contact_to_segment,
                definitions.ADD_CONTACT_TO_SEGMENT_DEFINITION,
            ),
            remove_contact_from_segment=_mutation(
                queries.get("remove_contact_from_segment"),
                client,
                Client.remove_contact_from_segment,
                definitions.REMOVE_CONTACT_FROM_SEGMENT_DEFINITION,
            ),
            update_contact=_mutation(
                queries.get("update_contact"),
                client,
                Client.update_contact,
                definitions.UPDATE_CONTACT_DEFINITION,
            ),
            update_domain=_mutation(
                queries.get("update_domain"),
                client,
                Client.update_domain,
                definitions.UPDATE_DOMAIN_DEFINITION,
            ),
            update_segment=_mutation(
                queries.get("update_segment"),
                client,
                Client.update_segment,
                definitions.UPDATE_SEGMENT_DEFINITION,
            ),
            update_topic=_mutation(
                queries.get("update_topic"), client, Client.update_topic, definitions.UPDATE_TOPIC_DEFINITION
            ),
            update_inbox_label=_mutation(
                queries.get("update_inbox_label"),
                client,
                Client.update_inbox_label,
                definitions.UPDATE_INBOX_LABEL_DEFINITION,
            ),
            update_inbox=_mutation(
                queries.get("update_inbox"), client, Client.update_inbox, definitions.UPDATE_INBOX_DEFINITION
            ),
            update_inbox_thread=_mutation(
                queries.get("update_inbox_thread"),
                client,
                Client.update_inbox_thread,
                definitions.UPDATE_INBOX_THREAD_DEFINITION,
            ),
            add_inbox_thread_labels=_mutation(
                queries.get("add_inbox_thread_labels"),
                client,
                Client.add_inbox_thread_labels,
                definitions.ADD_INBOX_THREAD_LABELS_DEFINITION,
            ),
            set_inbox_thread_labels=_mutation(
                queries.get("set_inbox_thread_labels"),
                client,
                Client.set_inbox_thread_labels,
                definitions.SET_INBOX_THREAD_LABELS_DEFINITION,
            ),
            remove_inbox_thread_label=_mutation(
                queries.get("remove_inbox_thread_label"),
                client,
                Client.remove_inbox_thread_label,
                definitions.REMOVE_INBOX_THREAD_LABEL_DEFINITION,
            ),
            update_inbox_agent=_mutation(
                queries.get("update_inbox_agent"),
                client,
                Client.update_inbox_agent,
                definitions.UPDATE_INBOX_AGENT_DEFINITION,
            ),
            update_broadcast=_mutation(
                queries.get("update_broadcast"),
                client,
                Client.update_broadcast,
                definitions.UPDATE_BROADCAST_DEFINITION,
            ),
            update_webhook=_mutation(
                queries.get("update_webhook"),
                client,
                Client.update_webhook,
                definitions.UPDATE_WEBHOOK_DEFINITION,
            ),
            update_inbox_draft=_mutation(
                queries.get("update_inbox_draft"),
                client,
                Client.update_inbox_draft,
                definitions.UPDATE_INBOX_DRAFT_DEFINITION,
            ),
            send_batch_emails=_mutation(
                queries.get("send_batch_emails"),
                client,
                Client.send_batch_emails,
                definitions.SEND_BATCH_EMAILS_DEFINITION,
            ),
            update_event=_mutation(
                queries.get("update_event"), client, Client.update_event, definitions.UPDATE_EVENT_DEFINITION
            ),
            update_scheduled_email=_mutation(
                queries.get("update_scheduled_email"),
                client,
                Client.update_scheduled_email,
                definitions.UPDATE_SCHEDULED_EMAIL_DEFINITION,
            ),
            update_contact_property=_mutation(
                queries.get("update_contact_property"),
                client,
                Client.update_contact_property,
                definitions.UPDATE_CONTACT_PROPERTY_DEFINITION,
            ),
            update_contact_topics=_mutation(
                queries.get("update_contact_topics"),
                client,
                Client.update_contact_topics,
                definitions.UPDATE_CONTACT_TOPICS_DEFINITION,
            ),
            update_template=_mutation(
                queries.get("update_template"),
                client,
                Client.update_template,
                definitions.UPDATE_TEMPLATE_DEFINITION,
            ),
            update_automation=_mutation(
                queries.get("update_automation"),
                client,
                Client.update_automation,
                definitions.UPDATE_AUTOMATION_DEFINITION,
            ),
            batch_remove_suppressions=_mutation(
                queries.get("batch_remove_suppressions"),
                client,
                Client.batch_remove_suppressions,
                definitions.BATCH_REMOVE_SUPPRESSIONS_DEFINITION,
            ),
            reply_inbox_thread_email=_mutation(
                queries.get("reply_inbox_thread_email"),
                client,
                Client.reply_inbox_thread_email,
                definitions.REPLY_INBOX_THREAD_EMAIL_DEFINITION,
            ),
            forward_inbox_thread_email=_mutation(
                queries.get("forward_inbox_thread_email"),
                client,
                Client.forward_inbox_thread_email,
                definitions.FORWARD_INBOX_THREAD_EMAIL_DEFINITION,
            ),
            create_inbox_draft=_mutation(
                queries.get("create_inbox_draft"),
                client,
                Client.create_inbox_draft,
                definitions.CREATE_INBOX_DRAFT_DEFINITION,
            ),
            send_inbox_draft=_mutation(
                queries.get("send_inbox_draft"),
                client,
                Client.send_inbox_draft,
                definitions.SEND_INBOX_DRAFT_DEFINITION,
            ),
            duplicate_automation=_mutation(
                queries.get("duplicate_automation"),
                client,
                Client.duplicate_automation,
                definitions.DUPLICATE_AUTOMATION_DEFINITION,
            ),
            duplicate_broadcast=_mutation(
                queries.get("duplicate_broadcast"),
                client,
                Client.duplicate_broadcast,
                definitions.DUPLICATE_BROADCAST_DEFINITION,
            ),
            duplicate_template=_mutation(
                queries.get("duplicate_template"),
                client,
                Client.duplicate_template,
                definitions.DUPLICATE_TEMPLATE_DEFINITION,
            ),
            replay_webhook_event=_mutation(
                queries.get("replay_webhook_event"),
                client,
                Client.replay_webhook_event,
                definitions.REPLAY_WEBHOOK_EVENT_DEFINITION,
            ),
            send_event=_mutation(
                queries.get("send_event"), client, Client.send_event, definitions.SEND_EVENT_DEFINITION
            ),
            create_contact=_mutation(
                queries.get("create_contact"),
                client,
                Client.create_contact,
                definitions.CREATE_CONTACT_DEFINITION,
            ),
            create_inbox=_mutation(
                queries.get("create_inbox"), client, Client.create_inbox, definitions.CREATE_INBOX_DEFINITION
            ),
            create_suppression=_mutation(
                queries.get("create_suppression"),
                client,
                Client.create_suppression,
                definitions.CREATE_SUPPRESSION_DEFINITION,
            ),
            batch_add_suppressions=_mutation(
                queries.get("batch_add_suppressions"),
                client,
                Client.batch_add_suppressions,
                definitions.BATCH_ADD_SUPPRESSIONS_DEFINITION,
            ),
            send_broadcast=_mutation(
                queries.get("send_broadcast"),
                client,
                Client.send_broadcast,
                definitions.SEND_BROADCAST_DEFINITION,
            ),
            create_domain=_mutation(
                queries.get("create_domain"),
                client,
                Client.create_domain,
                definitions.CREATE_DOMAIN_DEFINITION,
            ),
            create_domain_claim=_mutation(
                queries.get("create_domain_claim"),
                client,
                Client.create_domain_claim,
                definitions.CREATE_DOMAIN_CLAIM_DEFINITION,
            ),
            create_inbox_label=_mutation(
                queries.get("create_inbox_label"),
                client,
                Client.create_inbox_label,
                definitions.CREATE_INBOX_LABEL_DEFINITION,
            ),
            create_segment=_mutation(
                queries.get("create_segment"),
                client,
                Client.create_segment,
                definitions.CREATE_SEGMENT_DEFINITION,
            ),
            create_topic=_mutation(
                queries.get("create_topic"), client, Client.create_topic, definitions.CREATE_TOPIC_DEFINITION
            ),
            create_contact_property=_mutation(
                queries.get("create_contact_property"),
                client,
                Client.create_contact_property,
                definitions.CREATE_CONTACT_PROPERTY_DEFINITION,
            ),
            create_webhook=_mutation(
                queries.get("create_webhook"),
                client,
                Client.create_webhook,
                definitions.CREATE_WEBHOOK_DEFINITION,
            ),
            create_event=_mutation(
                queries.get("create_event"), client, Client.create_event, definitions.CREATE_EVENT_DEFINITION
            ),
            create_broadcast=_mutation(
                queries.get("create_broadcast"),
                client,
                Client.create_broadcast,
                definitions.CREATE_BROADCAST_DEFINITION,
            ),
            create_template=_mutation(
                queries.get("create_template"),
                client,
                Client.create_template,
                definitions.CREATE_TEMPLATE_DEFINITION,
            ),
            create_automation=_mutation(
                queries.get("create_automation"),
                client,
                Client.create_automation,
                definitions.CREATE_AUTOMATION_DEFINITION,
            ),
            get_log=_query(queries.get("get_log"), client, Client.get_log, definitions.GET_LOG_DEFINITION),
            get_template=_query(
                queries.get("get_template"), client, Client.get_template, definitions.GET_TEMPLATE_DEFINITION
            ),
            list_templates=_query(
                queries.get("list_templates"),
                client,
                Client.list_templates,
                definitions.LIST_TEMPLATES_DEFINITION,
            ),
            list_suppressions=_query(
                queries.get("list_suppressions"),
                client,
                Client.list_suppressions,
                definitions.LIST_SUPPRESSIONS_DEFINITION,
            ),
            get_suppression=_query(
                queries.get("get_suppression"),
                client,
                Client.get_suppression,
                definitions.GET_SUPPRESSION_DEFINITION,
            ),
            get_webhook=_query(
                queries.get("get_webhook"), client, Client.get_webhook, definitions.GET_WEBHOOK_DEFINITION
            ),
            list_webhooks=_query(
                queries.get("list_webhooks"),
                client,
                Client.list_webhooks,
                definitions.LIST_WEBHOOKS_DEFINITION,
            ),
            list_webhook_events=_query(
                queries.get("list_webhook_events"),
                client,
                Client.list_webhook_events,
                definitions.LIST_WEBHOOK_EVENTS_DEFINITION,
            ),
            get_webhook_event=_query(
                queries.get("get_webhook_event"),
                client,
                Client.get_webhook_event,
                definitions.GET_WEBHOOK_EVENT_DEFINITION,
            ),
            list_webhook_event_attempts=_query(
                queries.get("list_webhook_event_attempts"),
                client,
                Client.list_webhook_event_attempts,
                definitions.LIST_WEBHOOK_EVENT_ATTEMPTS_DEFINITION,
            ),
            get_automation=_query(
                queries.get("get_automation"),
                client,
                Client.get_automation,
                definitions.GET_AUTOMATION_DEFINITION,
            ),
            list_automations=_query(
                queries.get("list_automations"),
                client,
                Client.list_automations,
                definitions.LIST_AUTOMATIONS_DEFINITION,
            ),
            list_automation_runs=_query(
                queries.get("list_automation_runs"),
                client,
                Client.list_automation_runs,
                definitions.LIST_AUTOMATION_RUNS_DEFINITION,
            ),
            get_automation_run=_query(
                queries.get("get_automation_run"),
                client,
                Client.get_automation_run,
                definitions.GET_AUTOMATION_RUN_DEFINITION,
            ),
            get_inbox=_query(
                queries.get("get_inbox"), client, Client.get_inbox, definitions.GET_INBOX_DEFINITION
            ),
            list_inboxes=_query(
                queries.get("list_inboxes"), client, Client.list_inboxes, definitions.LIST_INBOXES_DEFINITION
            ),
            get_inbox_agent=_query(
                queries.get("get_inbox_agent"),
                client,
                Client.get_inbox_agent,
                definitions.GET_INBOX_AGENT_DEFINITION,
            ),
            list_inbox_labels=_query(
                queries.get("list_inbox_labels"),
                client,
                Client.list_inbox_labels,
                definitions.LIST_INBOX_LABELS_DEFINITION,
            ),
            get_inbox_thread=_query(
                queries.get("get_inbox_thread"),
                client,
                Client.get_inbox_thread,
                definitions.GET_INBOX_THREAD_DEFINITION,
            ),
            get_domain_claim=_query(
                queries.get("get_domain_claim"),
                client,
                Client.get_domain_claim,
                definitions.GET_DOMAIN_CLAIM_DEFINITION,
            ),
            client=client,
        )


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all Resend operations and close the owned client when the connection closes."""
    if client is None:
        raise ValueError("Resend client is required")
    return Connection(reference, client.send_email(), client.get_email(), client)


def new_connection_with_operations(
    send_email: Mutation[SendEmailInput, SentEmail],
    get_email: Query[GetEmailInput, Email],
    reference: ConnectionRef,
    **queries: Unpack[_OperationBindings],
) -> Connection:
    """Bind supplied operations to a connection. Pass additional operation bindings by their Python names."""
    return Connection(reference, send_email, get_email, **queries)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Bind project configuration and resolve credentials on every provider attempt."""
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
