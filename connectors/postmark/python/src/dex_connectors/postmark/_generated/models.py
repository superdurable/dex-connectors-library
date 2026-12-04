# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListOutboundMessagesInput chooses a bounded outbound search page.
@dataclass(frozen=True, slots=True)
class ListOutboundMessagesInput:
    # Count is the number of messages requested, up to 500; zero selects 50.
    count: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based page offset; zero starts at the first message.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListOutboundMessagesInput, '__module__', 'dex_connectors.postmark.models')


# MessageDetails contains non-secret outbound message metadata.
@dataclass(frozen=True, slots=True)
class MessageDetails:
    # MessageID is Postmark's outbound message identifier.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'MessageID'})
    # Subject is the email subject.
    subject: str = _dataclass_field(default='', metadata={'dex_json_name': 'Subject'})
    # Status is the provider's current status.
    status: str = _dataclass_field(default='', metadata={'dex_json_name': 'Status'})


setattr(MessageDetails, '__module__', 'dex_connectors.postmark.models')


# MessagePage is one outbound message search page.
@dataclass(frozen=True, slots=True)
class MessagePage:
    # TotalCount is the count of matching provider records.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'TotalCount'})
    # Messages contains the current outbound page.
    messages: tuple[MessageDetails, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'Messages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'messages', _replace_nil_slices(self.messages, 1))


MessagePage.__annotations__['messages'] = tuple[MessageDetails, ...] | None
MessagePage.__dataclass_fields__['messages'].type = tuple[MessageDetails, ...] | None
setattr(MessagePage, '__module__', 'dex_connectors.postmark.models')


# GetMessageDetailsInput identifies an outbound message.
@dataclass(frozen=True, slots=True)
class GetMessageDetailsInput:
    # MessageID is Postmark's outbound message identifier.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})


setattr(GetMessageDetailsInput, '__module__', 'dex_connectors.postmark.models')


# SendEmailInput describes one plain text transactional message.
@dataclass(frozen=True, slots=True)
class SendEmailInput:
    # From is a sender signature verified in the Postmark server.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # To is one recipient email address.
    to: str = ''
    # Subject is the message subject.
    subject: str = ''
    # TextBody is the plain text email body.
    text_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'textBody'})


setattr(SendEmailInput, '__module__', 'dex_connectors.postmark.models')


# SentEmail identifies one message accepted by Postmark.
@dataclass(frozen=True, slots=True)
class SentEmail:
    # MessageID is Postmark's outbound message identifier.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'MessageID'})
    # To is the accepted recipient.
    to: str = _dataclass_field(default='', metadata={'dex_json_name': 'To'})


setattr(SentEmail, '__module__', 'dex_connectors.postmark.models')


# ListTemplatesInput chooses a template page.
@dataclass(frozen=True, slots=True)
class ListTemplatesInput:
    # Count is the page size; zero selects 50.
    count: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based page offset.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListTemplatesInput, '__module__', 'dex_connectors.postmark.models')


# Template is a Postmark server template with its stable provider identity.
@dataclass(frozen=True, slots=True)
class Template:
    # TemplateID is the Postmark numeric template identity.
    template_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'TemplateId'})
    # Name is the server-visible template name.
    name: str = _dataclass_field(default='', metadata={'dex_json_name': 'Name'})
    # Alias is the optional stable template alias.
    alias: str = _dataclass_field(default='', metadata={'dex_json_name': 'Alias'})
    # Active indicates that the template can be used to send email.
    active: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'Active'})
    # Subject is the standard-template subject markup when returned.
    subject: str = _dataclass_field(default='', metadata={'dex_json_name': 'Subject', 'dex_json_omit_default': True})
    # TextBody is the plain-text markup when returned.
    text_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'TextBody', 'dex_json_omit_default': True})
    # HtmlBody is the HTML markup when returned.
    html_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'HtmlBody', 'dex_json_omit_default': True})


setattr(Template, '__module__', 'dex_connectors.postmark.models')


# TemplatePage contains one bounded page of server templates.
@dataclass(frozen=True, slots=True)
class TemplatePage:
    # TotalCount is the count across all pages.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'TotalCount'})
    # Templates contains the requested page.
    templates: tuple[Template, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'Templates'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'templates', _replace_nil_slices(self.templates, 1))


TemplatePage.__annotations__['templates'] = tuple[Template, ...] | None
TemplatePage.__dataclass_fields__['templates'].type = tuple[Template, ...] | None
setattr(TemplatePage, '__module__', 'dex_connectors.postmark.models')


# GetTemplateInput identifies a template by numeric ID or alias.
@dataclass(frozen=True, slots=True)
class GetTemplateInput:
    # TemplateIDOrAlias is the server template ID or alias.
    template_id_or_alias: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateIdOrAlias'})


setattr(GetTemplateInput, '__module__', 'dex_connectors.postmark.models')


# CreateTemplateInput describes one standard transactional template.
@dataclass(frozen=True, slots=True)
class CreateTemplateInput:
    # Name is the server-visible template name.
    name: str = ''
    # Subject is the template subject markup.
    subject: str = ''
    # TextBody is plain-text markup; either it or HtmlBody is required.
    text_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'textBody', 'dex_json_omit_default': True})
    # HtmlBody is HTML markup; either it or TextBody is required.
    html_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'htmlBody', 'dex_json_omit_default': True})


setattr(CreateTemplateInput, '__module__', 'dex_connectors.postmark.models')


# UpdateTemplateInput replaces the editable fields of one standard template.
@dataclass(frozen=True, slots=True)
class UpdateTemplateInput:
    # TemplateIDOrAlias identifies the existing template.
    template_id_or_alias: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateIdOrAlias'})
    # Name is the complete replacement name.
    name: str = ''
    # Subject is the complete replacement subject markup.
    subject: str = ''
    # TextBody is complete plain-text markup; either it or HtmlBody is required.
    text_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'textBody', 'dex_json_omit_default': True})
    # HtmlBody is complete HTML markup; either it or TextBody is required.
    html_body: str = _dataclass_field(default='', metadata={'dex_json_name': 'htmlBody', 'dex_json_omit_default': True})
    # Alias optionally replaces the template alias; blank retains the current alias.
    alias: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(UpdateTemplateInput, '__module__', 'dex_connectors.postmark.models')


# DeleteTemplateInput identifies a template to remove.
@dataclass(frozen=True, slots=True)
class DeleteTemplateInput:
    # TemplateIDOrAlias is the provider template ID or alias.
    template_id_or_alias: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateIdOrAlias'})


setattr(DeleteTemplateInput, '__module__', 'dex_connectors.postmark.models')


# DeletedTemplate confirms that the template is absent.
@dataclass(frozen=True, slots=True)
class DeletedTemplate:
    # Deleted is true when Postmark deleted the template or it was already absent.
    deleted: bool = False


setattr(DeletedTemplate, '__module__', 'dex_connectors.postmark.models')


# ListBouncesInput selects a bounded bounce page.
@dataclass(frozen=True, slots=True)
class ListBouncesInput:
    # Count is the page size, up to 500; zero selects 50.
    count: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based page offset.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListBouncesInput, '__module__', 'dex_connectors.postmark.models')


# Bounce contains non-secret Postmark delivery failure metadata.
@dataclass(frozen=True, slots=True)
class Bounce:
    # ID is the provider bounce identity.
    id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'ID'})
    # Type classifies the delivery failure.
    type: str = _dataclass_field(default='', metadata={'dex_json_name': 'Type'})
    # Email is the affected recipient address.
    email: str = _dataclass_field(default='', metadata={'dex_json_name': 'Email'})
    # Inactive reports whether Postmark deactivated the recipient.
    inactive: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'Inactive'})
    # CanActivate reports whether Postmark permits reactivation.
    can_activate: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'CanActivate'})
    # MessageID is the associated outbound message identity.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'MessageID', 'dex_json_omit_default': True})


setattr(Bounce, '__module__', 'dex_connectors.postmark.models')


# BouncePage contains one bounded page of delivery failures.
@dataclass(frozen=True, slots=True)
class BouncePage:
    # TotalCount is the number of matching bounces.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'TotalCount'})
    # Bounces contains the current page.
    bounces: tuple[Bounce, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'Bounces'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'bounces', _replace_nil_slices(self.bounces, 1))


BouncePage.__annotations__['bounces'] = tuple[Bounce, ...] | None
BouncePage.__dataclass_fields__['bounces'].type = tuple[Bounce, ...] | None
setattr(BouncePage, '__module__', 'dex_connectors.postmark.models')


# GetBounceInput identifies one bounce.
@dataclass(frozen=True, slots=True)
class GetBounceInput:
    # BounceID is the numeric provider identity.
    bounce_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'bounceId'})


setattr(GetBounceInput, '__module__', 'dex_connectors.postmark.models')


# ActivateBounceInput identifies a bounce whose recipient should be reactivated.
@dataclass(frozen=True, slots=True)
class ActivateBounceInput:
    # BounceID is the numeric provider identity.
    bounce_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'bounceId'})


setattr(ActivateBounceInput, '__module__', 'dex_connectors.postmark.models')


# ListSuppressionsInput chooses a message stream and optional recipient filter.
@dataclass(frozen=True, slots=True)
class ListSuppressionsInput:
    # StreamID is the ID shown under the server's Message Streams page.
    stream_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'streamId'})
    # EmailAddress filters to one recipient when set.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})


setattr(ListSuppressionsInput, '__module__', 'dex_connectors.postmark.models')


# Suppression identifies an inactive recipient in one Postmark message stream.
@dataclass(frozen=True, slots=True)
class Suppression:
    # EmailAddress is the suppressed recipient.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'EmailAddress'})
    # SuppressionReason distinguishes hard bounces, complaints, and manual blocks.
    suppression_reason: str = _dataclass_field(default='', metadata={'dex_json_name': 'SuppressionReason'})
    # Origin identifies the recipient, customer, or administrator source.
    origin: str = _dataclass_field(default='', metadata={'dex_json_name': 'Origin'})
    # CreatedAt is the provider timestamp for the suppression.
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'CreatedAt', 'dex_json_omit_default': True})


setattr(Suppression, '__module__', 'dex_connectors.postmark.models')


# SuppressionPage contains matching suppressions for one message stream.
@dataclass(frozen=True, slots=True)
class SuppressionPage:
    # Suppressions contains the matching recipients.
    suppressions: tuple[Suppression, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'Suppressions'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'suppressions', _replace_nil_slices(self.suppressions, 1))


SuppressionPage.__annotations__['suppressions'] = tuple[Suppression, ...] | None
SuppressionPage.__dataclass_fields__['suppressions'].type = tuple[Suppression, ...] | None
setattr(SuppressionPage, '__module__', 'dex_connectors.postmark.models')


# CreateSuppressionInput blocks one recipient in one message stream.
@dataclass(frozen=True, slots=True)
class CreateSuppressionInput:
    # StreamID is the ID shown under the server's Message Streams page.
    stream_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'streamId'})
    # EmailAddress is the recipient to suppress.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})


setattr(CreateSuppressionInput, '__module__', 'dex_connectors.postmark.models')


# SuppressionAction reports the provider's per-address outcome.
@dataclass(frozen=True, slots=True)
class SuppressionAction:
    # EmailAddress is the requested recipient.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'EmailAddress'})
    # Status is Suppressed or Deleted on success.
    status: str = _dataclass_field(default='', metadata={'dex_json_name': 'Status'})


setattr(SuppressionAction, '__module__', 'dex_connectors.postmark.models')


# DeleteSuppressionInput reactivates one non-complaint recipient in one stream.
@dataclass(frozen=True, slots=True)
class DeleteSuppressionInput:
    # StreamID is the ID shown under the server's Message Streams page.
    stream_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'streamId'})
    # EmailAddress is the recipient to unsuppress.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})


setattr(DeleteSuppressionInput, '__module__', 'dex_connectors.postmark.models')


# SendEmailWithTemplateInput describes one transactional message rendered from a Postmark template.
@dataclass(frozen=True, slots=True)
class SendEmailWithTemplateInput:
    # From is a sender signature verified in the Postmark server.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # To is one recipient email address.
    to: str = ''
    # TemplateAlias identifies a standard template in the server.
    template_alias: str = _dataclass_field(default='', metadata={'dex_json_name': 'templateAlias'})
    # TemplateModel supplies the template rendering values; do not include secrets.
    template_model: dict[str, Any] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'templateModel'})


setattr(SendEmailWithTemplateInput, '__module__', 'dex_connectors.postmark.models')


# ListInboundMessagesInput chooses a bounded inbound search page.
@dataclass(frozen=True, slots=True)
class ListInboundMessagesInput:
    # Count is the page size, up to 500; zero selects 50.
    count: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based page offset.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Status optionally filters to blocked, processed, queued, failed, or scheduled messages.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListInboundMessagesInput, '__module__', 'dex_connectors.postmark.models')


# InboundMessage contains inbound activity metadata without message bodies or attachments.
@dataclass(frozen=True, slots=True)
class InboundMessage:
    # MessageID identifies the provider message.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'MessageID'})
    # From is the sender address.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'From'})
    # To is the receiving address.
    to: str = _dataclass_field(default='', metadata={'dex_json_name': 'To'})
    # Subject is the email subject.
    subject: str = _dataclass_field(default='', metadata={'dex_json_name': 'Subject'})
    # Status is the provider's processing state.
    status: str = _dataclass_field(default='', metadata={'dex_json_name': 'Status'})
    # BlockedReason describes a provider rule, when present.
    blocked_reason: str = _dataclass_field(default='', metadata={'dex_json_name': 'BlockedReason', 'dex_json_omit_default': True})


setattr(InboundMessage, '__module__', 'dex_connectors.postmark.models')


# InboundMessagePage is one bounded inbound activity page.
@dataclass(frozen=True, slots=True)
class InboundMessagePage:
    # TotalCount is the count of matching messages.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'TotalCount'})
    # Messages contains the requested page.
    inbound_messages: tuple[InboundMessage, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'InboundMessages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'inbound_messages', _replace_nil_slices(self.inbound_messages, 1))


InboundMessagePage.__annotations__['inbound_messages'] = tuple[InboundMessage, ...] | None
InboundMessagePage.__dataclass_fields__['inbound_messages'].type = tuple[InboundMessage, ...] | None
setattr(InboundMessagePage, '__module__', 'dex_connectors.postmark.models')


# GetInboundMessageDetailsInput identifies one inbound message.
@dataclass(frozen=True, slots=True)
class GetInboundMessageDetailsInput:
    # MessageID is the provider inbound message identity.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})


setattr(GetInboundMessageDetailsInput, '__module__', 'dex_connectors.postmark.models')


# InboundMessageActionInput identifies a blocked or failed inbound message.
@dataclass(frozen=True, slots=True)
class InboundMessageActionInput:
    # MessageID is the provider inbound message identity.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})


setattr(InboundMessageActionInput, '__module__', 'dex_connectors.postmark.models')


# InboundMessageAction confirms a provider processing request.
@dataclass(frozen=True, slots=True)
class InboundMessageAction:
    # MessageID is the requested provider message identity.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})
    # Accepted is true when Postmark confirms the bypass or retry.
    accepted: bool = False


setattr(InboundMessageAction, '__module__', 'dex_connectors.postmark.models')
