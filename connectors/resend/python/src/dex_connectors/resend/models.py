# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Typed Resend email inputs and provider records."""

from dataclasses import dataclass, field
from typing import Any

from ._compatibility_models import Email as Email
from ._generated.models import AccountUsage as AccountUsage
from ._generated.models import AccountUsageEmails as AccountUsageEmails
from ._generated.models import Automation as Automation
from ._generated.models import AutomationConnection as AutomationConnection
from ._generated.models import AutomationPage as AutomationPage
from ._generated.models import AutomationReference as AutomationReference
from ._generated.models import AutomationRun as AutomationRun
from ._generated.models import AutomationRunPage as AutomationRunPage
from ._generated.models import AutomationStatus as AutomationStatus
from ._generated.models import BatchRemoveSuppressionsInput as BatchRemoveSuppressionsInput
from ._generated.models import Broadcast as Broadcast
from ._generated.models import BroadcastClickedLink as BroadcastClickedLink
from ._generated.models import BroadcastClickedLinkPage as BroadcastClickedLinkPage
from ._generated.models import BroadcastPage as BroadcastPage
from ._generated.models import BroadcastRecipient as BroadcastRecipient
from ._generated.models import BroadcastRecipientPage as BroadcastRecipientPage
from ._generated.models import BroadcastReference as BroadcastReference
from ._generated.models import CancelBroadcastInput as CancelBroadcastInput
from ._generated.models import CancelScheduledEmailInput as CancelScheduledEmailInput
from ._generated.models import Contact as Contact
from ._generated.models import ContactImport as ContactImport
from ._generated.models import ContactImportCounts as ContactImportCounts
from ._generated.models import ContactImportPage as ContactImportPage
from ._generated.models import ContactPage as ContactPage
from ._generated.models import ContactProperty as ContactProperty
from ._generated.models import ContactPropertyPage as ContactPropertyPage
from ._generated.models import ContactPropertyReference as ContactPropertyReference
from ._generated.models import ContactReference as ContactReference
from ._generated.models import ContactSegmentInput as ContactSegmentInput
from ._generated.models import ContactSegmentReference as ContactSegmentReference
from ._generated.models import ContactTopic as ContactTopic
from ._generated.models import ContactTopicPage as ContactTopicPage
from ._generated.models import ContactTopicSubscription as ContactTopicSubscription
from ._generated.models import CreateInboxDraftInput as CreateInboxDraftInput
from ._generated.models import DeleteAutomationInput as DeleteAutomationInput
from ._generated.models import DeleteBroadcastInput as DeleteBroadcastInput
from ._generated.models import DeleteContactInput as DeleteContactInput
from ._generated.models import DeleteContactPropertyInput as DeleteContactPropertyInput
from ._generated.models import DeletedAutomation as DeletedAutomation
from ._generated.models import DeletedBroadcast as DeletedBroadcast
from ._generated.models import DeletedContact as DeletedContact
from ._generated.models import DeletedContactProperty as DeletedContactProperty
from ._generated.models import DeletedDomain as DeletedDomain
from ._generated.models import DeletedEvent as DeletedEvent
from ._generated.models import DeletedInbox as DeletedInbox
from ._generated.models import DeletedInboxDraft as DeletedInboxDraft
from ._generated.models import DeletedInboxLabel as DeletedInboxLabel
from ._generated.models import DeletedInboxThread as DeletedInboxThread
from ._generated.models import DeleteDomainInput as DeleteDomainInput
from ._generated.models import DeletedSegment as DeletedSegment
from ._generated.models import DeletedSuppression as DeletedSuppression
from ._generated.models import DeletedTemplate as DeletedTemplate
from ._generated.models import DeletedTopic as DeletedTopic
from ._generated.models import DeletedWebhook as DeletedWebhook
from ._generated.models import DeleteEventInput as DeleteEventInput
from ._generated.models import DeleteInboxDraftInput as DeleteInboxDraftInput
from ._generated.models import DeleteInboxInput as DeleteInboxInput
from ._generated.models import DeleteInboxLabelInput as DeleteInboxLabelInput
from ._generated.models import DeleteInboxThreadInput as DeleteInboxThreadInput
from ._generated.models import DeleteSegmentInput as DeleteSegmentInput
from ._generated.models import DeleteSuppressionInput as DeleteSuppressionInput
from ._generated.models import DeleteTemplateInput as DeleteTemplateInput
from ._generated.models import DeleteTopicInput as DeleteTopicInput
from ._generated.models import DeleteWebhookInput as DeleteWebhookInput
from ._generated.models import Domain as Domain
from ._generated.models import DomainClaim as DomainClaim
from ._generated.models import DomainClaimRecord as DomainClaimRecord
from ._generated.models import DomainPage as DomainPage
from ._generated.models import DomainReference as DomainReference
from ._generated.models import EmailAttachment as EmailAttachment
from ._generated.models import EmailAttachmentPage as EmailAttachmentPage
from ._generated.models import EmailMetrics as EmailMetrics
from ._generated.models import EmailPage as EmailPage
from ._generated.models import EmailReference as EmailReference
from ._generated.models import Event as Event
from ._generated.models import EventPage as EventPage
from ._generated.models import EventReference as EventReference
from ._generated.models import ForwardInboxThreadEmailInput as ForwardInboxThreadEmailInput
from ._generated.models import GetAutomationInput as GetAutomationInput
from ._generated.models import GetAutomationRunInput as GetAutomationRunInput
from ._generated.models import GetBroadcastInput as GetBroadcastInput
from ._generated.models import GetContactImportInput as GetContactImportInput
from ._generated.models import GetContactInput as GetContactInput
from ._generated.models import GetContactPropertyInput as GetContactPropertyInput
from ._generated.models import GetContactTopicsInput as GetContactTopicsInput
from ._generated.models import GetDomainClaimInput as GetDomainClaimInput
from ._generated.models import GetDomainInput as GetDomainInput
from ._generated.models import GetEmailAttachmentInput as GetEmailAttachmentInput
from ._generated.models import GetEmailInput as GetEmailInput
from ._generated.models import GetEmailMetricsInput as GetEmailMetricsInput
from ._generated.models import GetEventInput as GetEventInput
from ._generated.models import GetInboxAgentInput as GetInboxAgentInput
from ._generated.models import GetInboxDraftInput as GetInboxDraftInput
from ._generated.models import GetInboxInput as GetInboxInput
from ._generated.models import GetInboxThreadEmailInput as GetInboxThreadEmailInput
from ._generated.models import GetInboxThreadInput as GetInboxThreadInput
from ._generated.models import GetLogInput as GetLogInput
from ._generated.models import GetReceivedEmailAttachmentInput as GetReceivedEmailAttachmentInput
from ._generated.models import GetReceivedEmailInput as GetReceivedEmailInput
from ._generated.models import GetSegmentInput as GetSegmentInput
from ._generated.models import GetSuppressionInput as GetSuppressionInput
from ._generated.models import GetTemplateInput as GetTemplateInput
from ._generated.models import GetTopicInput as GetTopicInput
from ._generated.models import GetUsageInput as GetUsageInput
from ._generated.models import GetWebhookEventInput as GetWebhookEventInput
from ._generated.models import GetWebhookInput as GetWebhookInput
from ._generated.models import Inbox as Inbox
from ._generated.models import InboxAgentReference as InboxAgentReference
from ._generated.models import InboxAgentSettings as InboxAgentSettings
from ._generated.models import InboxDraft as InboxDraft
from ._generated.models import InboxDraftPage as InboxDraftPage
from ._generated.models import InboxDraftReference as InboxDraftReference
from ._generated.models import InboxLabel as InboxLabel
from ._generated.models import InboxLabelList as InboxLabelList
from ._generated.models import InboxLabelReference as InboxLabelReference
from ._generated.models import InboxPage as InboxPage
from ._generated.models import InboxReference as InboxReference
from ._generated.models import InboxThread as InboxThread
from ._generated.models import InboxThreadEmail as InboxThreadEmail
from ._generated.models import InboxThreadEmailPage as InboxThreadEmailPage
from ._generated.models import InboxThreadLabelList as InboxThreadLabelList
from ._generated.models import InboxThreadPage as InboxThreadPage
from ._generated.models import InboxThreadReference as InboxThreadReference
from ._generated.models import ListAutomationRunsInput as ListAutomationRunsInput
from ._generated.models import ListAutomationsInput as ListAutomationsInput
from ._generated.models import ListBroadcastClickedLinksInput as ListBroadcastClickedLinksInput
from ._generated.models import ListBroadcastRecipientsInput as ListBroadcastRecipientsInput
from ._generated.models import ListBroadcastsInput as ListBroadcastsInput
from ._generated.models import ListContactImportsInput as ListContactImportsInput
from ._generated.models import ListContactPropertiesInput as ListContactPropertiesInput
from ._generated.models import ListContactSegmentsInput as ListContactSegmentsInput
from ._generated.models import ListContactsInput as ListContactsInput
from ._generated.models import ListDomainsInput as ListDomainsInput
from ._generated.models import ListEmailAttachmentsInput as ListEmailAttachmentsInput
from ._generated.models import ListEmailsInput as ListEmailsInput
from ._generated.models import ListEventsInput as ListEventsInput
from ._generated.models import ListInboxDraftsInput as ListInboxDraftsInput
from ._generated.models import ListInboxesInput as ListInboxesInput
from ._generated.models import ListInboxLabelsInput as ListInboxLabelsInput
from ._generated.models import ListInboxThreadEmailsInput as ListInboxThreadEmailsInput
from ._generated.models import ListInboxThreadsInput as ListInboxThreadsInput
from ._generated.models import ListLogsInput as ListLogsInput
from ._generated.models import ListReceivedEmailAttachmentsInput as ListReceivedEmailAttachmentsInput
from ._generated.models import ListReceivedEmailsInput as ListReceivedEmailsInput
from ._generated.models import ListSegmentContactsInput as ListSegmentContactsInput
from ._generated.models import ListSegmentsInput as ListSegmentsInput
from ._generated.models import ListSuppressionsInput as ListSuppressionsInput
from ._generated.models import ListTemplatesInput as ListTemplatesInput
from ._generated.models import ListTopicsInput as ListTopicsInput
from ._generated.models import ListWebhookEventAttemptsInput as ListWebhookEventAttemptsInput
from ._generated.models import ListWebhookEventsInput as ListWebhookEventsInput
from ._generated.models import ListWebhooksInput as ListWebhooksInput
from ._generated.models import PublishTemplateInput as PublishTemplateInput
from ._generated.models import ReceivedEmail as ReceivedEmail
from ._generated.models import ReceivedEmailPage as ReceivedEmailPage
from ._generated.models import RemovedContactSegment as RemovedContactSegment
from ._generated.models import RemovedSuppressionBatch as RemovedSuppressionBatch
from ._generated.models import RemoveInboxThreadLabelInput as RemoveInboxThreadLabelInput
from ._generated.models import ReplyInboxThreadEmailInput as ReplyInboxThreadEmailInput
from ._generated.models import RequestLog as RequestLog
from ._generated.models import RequestLogPage as RequestLogPage
from ._generated.models import SearchInboxThreadsInput as SearchInboxThreadsInput
from ._generated.models import Segment as Segment
from ._generated.models import SegmentPage as SegmentPage
from ._generated.models import SegmentReference as SegmentReference
from ._generated.models import SendInboxDraftInput as SendInboxDraftInput
from ._generated.models import SentEmail as SentEmail
from ._generated.models import SentEmailPage as SentEmailPage
from ._generated.models import SentInboxDraft as SentInboxDraft
from ._generated.models import SentInboxThreadEmail as SentInboxThreadEmail
from ._generated.models import StopAutomationInput as StopAutomationInput
from ._generated.models import Suppression as Suppression
from ._generated.models import SuppressionPage as SuppressionPage
from ._generated.models import Template as Template
from ._generated.models import TemplatePage as TemplatePage
from ._generated.models import TemplateReference as TemplateReference
from ._generated.models import Topic as Topic
from ._generated.models import TopicPage as TopicPage
from ._generated.models import TopicReference as TopicReference
from ._generated.models import UpdateBroadcastInput as UpdateBroadcastInput
from ._generated.models import UpdateContactInput as UpdateContactInput
from ._generated.models import UpdateContactPropertyInput as UpdateContactPropertyInput
from ._generated.models import UpdateContactTopicsInput as UpdateContactTopicsInput
from ._generated.models import UpdatedContactTopics as UpdatedContactTopics
from ._generated.models import UpdateDomainInput as UpdateDomainInput
from ._generated.models import UpdateEventInput as UpdateEventInput
from ._generated.models import UpdateInboxAgentInput as UpdateInboxAgentInput
from ._generated.models import UpdateInboxDraftInput as UpdateInboxDraftInput
from ._generated.models import UpdateInboxInput as UpdateInboxInput
from ._generated.models import UpdateInboxLabelInput as UpdateInboxLabelInput
from ._generated.models import UpdateInboxThreadInput as UpdateInboxThreadInput
from ._generated.models import UpdateScheduledEmailInput as UpdateScheduledEmailInput
from ._generated.models import UpdateSegmentInput as UpdateSegmentInput
from ._generated.models import UpdateTopicInput as UpdateTopicInput
from ._generated.models import UpdateWebhookInput as UpdateWebhookInput
from ._generated.models import UsageCounters as UsageCounters
from ._generated.models import VerifyDomainClaimInput as VerifyDomainClaimInput
from ._generated.models import VerifyDomainInput as VerifyDomainInput
from ._generated.models import Webhook as Webhook
from ._generated.models import WebhookEvent as WebhookEvent
from ._generated.models import WebhookEventAttempt as WebhookEventAttempt
from ._generated.models import WebhookEventAttemptPage as WebhookEventAttemptPage
from ._generated.models import WebhookEventPage as WebhookEventPage
from ._generated.models import WebhookPage as WebhookPage
from ._generated.models import WebhookReference as WebhookReference


@dataclass(frozen=True, slots=True)
class SendEmailInput:
    """One HTML email; the sender address must be on a domain verified in Resend."""

    from_address: str = field(default="", metadata={"dex_json_name": "from"})
    to: tuple[str, ...] = ()
    subject: str = ""
    html: str = ""


class _AbsentJSON:
    """Default for an omitted provider JSON field."""


_ABSENT_JSON = _AbsentJSON()


@dataclass(frozen=True, slots=True)
class TemplateVariable:
    """Typed template placeholder. An explicit None sends a JSON null fallback."""

    #: Placeholder name used by the template.
    key: str = ""
    #: Resend placeholder type.
    type: str = ""
    #: Default JSON value. Omit the argument to leave the fallback absent.
    fallback_value: Any = field(default=_ABSENT_JSON, metadata={"dex_json_omit_default": True})


@dataclass(frozen=True, slots=True)
class AutomationStep:
    """An automation node. Config must be present and may contain any JSON value."""

    #: Unique key referenced by graph connections.
    key: str = ""
    #: Resend node type, such as trigger or delay.
    type: str = ""
    #: Provider configuration for this node. Use None for an explicit JSON null.
    config: Any = field(default=_ABSENT_JSON, metadata={"dex_json_omit_default": True})


@dataclass(frozen=True, slots=True)
class UpdateAutomationInput:
    """Replace metadata or a complete graph. Supply both steps and connections for a graph change."""

    #: Automation ID to update.
    id: str = ""
    #: Replacement display name.
    name: str | None = field(default=None, metadata={"dex_json_omit_default": True})
    #: Replacement state, enabled or disabled.
    status: str | None = field(default=None, metadata={"dex_json_omit_default": True})
    #: Graph replacement containing 1–150 steps and at least one trigger.
    steps: tuple[AutomationStep, ...] | None = field(default=None, metadata={"dex_json_omit_default": True})
    #: Edges referencing step keys. An empty tuple clears the connections.
    connections: tuple[AutomationConnection, ...] | None = field(
        default=None, metadata={"dex_json_omit_default": True}
    )


@dataclass(frozen=True, slots=True)
class UpdateTemplateInput:
    """Replace selected template fields. Empty arrays clear reply addresses or placeholders."""

    #: Template ID or alias to update.
    id: str = ""
    #: Replacement template name.
    name: str | None = field(default=None, metadata={"dex_json_omit_default": True})
    #: Replacement lookup alias.
    alias: str | None = field(default=None, metadata={"dex_json_omit_default": True})
    #: Sender address sent in the provider’s from field.
    from_: str | None = field(default=None, metadata={"dex_json_name": "from", "dex_json_omit_default": True})
    #: Replacement subject line.
    subject: str | None = field(default=None, metadata={"dex_json_omit_default": True})
    #: Reply addresses. An empty tuple clears all addresses.
    reply_to: tuple[str, ...] | None = field(
        default=None, metadata={"dex_json_name": "replyTo", "dex_json_omit_default": True}
    )
    #: Replacement HTML body.
    html: str | None = field(default=None, metadata={"dex_json_omit_default": True})
    #: Replacement plain-text body.
    text: str | None = field(default=None, metadata={"dex_json_omit_default": True})
    #: Replacement placeholders. An empty tuple clears all placeholders.
    variables: tuple[TemplateVariable, ...] | None = field(
        default=None, metadata={"dex_json_omit_default": True}
    )


@dataclass(frozen=True, slots=True)
class SendBatchEmailsInput:
    """Submit one to 100 public SendEmailInput messages in delivery order."""

    emails: tuple[SendEmailInput, ...] = ()


Email.__module__ = __name__


SentEmail.__doc__ = "Resend's identifier for an accepted email."
GetEmailInput.__doc__ = "Resend email identifier returned by sendEmail."


@dataclass(frozen=True, slots=True)
class ChangeInboxThreadLabelsInput:
    """Select a thread and label IDs. Replacement preserves JSON null and an explicit empty list."""

    inbox_id: str = field(default="", metadata={"dex_json_name": "inboxId"})
    """Resend inbox ID or address."""
    thread_id: str = field(default="", metadata={"dex_json_name": "threadId"})
    """Resend conversation thread ID."""
    labels: tuple[str, ...] | None = None
    """Ordered IDs to add or replace. An empty tuple removes every label during replacement."""

    def __post_init__(self) -> None:
        if self.labels is not None:
            object.__setattr__(self, "labels", tuple(self.labels))
