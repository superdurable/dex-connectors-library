# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from datetime import UTC, datetime
from typing import Any
from .._compatibility_models import Email as _PublicEmail
from .._compatibility_models import SendEmailInput as _PublicSendEmailInput

_ABSENT_JSON = object()


def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# SendEmailInput is the exact payload sent once per keyed email operation.
@dataclass(frozen=True, slots=True)
class SendEmailInput:
    # From is the verified sender email address.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # To contains recipient email addresses.
    to: tuple[str, ...] = ()
    # Subject is the email subject.
    subject: str = ''
    # HTML is the HTML email body.
    html: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))


SendEmailInput.__annotations__['to'] = tuple[str, ...] | None
SendEmailInput.__dataclass_fields__['to'].type = tuple[str, ...] | None
setattr(SendEmailInput, '__module__', 'dex_connectors.resend.models')


# SentEmail identifies a queued email.
@dataclass(frozen=True, slots=True)
class SentEmail:
    # ID is the provider's stable resource identifier.
    id: str = ''


setattr(SentEmail, '__module__', 'dex_connectors.resend.models')


# GetEmailInput identifies one sent email.
@dataclass(frozen=True, slots=True)
class GetEmailInput:
    # ID is the provider's stable resource identifier.
    id: str = ''


setattr(GetEmailInput, '__module__', 'dex_connectors.resend.models')


# Email contains selected sent email fields.
@dataclass(frozen=True, slots=True)
class Email:
    # ID is the provider's stable resource identifier.
    id: str = ''
    # From is the verified sender email address.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # To contains recipient email addresses.
    to: tuple[str, ...] = ()
    # Subject is the email subject.
    subject: str = ''
    # CreatedAt is the provider's creation timestamp.
    created_at: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))


Email.__annotations__['to'] = tuple[str, ...] | None
Email.__dataclass_fields__['to'].type = tuple[str, ...] | None
setattr(Email, '__module__', 'dex_connectors.resend.models')


# ListEmailsInput selects a bounded sent-email page. Zero Limit uses Resend's default.
@dataclass(frozen=True, slots=True)
class ListEmailsInput:
    # Limit is the number of emails, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive email ID cursor; blank starts at the newest email.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListEmailsInput, '__module__', 'dex_connectors.resend.models')


# EmailPage contains one sent-email page and its continuation indicator.
@dataclass(frozen=True, slots=True)
class EmailPage:
    # Data contains the sent email references.
    data: tuple[_PublicEmail, ...] = ()
    # HasMore reports whether another page is available.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


EmailPage.__annotations__['data'] = tuple[_PublicEmail, ...] | None
EmailPage.__dataclass_fields__['data'].type = tuple[_PublicEmail, ...] | None
setattr(EmailPage, '__module__', 'dex_connectors.resend.models')


# GetTopicInput selects a topic by provider ID.
@dataclass(frozen=True, slots=True)
class GetTopicInput:
    # ID is the topic ID from Resend's Topics page.
    id: str = ''


setattr(GetTopicInput, '__module__', 'dex_connectors.resend.models')


# Topic contains selected topic fields.
@dataclass(frozen=True, slots=True)
class Topic:
    # ID is the stable provider topic ID.
    id: str = ''
    # Name is the topic name.
    name: str = ''
    # Description is optional text.
    description: str = ''
    # DefaultSubscription is opt_in or opt_out.
    default_subscription: str = ''
    # Visibility is public or private.
    visibility: str = ''


setattr(Topic, '__module__', 'dex_connectors.resend.models')


# ListTopicsInput selects a bounded topic page.
@dataclass(frozen=True, slots=True)
class ListTopicsInput:
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is an exclusive topic ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListTopicsInput, '__module__', 'dex_connectors.resend.models')


# TopicPage contains one page of topics.
@dataclass(frozen=True, slots=True)
class TopicPage:
    # Data contains topic summaries.
    data: tuple[Topic, ...] = ()
    # HasMore indicates that another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


TopicPage.__annotations__['data'] = tuple[Topic, ...] | None
TopicPage.__dataclass_fields__['data'].type = tuple[Topic, ...] | None
setattr(TopicPage, '__module__', 'dex_connectors.resend.models')


# ListEmailAttachmentsInput selects a page of sent-email attachments.
@dataclass(frozen=True, slots=True)
class ListEmailAttachmentsInput:
    # EmailID is the sent email ID.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive attachment ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListEmailAttachmentsInput, '__module__', 'dex_connectors.resend.models')


# EmailAttachment contains metadata but omits Resend's signed download URL.
@dataclass(frozen=True, slots=True)
class EmailAttachment:
    # ID is the attachment ID.
    id: str = ''
    # Filename is the optional original filename.
    filename: str = ''
    # ContentType is the MIME content type.
    content_type: str = ''
    # ContentID identifies an inline attachment.
    content_id: str = ''
    # ContentDisposition is inline or attachment.
    content_disposition: str = ''
    # Size is the attachment size in bytes.
    size: int = 0


setattr(EmailAttachment, '__module__', 'dex_connectors.resend.models')


# EmailAttachmentPage contains attachment metadata and a continuation flag.
@dataclass(frozen=True, slots=True)
class EmailAttachmentPage:
    # Data contains attachment metadata without signed download URLs.
    data: tuple[EmailAttachment, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


EmailAttachmentPage.__annotations__['data'] = tuple[EmailAttachment, ...] | None
EmailAttachmentPage.__dataclass_fields__['data'].type = tuple[EmailAttachment, ...] | None
setattr(EmailAttachmentPage, '__module__', 'dex_connectors.resend.models')


# GetEmailAttachmentInput selects a sent-email attachment.
@dataclass(frozen=True, slots=True)
class GetEmailAttachmentInput:
    # EmailID is the sent email ID.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})
    # AttachmentID is the attachment ID.
    attachment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'attachmentId'})


setattr(GetEmailAttachmentInput, '__module__', 'dex_connectors.resend.models')


# ListReceivedEmailsInput selects a received-email page.
@dataclass(frozen=True, slots=True)
class ListReceivedEmailsInput:
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive received-email ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListReceivedEmailsInput, '__module__', 'dex_connectors.resend.models')


# ReceivedEmail contains safe metadata for a received email.
@dataclass(frozen=True, slots=True)
class ReceivedEmail:
    # ID is the received email ID.
    id: str = ''
    # From is the sender address.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # To contains recipient addresses.
    to: tuple[str, ...] = ()
    # Subject is the email subject.
    subject: str = ''
    # MessageID is the original email Message-ID header.
    message_id: str = ''
    # CreatedAt is the provider receive timestamp.
    created_at: str = ''
    # Attachments contains safe attachment metadata.
    attachments: tuple[EmailAttachment, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))
        object.__setattr__(self, 'attachments', _replace_nil_slices(self.attachments, 1))


ReceivedEmail.__annotations__['to'] = tuple[str, ...] | None
ReceivedEmail.__dataclass_fields__['to'].type = tuple[str, ...] | None
ReceivedEmail.__annotations__['attachments'] = tuple[EmailAttachment, ...] | None
ReceivedEmail.__dataclass_fields__['attachments'].type = tuple[EmailAttachment, ...] | None
setattr(ReceivedEmail, '__module__', 'dex_connectors.resend.models')


# ReceivedEmailPage contains one received-email page.
@dataclass(frozen=True, slots=True)
class ReceivedEmailPage:
    # Data contains received-email metadata.
    data: tuple[ReceivedEmail, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


ReceivedEmailPage.__annotations__['data'] = tuple[ReceivedEmail, ...] | None
ReceivedEmailPage.__dataclass_fields__['data'].type = tuple[ReceivedEmail, ...] | None
setattr(ReceivedEmailPage, '__module__', 'dex_connectors.resend.models')


# GetReceivedEmailInput selects a received email.
@dataclass(frozen=True, slots=True)
class GetReceivedEmailInput:
    # ID is the received email ID.
    id: str = ''


setattr(GetReceivedEmailInput, '__module__', 'dex_connectors.resend.models')


# ListReceivedEmailAttachmentsInput selects a page of received-email attachments.
@dataclass(frozen=True, slots=True)
class ListReceivedEmailAttachmentsInput:
    # EmailID is the received email ID.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive attachment ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListReceivedEmailAttachmentsInput, '__module__', 'dex_connectors.resend.models')


# GetReceivedEmailAttachmentInput selects a received-email attachment.
@dataclass(frozen=True, slots=True)
class GetReceivedEmailAttachmentInput:
    # EmailID is the received email ID.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})
    # AttachmentID is the attachment ID.
    attachment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'attachmentId'})


setattr(GetReceivedEmailAttachmentInput, '__module__', 'dex_connectors.resend.models')


# GetSegmentInput selects a segment.
@dataclass(frozen=True, slots=True)
class GetSegmentInput:
    # ID is the segment ID.
    id: str = ''


setattr(GetSegmentInput, '__module__', 'dex_connectors.resend.models')


# Segment contains selected segment fields.
@dataclass(frozen=True, slots=True)
class Segment:
    # ID is the stable provider segment ID.
    id: str = ''
    # Name is the segment name.
    name: str = ''


setattr(Segment, '__module__', 'dex_connectors.resend.models')


# ListSegmentsInput selects a bounded segment page.
@dataclass(frozen=True, slots=True)
class ListSegmentsInput:
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive segment ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSegmentsInput, '__module__', 'dex_connectors.resend.models')


# SegmentPage contains one segment page.
@dataclass(frozen=True, slots=True)
class SegmentPage:
    # Data contains segment summaries.
    data: tuple[Segment, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


SegmentPage.__annotations__['data'] = tuple[Segment, ...] | None
SegmentPage.__dataclass_fields__['data'].type = tuple[Segment, ...] | None
setattr(SegmentPage, '__module__', 'dex_connectors.resend.models')


# ListSegmentContactsInput selects contacts belonging to a segment.
@dataclass(frozen=True, slots=True)
class ListSegmentContactsInput:
    # SegmentID is the segment ID.
    segment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'segmentId'})
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive contact ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSegmentContactsInput, '__module__', 'dex_connectors.resend.models')


# Contact contains selected global contact fields.
@dataclass(frozen=True, slots=True)
class Contact:
    # ID is the stable Resend contact ID.
    id: str = ''
    # Email is the contact's email address.
    email: str = ''
    # FirstName is the optional given name.
    first_name: str = ''
    # LastName is the optional family name.
    last_name: str = ''
    # Unsubscribed reports the contact's subscription state.
    unsubscribed: bool = False


setattr(Contact, '__module__', 'dex_connectors.resend.models')


# ContactPage contains one contact page and its continuation indicator.
@dataclass(frozen=True, slots=True)
class ContactPage:
    # Data contains the contacts.
    data: tuple[Contact, ...] = ()
    # HasMore reports whether another page is available.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


ContactPage.__annotations__['data'] = tuple[Contact, ...] | None
ContactPage.__dataclass_fields__['data'].type = tuple[Contact, ...] | None
setattr(ContactPage, '__module__', 'dex_connectors.resend.models')


# ListContactSegmentsInput selects a contact's segment page.
@dataclass(frozen=True, slots=True)
class ListContactSegmentsInput:
    # ContactID is the contact ID or email address.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive segment ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListContactSegmentsInput, '__module__', 'dex_connectors.resend.models')


# GetContactTopicsInput selects a contact's topic subscriptions.
@dataclass(frozen=True, slots=True)
class GetContactTopicsInput:
    # ContactID is the contact ID or email address.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive topic ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(GetContactTopicsInput, '__module__', 'dex_connectors.resend.models')


# ContactTopic contains a topic's name and a contact's subscription choice.
@dataclass(frozen=True, slots=True)
class ContactTopic:
    # ID is the topic ID.
    id: str = ''
    # Name is the topic name.
    name: str = ''
    # Description is optional topic text.
    description: str = ''
    # Subscription is opt_in or opt_out.
    subscription: str = ''


setattr(ContactTopic, '__module__', 'dex_connectors.resend.models')


# ContactTopicPage contains one page of a contact's topic subscriptions.
@dataclass(frozen=True, slots=True)
class ContactTopicPage:
    # Data contains topic subscription entries.
    data: tuple[ContactTopic, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


ContactTopicPage.__annotations__['data'] = tuple[ContactTopic, ...] | None
ContactTopicPage.__dataclass_fields__['data'].type = tuple[ContactTopic, ...] | None
setattr(ContactTopicPage, '__module__', 'dex_connectors.resend.models')


# ListContactImportsInput filters a contact-import page.
@dataclass(frozen=True, slots=True)
class ListContactImportsInput:
    # Status is queued, in_progress, completed, or failed; blank includes all.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive import ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListContactImportsInput, '__module__', 'dex_connectors.resend.models')


# ContactImportCounts reports import row results.
@dataclass(frozen=True, slots=True)
class ContactImportCounts:
    # Total is the number of rows.
    total: int = 0
    # Created is the number of new contacts.
    created: int = 0
    # Updated is the number of changed contacts.
    updated: int = 0
    # Skipped is the number of ignored rows.
    skipped: int = 0
    # Failed is the number of failed rows.
    failed: int = 0


setattr(ContactImportCounts, '__module__', 'dex_connectors.resend.models')


# ContactImport describes a queued or completed contact import.
@dataclass(frozen=True, slots=True)
class ContactImport:
    # ID is the import ID.
    id: str = ''
    # Status is queued, in_progress, completed, or failed.
    status: str = ''
    # CreatedAt is the creation timestamp.
    created_at: str = ''
    # CompletedAt is the optional completion timestamp.
    completed_at: str = ''
    # Counts reports imported row outcomes.
    counts: ContactImportCounts = _dataclass_field(default_factory=ContactImportCounts)


setattr(ContactImport, '__module__', 'dex_connectors.resend.models')


# ContactImportPage contains one import page.
@dataclass(frozen=True, slots=True)
class ContactImportPage:
    # Data contains contact import summaries.
    data: tuple[ContactImport, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


ContactImportPage.__annotations__['data'] = tuple[ContactImport, ...] | None
ContactImportPage.__dataclass_fields__['data'].type = tuple[ContactImport, ...] | None
setattr(ContactImportPage, '__module__', 'dex_connectors.resend.models')


# GetContactImportInput selects a contact import.
@dataclass(frozen=True, slots=True)
class GetContactImportInput:
    # ID is the import ID.
    id: str = ''


setattr(GetContactImportInput, '__module__', 'dex_connectors.resend.models')


# GetBroadcastInput selects a broadcast.
@dataclass(frozen=True, slots=True)
class GetBroadcastInput:
    # ID is the broadcast ID.
    id: str = ''


setattr(GetBroadcastInput, '__module__', 'dex_connectors.resend.models')


# Broadcast contains safe broadcast metadata without message content.
@dataclass(frozen=True, slots=True)
class Broadcast:
    # ID is the broadcast ID.
    id: str = ''
    # Name is the draft name.
    name: str = ''
    # SegmentID is the target segment ID.
    segment_id: str = ''
    # From is the verified sender.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # Subject is the email subject.
    subject: str = ''
    # Status is draft, scheduled, queued, sent, or canceled.
    status: str = ''
    # TopicID is the optional topic scope.
    topic_id: str = ''
    # CreatedAt is the creation timestamp.
    created_at: str = ''
    # ScheduledAt is the optional scheduled delivery timestamp.
    scheduled_at: str = ''
    # SentAt is the optional send timestamp.
    sent_at: str = ''


setattr(Broadcast, '__module__', 'dex_connectors.resend.models')


# ListBroadcastsInput selects a broadcast page.
@dataclass(frozen=True, slots=True)
class ListBroadcastsInput:
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive broadcast ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListBroadcastsInput, '__module__', 'dex_connectors.resend.models')


# BroadcastPage contains one broadcast page.
@dataclass(frozen=True, slots=True)
class BroadcastPage:
    # Data contains broadcast summaries.
    data: tuple[Broadcast, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


BroadcastPage.__annotations__['data'] = tuple[Broadcast, ...] | None
BroadcastPage.__dataclass_fields__['data'].type = tuple[Broadcast, ...] | None
setattr(BroadcastPage, '__module__', 'dex_connectors.resend.models')


# ListBroadcastClickedLinksInput selects a clicked-link page.
@dataclass(frozen=True, slots=True)
class ListBroadcastClickedLinksInput:
    # ID is the broadcast ID.
    id: str = ''
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive opaque clicked-link cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListBroadcastClickedLinksInput, '__module__', 'dex_connectors.resend.models')


# BroadcastClickedLink counts clicks on one URL.
@dataclass(frozen=True, slots=True)
class BroadcastClickedLink:
    # ID is an opaque pagination cursor.
    id: str = ''
    # URL is the clicked destination.
    url: str = ''
    # Clicks is the total click count.
    clicks: int = 0
    # UniqueClicks is the distinct recipient click count.
    unique_clicks: int = 0


setattr(BroadcastClickedLink, '__module__', 'dex_connectors.resend.models')


# BroadcastClickedLinkPage contains one clicked-link page.
@dataclass(frozen=True, slots=True)
class BroadcastClickedLinkPage:
    # Data contains clicked-link counts.
    data: tuple[BroadcastClickedLink, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


BroadcastClickedLinkPage.__annotations__['data'] = tuple[BroadcastClickedLink, ...] | None
BroadcastClickedLinkPage.__dataclass_fields__['data'].type = tuple[BroadcastClickedLink, ...] | None
setattr(BroadcastClickedLinkPage, '__module__', 'dex_connectors.resend.models')


# GetContactInput selects one global contact by ID or email address.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    # IDOrEmail is a contact ID or email address; blank is invalid.
    id_or_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'idOrEmail'})


setattr(GetContactInput, '__module__', 'dex_connectors.resend.models')


# ListContactsInput selects a bounded global-contact page.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    # Limit is the page size from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive contact ID cursor; blank starts at the first page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListContactsInput, '__module__', 'dex_connectors.resend.models')


# GetDomainInput selects one sending domain by its Resend ID.
@dataclass(frozen=True, slots=True)
class GetDomainInput:
    # ID is the domain ID; blank is invalid.
    id: str = ''


setattr(GetDomainInput, '__module__', 'dex_connectors.resend.models')


# Domain contains selected sending-domain fields.
@dataclass(frozen=True, slots=True)
class Domain:
    # ID is the stable Resend domain ID.
    id: str = ''
    # Name is the DNS domain name.
    name: str = ''
    # Status is Resend's verification state.
    status: str = ''


setattr(Domain, '__module__', 'dex_connectors.resend.models')


# ListDomainsInput selects a bounded domain page.
@dataclass(frozen=True, slots=True)
class ListDomainsInput:
    # Limit is the page size from 1 through 100; zero retrieves all domains.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive domain ID cursor; it requires a nonzero Limit.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListDomainsInput, '__module__', 'dex_connectors.resend.models')


# DomainPage contains one sending-domain page and its continuation indicator.
@dataclass(frozen=True, slots=True)
class DomainPage:
    # Data contains the domains.
    data: tuple[Domain, ...] = ()
    # HasMore reports whether another page is available.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


DomainPage.__annotations__['data'] = tuple[Domain, ...] | None
DomainPage.__dataclass_fields__['data'].type = tuple[Domain, ...] | None
setattr(DomainPage, '__module__', 'dex_connectors.resend.models')


# ListLogsInput selects one page of API request logs.
@dataclass(frozen=True, slots=True)
class ListLogsInput:
    # Limit is the page size from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive log cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListLogsInput, '__module__', 'dex_connectors.resend.models')


# RequestLog contains non-sensitive API request metadata only.
@dataclass(frozen=True, slots=True)
class RequestLog:
    # ID is the log ID.
    id: str = ''
    # CreatedAt is the request timestamp.
    created_at: str = ''
    # Endpoint is the called API endpoint.
    endpoint: str = ''
    # Method is the HTTP verb.
    method: str = ''
    # ResponseStatus is the HTTP status code.
    response_status: int = 0
    # UserAgent identifies the requesting client when available.
    user_agent: str | None = None


setattr(RequestLog, '__module__', 'dex_connectors.resend.models')


# RequestLogPage contains one log page.
@dataclass(frozen=True, slots=True)
class RequestLogPage:
    # Data contains safe request metadata.
    data: tuple[RequestLog, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


RequestLogPage.__annotations__['data'] = tuple[RequestLog, ...] | None
RequestLogPage.__dataclass_fields__['data'].type = tuple[RequestLog, ...] | None
setattr(RequestLogPage, '__module__', 'dex_connectors.resend.models')


# GetLogInput selects one API request log.
@dataclass(frozen=True, slots=True)
class GetLogInput:
    # ID is the log ID.
    id: str = ''


setattr(GetLogInput, '__module__', 'dex_connectors.resend.models')


# GetTemplateInput selects a template by ID or alias.
@dataclass(frozen=True, slots=True)
class GetTemplateInput:
    # ID is the template ID or alias.
    id: str = ''


setattr(GetTemplateInput, '__module__', 'dex_connectors.resend.models')


# Template contains safe template metadata without message bodies or fallbacks.
@dataclass(frozen=True, slots=True)
class Template:
    # ID is the template ID.
    id: str = ''
    # Name is the template name.
    name: str = ''
    # Alias is the optional lookup alias.
    alias: str = ''
    # From is the optional verified sender.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # Subject is the optional subject.
    subject: str = ''
    # Status is draft or published.
    status: str = ''
    # CurrentVersionID is the active version ID.
    current_version_id: str = ''
    # CreatedAt is the creation timestamp.
    created_at: str = ''
    # UpdatedAt is the most recent update timestamp.
    updated_at: str = ''
    # PublishedAt is the optional publication timestamp.
    published_at: str = ''
    # HasUnpublishedVersions reports whether a draft differs from the published version.
    has_unpublished_versions: bool = False


setattr(Template, '__module__', 'dex_connectors.resend.models')


# ListTemplatesInput selects one template page.
@dataclass(frozen=True, slots=True)
class ListTemplatesInput:
    # Limit is the page size from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive template cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListTemplatesInput, '__module__', 'dex_connectors.resend.models')


# TemplatePage contains one template page.
@dataclass(frozen=True, slots=True)
class TemplatePage:
    # Data contains safe template metadata.
    data: tuple[Template, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


TemplatePage.__annotations__['data'] = tuple[Template, ...] | None
TemplatePage.__dataclass_fields__['data'].type = tuple[Template, ...] | None
setattr(TemplatePage, '__module__', 'dex_connectors.resend.models')


# ListSuppressionsInput selects one page, optionally filtered by origin.
@dataclass(frozen=True, slots=True)
class ListSuppressionsInput:
    # Origin is bounce, complaint, or manual; blank includes all.
    origin: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is the page size from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive suppression cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSuppressionsInput, '__module__', 'dex_connectors.resend.models')


# Suppression contains suppression metadata.
@dataclass(frozen=True, slots=True)
class Suppression:
    # ID is the provider suppression ID.
    id: str = ''
    # Email is the suppressed address.
    email: str = ''
    # Origin is bounce, complaint, or manual.
    origin: str = ''
    # SourceID is the event or email that caused suppression, when present.
    source_id: str = ''
    # CreatedAt is the creation timestamp.
    created_at: str = ''


setattr(Suppression, '__module__', 'dex_connectors.resend.models')


# SuppressionPage contains one page of suppressions.
@dataclass(frozen=True, slots=True)
class SuppressionPage:
    # Data contains suppression metadata.
    data: tuple[Suppression, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


SuppressionPage.__annotations__['data'] = tuple[Suppression, ...] | None
SuppressionPage.__dataclass_fields__['data'].type = tuple[Suppression, ...] | None
setattr(SuppressionPage, '__module__', 'dex_connectors.resend.models')


# GetSuppressionInput selects a suppression by ID or email.
@dataclass(frozen=True, slots=True)
class GetSuppressionInput:
    # Suppression is the ID or email address.
    suppression: str = ''


setattr(GetSuppressionInput, '__module__', 'dex_connectors.resend.models')


# GetWebhookInput selects one webhook.
@dataclass(frozen=True, slots=True)
class GetWebhookInput:
    # ID is the webhook ID.
    id: str = ''


setattr(GetWebhookInput, '__module__', 'dex_connectors.resend.models')


# Webhook contains subscription metadata and excludes its signing secret.
@dataclass(frozen=True, slots=True)
class Webhook:
    # ID is the webhook ID.
    id: str = ''
    # Endpoint is the HTTPS receiver URL.
    endpoint: str = ''
    # Events contains subscribed provider event types.
    events: tuple[str, ...] = ()
    # Status is enabled or disabled.
    status: str = ''
    # CreatedAt is the creation timestamp.
    created_at: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'events', _replace_nil_slices(self.events, 1))


Webhook.__annotations__['events'] = tuple[str, ...] | None
Webhook.__dataclass_fields__['events'].type = tuple[str, ...] | None
setattr(Webhook, '__module__', 'dex_connectors.resend.models')


# ListWebhooksInput selects a webhook page.
@dataclass(frozen=True, slots=True)
class ListWebhooksInput:
    # Limit is the page size from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive webhook cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListWebhooksInput, '__module__', 'dex_connectors.resend.models')


# WebhookPage contains one webhook page.
@dataclass(frozen=True, slots=True)
class WebhookPage:
    # Data contains webhook metadata.
    data: tuple[Webhook, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


WebhookPage.__annotations__['data'] = tuple[Webhook, ...] | None
WebhookPage.__dataclass_fields__['data'].type = tuple[Webhook, ...] | None
setattr(WebhookPage, '__module__', 'dex_connectors.resend.models')


# ListWebhookEventsInput selects one delivery event page.
@dataclass(frozen=True, slots=True)
class ListWebhookEventsInput:
    # WebhookID is the subscription ID.
    webhook_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'webhookId'})
    # Limit is the page size from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive event cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListWebhookEventsInput, '__module__', 'dex_connectors.resend.models')


# WebhookEvent contains delivery metadata without the payload.
@dataclass(frozen=True, slots=True)
class WebhookEvent:
    # ID is the event ID.
    id: str = ''
    # Type is the provider event type.
    type: str = ''
    # CreatedAt is the event timestamp.
    created_at: str = ''
    # Status is pending, attempting, success, or failed.
    status: str = ''
    # NextAttemptAt is the next scheduled attempt timestamp, when present.
    next_attempt_at: str = ''


setattr(WebhookEvent, '__module__', 'dex_connectors.resend.models')


# WebhookEventPage contains one delivery event page.
@dataclass(frozen=True, slots=True)
class WebhookEventPage:
    # Data contains delivery event metadata.
    data: tuple[WebhookEvent, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


WebhookEventPage.__annotations__['data'] = tuple[WebhookEvent, ...] | None
WebhookEventPage.__dataclass_fields__['data'].type = tuple[WebhookEvent, ...] | None
setattr(WebhookEventPage, '__module__', 'dex_connectors.resend.models')


# GetWebhookEventInput selects one delivery event.
@dataclass(frozen=True, slots=True)
class GetWebhookEventInput:
    # WebhookID is the subscription ID.
    webhook_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'webhookId'})
    # EventID is the delivery event ID.
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})


setattr(GetWebhookEventInput, '__module__', 'dex_connectors.resend.models')


# ListWebhookEventAttemptsInput selects one delivery attempt page.
@dataclass(frozen=True, slots=True)
class ListWebhookEventAttemptsInput:
    # WebhookID is the subscription ID.
    webhook_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'webhookId'})
    # EventID is the delivery event ID.
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})
    # Limit is the page size from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive attempt cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListWebhookEventAttemptsInput, '__module__', 'dex_connectors.resend.models')


# WebhookEventAttempt contains delivery status without receiver response data.
@dataclass(frozen=True, slots=True)
class WebhookEventAttempt:
    # ID is the attempt ID.
    id: str = ''
    # HTTPStatusCode is the receiver response status.
    http_status_code: int = 0
    # SentAt is the delivery timestamp.
    sent_at: str = ''


setattr(WebhookEventAttempt, '__module__', 'dex_connectors.resend.models')


# WebhookEventAttemptPage contains one delivery attempt page.
@dataclass(frozen=True, slots=True)
class WebhookEventAttemptPage:
    # Data contains delivery status metadata.
    data: tuple[WebhookEventAttempt, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


WebhookEventAttemptPage.__annotations__['data'] = tuple[WebhookEventAttempt, ...] | None
WebhookEventAttemptPage.__dataclass_fields__['data'].type = tuple[WebhookEventAttempt, ...] | None
setattr(WebhookEventAttemptPage, '__module__', 'dex_connectors.resend.models')


# GetAutomationInput selects an automation.
@dataclass(frozen=True, slots=True)
class GetAutomationInput:
    # ID is the automation ID.
    id: str = ''


setattr(GetAutomationInput, '__module__', 'dex_connectors.resend.models')


# Automation contains safe metadata without step configurations.
@dataclass(frozen=True, slots=True)
class Automation:
    # ID is the automation ID.
    id: str = ''
    # Name is the automation name.
    name: str = ''
    # Status is enabled or disabled.
    status: str = ''
    # CreatedAt is the creation timestamp.
    created_at: str = ''
    # UpdatedAt is the update timestamp.
    updated_at: str = ''


setattr(Automation, '__module__', 'dex_connectors.resend.models')


# ListAutomationsInput selects a page, optionally by status.
@dataclass(frozen=True, slots=True)
class ListAutomationsInput:
    # Status is enabled or disabled; blank includes both.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is the page size from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive automation cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListAutomationsInput, '__module__', 'dex_connectors.resend.models')


# AutomationPage contains one automation page.
@dataclass(frozen=True, slots=True)
class AutomationPage:
    # Data contains safe automation metadata.
    data: tuple[Automation, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


AutomationPage.__annotations__['data'] = tuple[Automation, ...] | None
AutomationPage.__dataclass_fields__['data'].type = tuple[Automation, ...] | None
setattr(AutomationPage, '__module__', 'dex_connectors.resend.models')


# ListAutomationRunsInput selects a run page.
@dataclass(frozen=True, slots=True)
class ListAutomationRunsInput:
    # AutomationID is the automation ID.
    automation_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'automationId'})
    # Status filters by a comma-separated list of running, completed, failed, cancelled.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is the page size from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive run cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListAutomationRunsInput, '__module__', 'dex_connectors.resend.models')


# AutomationRun contains run status without step outputs or errors.
@dataclass(frozen=True, slots=True)
class AutomationRun:
    # ID is the run ID.
    id: str = ''
    # Status is running, completed, failed, or cancelled.
    status: str = ''
    # StartedAt is the optional start timestamp.
    started_at: str = ''
    # CompletedAt is the optional completion timestamp.
    completed_at: str = ''
    # CreatedAt is the creation timestamp.
    created_at: str = ''


setattr(AutomationRun, '__module__', 'dex_connectors.resend.models')


# AutomationRunPage contains one run page.
@dataclass(frozen=True, slots=True)
class AutomationRunPage:
    # Data contains safe run status metadata.
    data: tuple[AutomationRun, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


AutomationRunPage.__annotations__['data'] = tuple[AutomationRun, ...] | None
AutomationRunPage.__dataclass_fields__['data'].type = tuple[AutomationRun, ...] | None
setattr(AutomationRunPage, '__module__', 'dex_connectors.resend.models')


# GetAutomationRunInput selects one run.
@dataclass(frozen=True, slots=True)
class GetAutomationRunInput:
    # AutomationID is the automation ID.
    automation_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'automationId'})
    # RunID is the run ID.
    run_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'runId'})


setattr(GetAutomationRunInput, '__module__', 'dex_connectors.resend.models')


# GetInboxInput selects an inbox by ID or email address.
@dataclass(frozen=True, slots=True)
class GetInboxInput:
    # ID is the inbox ID or email address.
    id: str = ''


setattr(GetInboxInput, '__module__', 'dex_connectors.resend.models')


# Inbox contains safe inbox metadata.
@dataclass(frozen=True, slots=True)
class Inbox:
    # ID is the inbox ID.
    id: str = ''
    # Name is the internal display name.
    name: str = ''
    # EmailAddress is the inbox address.
    email_address: str = ''
    # DomainID is the sending domain ID.
    domain_id: str = ''
    # ReceivingAddress is the optional forwarding destination.
    receiving_address: str = ''
    # FromName is the recipient-visible sender name.
    from_name: str = ''
    # Unread counts unread threads in the inbox folder.
    unread: int = 0
    # Drafts counts unsent drafts.
    drafts: int = 0
    # LastReceived is the newest received email timestamp.
    last_received: str = ''
    # CreatedAt is the creation timestamp.
    created_at: str = ''
    # UpdatedAt is the update timestamp.
    updated_at: str = ''


setattr(Inbox, '__module__', 'dex_connectors.resend.models')


# ListInboxesInput selects one inbox page.
@dataclass(frozen=True, slots=True)
class ListInboxesInput:
    # Limit is the page size from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive inbox ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListInboxesInput, '__module__', 'dex_connectors.resend.models')


# InboxPage contains one inbox page.
@dataclass(frozen=True, slots=True)
class InboxPage:
    # Data contains safe inbox metadata.
    data: tuple[Inbox, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


InboxPage.__annotations__['data'] = tuple[Inbox, ...] | None
InboxPage.__dataclass_fields__['data'].type = tuple[Inbox, ...] | None
setattr(InboxPage, '__module__', 'dex_connectors.resend.models')


# GetInboxAgentInput selects one inbox's agent settings.
@dataclass(frozen=True, slots=True)
class GetInboxAgentInput:
    # InboxID is the inbox ID or email address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})


setattr(GetInboxAgentInput, '__module__', 'dex_connectors.resend.models')


# InboxAgentSettings exposes agent tone and actions without instructions.
@dataclass(frozen=True, slots=True)
class InboxAgentSettings:
    # Tone is concise_professional, concise_casual, expanded_professional, or expanded_casual.
    tone: str = ''
    # Actions contains enabled provider action names.
    actions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'actions', _replace_nil_slices(self.actions, 1))


InboxAgentSettings.__annotations__['actions'] = tuple[str, ...] | None
InboxAgentSettings.__dataclass_fields__['actions'].type = tuple[str, ...] | None
setattr(InboxAgentSettings, '__module__', 'dex_connectors.resend.models')


# ListInboxLabelsInput selects all labels on one inbox.
@dataclass(frozen=True, slots=True)
class ListInboxLabelsInput:
    # InboxID is the inbox ID or email address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})


setattr(ListInboxLabelsInput, '__module__', 'dex_connectors.resend.models')


# InboxLabel contains label metadata.
@dataclass(frozen=True, slots=True)
class InboxLabel:
    # ID is the label ID.
    id: str = ''
    # Name is the label name.
    name: str = ''
    # Color is the uppercase #RRGGBB color.
    color: str = ''
    # CreatedAt is the creation timestamp.
    created_at: str = ''


setattr(InboxLabel, '__module__', 'dex_connectors.resend.models')


# InboxLabelList contains all labels on one inbox.
@dataclass(frozen=True, slots=True)
class InboxLabelList:
    # Data contains the labels.
    data: tuple[InboxLabel, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


InboxLabelList.__annotations__['data'] = tuple[InboxLabel, ...] | None
InboxLabelList.__dataclass_fields__['data'].type = tuple[InboxLabel, ...] | None
setattr(InboxLabelList, '__module__', 'dex_connectors.resend.models')


# GetInboxThreadInput identifies an inbox thread.
@dataclass(frozen=True, slots=True)
class GetInboxThreadInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # ThreadID is the thread ID.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})


setattr(GetInboxThreadInput, '__module__', 'dex_connectors.resend.models')


# InboxThreadReference identifies a changed thread.
@dataclass(frozen=True, slots=True)
class InboxThreadReference:
    # ID is the thread ID.
    id: str = ''
    # Folder is the thread folder after a change.
    folder: str = ''
    # Read reports whether all messages are read after a change.
    read: bool = False


setattr(InboxThreadReference, '__module__', 'dex_connectors.resend.models')


# GetDomainClaimInput selects a placeholder domain's latest claim.
@dataclass(frozen=True, slots=True)
class GetDomainClaimInput:
    # DomainID is the placeholder domain ID.
    domain_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'domainId'})


setattr(GetDomainClaimInput, '__module__', 'dex_connectors.resend.models')


# DomainClaimRecord is the public DNS TXT challenge to publish.
@dataclass(frozen=True, slots=True)
class DomainClaimRecord:
    # Type is TXT.
    type: str = ''
    # Name is the DNS record name.
    name: str = ''
    # Value is the publicly published DNS challenge value.
    value: str = ''
    # TTL is the DNS time-to-live suggestion.
    ttl: str = ''


setattr(DomainClaimRecord, '__module__', 'dex_connectors.resend.models')


# DomainClaim describes an ownership claim and public DNS challenge.
@dataclass(frozen=True, slots=True)
class DomainClaim:
    # ID is the provider claim ID.
    id: str = ''
    # Name is the claimed DNS domain.
    name: str = ''
    # Status is the provider claim status.
    status: str = ''
    # DomainID is the placeholder domain ID.
    domain_id: str = ''
    # Region is the sending region.
    region: str = ''
    # Record is the public DNS TXT challenge.
    record: DomainClaimRecord = _dataclass_field(default_factory=DomainClaimRecord)


setattr(DomainClaim, '__module__', 'dex_connectors.resend.models')


# ListInboxThreadsInput selects one page of thread metadata.
@dataclass(frozen=True, slots=True)
class ListInboxThreadsInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # Folders filters by inbox, archive, spam, sent, or trash.
    folders: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Labels filters by up to 50 label IDs.
    labels: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Read filters by all-read or at-least-one-unread.
    read: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Limit is the page size, from 1 through 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is an exclusive thread ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Before is an exclusive thread ID cursor.
    before: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListInboxThreadsInput, '__module__', 'dex_connectors.resend.models')


# InboxThread is safe thread metadata without message bodies.
@dataclass(frozen=True, slots=True)
class InboxThread:
    # ID is the thread ID.
    id: str = ''
    # Subject is the latest subject.
    subject: str = ''
    # Folder is inbox, archive, spam, sent, or trash.
    folder: str = ''
    # Read reports whether all messages are read.
    read: bool = False
    # EmailCount counts messages.
    email_count: int = 0
    # HasAttachment reports an attachment on the latest message.
    has_attachment: bool = False
    # HasDraft reports an unsent draft.
    has_draft: bool = False
    # ReceivedAt is the latest activity timestamp.
    received_at: str = ''
    # MatchedEmailID is the matching email in a search result.
    matched_email_id: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(InboxThread, '__module__', 'dex_connectors.resend.models')


# InboxThreadPage is one page of thread summaries.
@dataclass(frozen=True, slots=True)
class InboxThreadPage:
    # Data contains thread summaries.
    data: tuple[InboxThread, ...] = ()
    # HasMore indicates another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


InboxThreadPage.__annotations__['data'] = tuple[InboxThread, ...] | None
InboxThreadPage.__dataclass_fields__['data'].type = tuple[InboxThread, ...] | None
setattr(InboxThreadPage, '__module__', 'dex_connectors.resend.models')


# SearchInboxThreadsInput searches thread metadata.
@dataclass(frozen=True, slots=True)
class SearchInboxThreadsInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # Folders filters by inbox, archive, spam, sent, or trash.
    folders: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Labels filters by label IDs.
    labels: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Read filters by all-read or at-least-one-unread.
    read: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Limit is the page size.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is an exclusive thread ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Before is an exclusive thread ID cursor.
    before: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Query searches subject, body, senders, recipients, and attachment names.
    query: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # From matches one or more senders.
    from_: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'from', 'dex_json_omit_default': True})
    # To matches one or more recipients.
    to: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Cc matches one or more CC recipients.
    cc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Bcc matches one or more BCC recipients.
    bcc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # HasAttachment filters by attachment presence.
    has_attachment: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'hasAttachment', 'dex_json_omit_default': True})
    # StartDate is the inclusive date or ISO 8601 timestamp.
    start_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'startDate', 'dex_json_omit_default': True})
    # EndDate is the inclusive date or ISO 8601 timestamp.
    end_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'endDate', 'dex_json_omit_default': True})


setattr(SearchInboxThreadsInput, '__module__', 'dex_connectors.resend.models')


# ListInboxThreadEmailsInput selects a page of thread email metadata.
@dataclass(frozen=True, slots=True)
class ListInboxThreadEmailsInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # ThreadID is the thread ID.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})
    # Limit is the page size, from 1 through 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is an exclusive email ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Before is an exclusive email ID cursor.
    before: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListInboxThreadEmailsInput, '__module__', 'dex_connectors.resend.models')


# InboxThreadEmail exposes message metadata without body or attachments.
@dataclass(frozen=True, slots=True)
class InboxThreadEmail:
    # ID is the message ID.
    id: str = ''
    # Direction is inbound or outbound.
    direction: str = ''
    # From is the sender.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # To lists recipients.
    to: tuple[str, ...] = ()
    # Subject is the message subject.
    subject: str = ''
    # Read reports read state.
    read: bool = False
    # ReceivedAt is the arrival or send timestamp.
    received_at: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))


InboxThreadEmail.__annotations__['to'] = tuple[str, ...] | None
InboxThreadEmail.__dataclass_fields__['to'].type = tuple[str, ...] | None
setattr(InboxThreadEmail, '__module__', 'dex_connectors.resend.models')


# InboxThreadEmailPage is one page of email metadata.
@dataclass(frozen=True, slots=True)
class InboxThreadEmailPage:
    # Data contains email metadata.
    data: tuple[InboxThreadEmail, ...] = ()
    # HasMore indicates another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


InboxThreadEmailPage.__annotations__['data'] = tuple[InboxThreadEmail, ...] | None
InboxThreadEmailPage.__dataclass_fields__['data'].type = tuple[InboxThreadEmail, ...] | None
setattr(InboxThreadEmailPage, '__module__', 'dex_connectors.resend.models')


# GetInboxThreadEmailInput identifies one email within a thread.
@dataclass(frozen=True, slots=True)
class GetInboxThreadEmailInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # ThreadID is the thread ID.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})
    # EmailID is the email ID.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})


setattr(GetInboxThreadEmailInput, '__module__', 'dex_connectors.resend.models')


# ListInboxDraftsInput selects a page of unsent drafts.
@dataclass(frozen=True, slots=True)
class ListInboxDraftsInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # Limit is the page size from 1 to 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is an exclusive draft ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Before is an exclusive draft ID cursor.
    before: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListInboxDraftsInput, '__module__', 'dex_connectors.resend.models')


# InboxDraft contains metadata without message bodies or attachments.
@dataclass(frozen=True, slots=True)
class InboxDraft:
    # ID is the draft ID.
    id: str = ''
    # Type is standalone or reply.
    type: str = ''
    # ThreadID is the reply thread, if any.
    thread_id: str = ''
    # ReplyToEmailID is the replied-to email, if any.
    reply_to_email_id: str = ''
    # Subject is the message subject.
    subject: str = ''
    # To lists recipients.
    to: tuple[str, ...] = ()
    # CreatedAt is the creation time.
    created_at: str = ''
    # UpdatedAt is the latest update time.
    updated_at: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))


InboxDraft.__annotations__['to'] = tuple[str, ...] | None
InboxDraft.__dataclass_fields__['to'].type = tuple[str, ...] | None
setattr(InboxDraft, '__module__', 'dex_connectors.resend.models')


# InboxDraftPage is one page of unsent draft metadata.
@dataclass(frozen=True, slots=True)
class InboxDraftPage:
    # Data contains draft metadata.
    data: tuple[InboxDraft, ...] = ()
    # HasMore indicates another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


InboxDraftPage.__annotations__['data'] = tuple[InboxDraft, ...] | None
InboxDraftPage.__dataclass_fields__['data'].type = tuple[InboxDraft, ...] | None
setattr(InboxDraftPage, '__module__', 'dex_connectors.resend.models')


# GetInboxDraftInput identifies one unsent draft.
@dataclass(frozen=True, slots=True)
class GetInboxDraftInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # DraftID is the draft ID.
    draft_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'draftId'})


setattr(GetInboxDraftInput, '__module__', 'dex_connectors.resend.models')


# ListBroadcastRecipientsInput filters recipients by event.
@dataclass(frozen=True, slots=True)
class ListBroadcastRecipientsInput:
    # ID is the broadcast ID.
    id: str = ''
    # Type is sent, delivered, opened, clicked, bounced, complained, unsubscribed, or suppressed.
    type: str = ''
    # Email optionally filters by an address substring.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # BounceType optionally filters bounced events by permanent, transient, or undetermined.
    bounce_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'bounceType', 'dex_json_omit_default': True})
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive opaque recipient cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListBroadcastRecipientsInput, '__module__', 'dex_connectors.resend.models')


# BroadcastRecipient contains a recipient event summary.
@dataclass(frozen=True, slots=True)
class BroadcastRecipient:
    # ID is an opaque pagination cursor.
    id: str = ''
    # ContactID is the associated contact ID when available.
    contact_id: str = ''
    # Email is the recipient address.
    email: str = ''
    # Count is the number of matching events.
    count: int = 0
    # BounceType classifies a bounced recipient.
    bounce_type: str = ''


setattr(BroadcastRecipient, '__module__', 'dex_connectors.resend.models')


# BroadcastRecipientPage contains one recipient page.
@dataclass(frozen=True, slots=True)
class BroadcastRecipientPage:
    # Data contains recipient event summaries.
    data: tuple[BroadcastRecipient, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


BroadcastRecipientPage.__annotations__['data'] = tuple[BroadcastRecipient, ...] | None
BroadcastRecipientPage.__dataclass_fields__['data'].type = tuple[BroadcastRecipient, ...] | None
setattr(BroadcastRecipientPage, '__module__', 'dex_connectors.resend.models')


# GetContactPropertyInput selects a contact property.
@dataclass(frozen=True, slots=True)
class GetContactPropertyInput:
    # ID is the property ID.
    id: str = ''


setattr(GetContactPropertyInput, '__module__', 'dex_connectors.resend.models')


# ContactProperty contains a typed property definition.
@dataclass(frozen=True, slots=True)
class ContactProperty:
    # ID is the stable provider property ID.
    id: str = ''
    # Key is the contact property identifier.
    key: str = ''
    # Type is string or number.
    type: str = ''
    # FallbackValue is the provider's default string or number.
    fallback_value: Any = None


setattr(ContactProperty, '__module__', 'dex_connectors.resend.models')


# ListContactPropertiesInput selects a bounded property page.
@dataclass(frozen=True, slots=True)
class ListContactPropertiesInput:
    # Limit is the page size, from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive property ID cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListContactPropertiesInput, '__module__', 'dex_connectors.resend.models')


# ContactPropertyPage contains one property page.
@dataclass(frozen=True, slots=True)
class ContactPropertyPage:
    # Data contains property definitions.
    data: tuple[ContactProperty, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


ContactPropertyPage.__annotations__['data'] = tuple[ContactProperty, ...] | None
ContactPropertyPage.__dataclass_fields__['data'].type = tuple[ContactProperty, ...] | None
setattr(ContactPropertyPage, '__module__', 'dex_connectors.resend.models')


# GetEventInput selects an event type by ID or name.
@dataclass(frozen=True, slots=True)
class GetEventInput:
    # Identifier is the event ID or name.
    identifier: str = ''


setattr(GetEventInput, '__module__', 'dex_connectors.resend.models')


# Event contains an automation event type and its schema.
@dataclass(frozen=True, slots=True)
class Event:
    # ID is the event ID.
    id: str = ''
    # Name is the event name.
    name: str = ''
    # Schema maps payload keys to supported types.
    schema: dict[str, str] | None = None
    # CreatedAt is the creation timestamp.
    created_at: str = ''
    # UpdatedAt is the optional update timestamp.
    updated_at: str = ''


setattr(Event, '__module__', 'dex_connectors.resend.models')


# ListEventsInput selects one event type page.
@dataclass(frozen=True, slots=True)
class ListEventsInput:
    # Limit is the page size from 1 through 100; zero uses Resend's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the exclusive event cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListEventsInput, '__module__', 'dex_connectors.resend.models')


# EventPage contains one event type page.
@dataclass(frozen=True, slots=True)
class EventPage:
    # Data contains event type summaries.
    data: tuple[Event, ...] = ()
    # HasMore reports whether another page exists.
    has_more: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


EventPage.__annotations__['data'] = tuple[Event, ...] | None
EventPage.__dataclass_fields__['data'].type = tuple[Event, ...] | None
setattr(EventPage, '__module__', 'dex_connectors.resend.models')


# GetUsageInput selects the current account's usage counters.
@dataclass(frozen=True, slots=True)
class GetUsageInput:
    # Period is all, daily, or monthly; blank means all.
    period: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(GetUsageInput, '__module__', 'dex_connectors.resend.models')


# UsageCounters reports message counts in one period.
@dataclass(frozen=True, slots=True)
class UsageCounters:
    # Used is sent plus received messages.
    used: int = 0
    # Limit is nil when the period has no configured limit.
    limit: int | None = None
    # Sent is the number of outbound messages.
    sent: int = 0
    # Received is the number of inbound messages.
    received: int = 0
    # ResetsAt is the daily counter reset timestamp, when present.
    resets_at: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(UsageCounters, '__module__', 'dex_connectors.resend.models')


@dataclass(frozen=True, slots=True)
class AccountUsageEmails:
    # Daily reports the current day's counters.
    daily: UsageCounters = _dataclass_field(default_factory=UsageCounters)
    # Monthly reports the billing period's counters.
    monthly: UsageCounters = _dataclass_field(default_factory=UsageCounters)


setattr(AccountUsageEmails, '__module__', 'dex_connectors.resend.models')


# AccountUsage contains daily and monthly email usage.
@dataclass(frozen=True, slots=True)
class AccountUsage:
    # Emails contains email message counters.
    emails: AccountUsageEmails = _dataclass_field(default_factory=AccountUsageEmails)


setattr(AccountUsage, '__module__', 'dex_connectors.resend.models')


# GetEmailMetricsInput filters aggregate email metrics.
@dataclass(frozen=True, slots=True)
class GetEmailMetricsInput:
    # StartDate is the inclusive ISO 8601 date or datetime; blank uses Resend's default.
    start_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'startDate', 'dex_json_omit_default': True})
    # EndDate is the exclusive ISO 8601 date or datetime; blank means now.
    end_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'endDate', 'dex_json_omit_default': True})
    # Timezone is an IANA timezone; blank uses UTC.
    timezone: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Granularity is hourly, daily, weekly, or monthly; blank uses daily.
    granularity: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Metrics names the requested measures; empty uses all available measures.
    metrics: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Dimensions names period, domain, email, or broadcast groupings.
    dimensions: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # DomainIDs filters to at most 100 sending domain IDs.
    domain_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'domainIds', 'dex_json_omit_default': True})
    # EmailIDs filters to at most 100 email IDs.
    email_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'emailIds', 'dex_json_omit_default': True})
    # BroadcastIDs filters to at most 100 broadcast IDs.
    broadcast_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'broadcastIds', 'dex_json_omit_default': True})


setattr(GetEmailMetricsInput, '__module__', 'dex_connectors.resend.models')


# EmailMetrics contains aggregate measures and dimensional rows.
@dataclass(frozen=True, slots=True)
class EmailMetrics:
    # StartDate is the effective beginning of the range.
    start_date: str = ''
    # EndDate is the effective end of the range.
    end_date: str = ''
    # Metrics lists returned measure names.
    metrics: tuple[str, ...] = ()
    # Dimensions lists returned groupings.
    dimensions: tuple[str, ...] = ()
    # Granularity is the effective period bucket size.
    granularity: str = ''
    # Totals contains measure values for the whole range.
    totals: dict[str, float] | None = None
    # Data contains dimensional rows with provider-defined measure keys.
    data: tuple[dict[str, Any] | None, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'metrics', _replace_nil_slices(self.metrics, 1))
        object.__setattr__(self, 'dimensions', _replace_nil_slices(self.dimensions, 1))


EmailMetrics.__annotations__['metrics'] = tuple[str, ...] | None
EmailMetrics.__dataclass_fields__['metrics'].type = tuple[str, ...] | None
EmailMetrics.__annotations__['dimensions'] = tuple[str, ...] | None
EmailMetrics.__dataclass_fields__['dimensions'].type = tuple[str, ...] | None
setattr(EmailMetrics, '__module__', 'dex_connectors.resend.models')


# DeleteContactInput selects one global contact.
@dataclass(frozen=True, slots=True)
class DeleteContactInput:
    # IDOrEmail is the contact ID or email address.
    id_or_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'idOrEmail'})


setattr(DeleteContactInput, '__module__', 'dex_connectors.resend.models')


# DeletedContact records Resend's deletion acknowledgement.
@dataclass(frozen=True, slots=True)
class DeletedContact:
    # Contact is the deleted contact's identifier.
    contact: str = ''
    # Deleted confirms that Resend accepted deletion.
    deleted: bool = False


setattr(DeletedContact, '__module__', 'dex_connectors.resend.models')


# DeleteDomainInput selects one sending domain.
@dataclass(frozen=True, slots=True)
class DeleteDomainInput:
    # ID is the domain ID.
    id: str = ''


setattr(DeleteDomainInput, '__module__', 'dex_connectors.resend.models')


# DeletedDomain records Resend's deletion acknowledgement.
@dataclass(frozen=True, slots=True)
class DeletedDomain:
    # ID is the deleted domain's identifier.
    id: str = ''
    # Deleted confirms that Resend accepted deletion.
    deleted: bool = False


setattr(DeletedDomain, '__module__', 'dex_connectors.resend.models')


# DeleteTopicInput selects a topic for deletion.
@dataclass(frozen=True, slots=True)
class DeleteTopicInput:
    # ID is the topic ID.
    id: str = ''


setattr(DeleteTopicInput, '__module__', 'dex_connectors.resend.models')


# DeletedTopic records a provider deletion acknowledgement.
@dataclass(frozen=True, slots=True)
class DeletedTopic:
    # ID is the deleted topic ID.
    id: str = ''
    # Deleted confirms that deletion succeeded.
    deleted: bool = False


setattr(DeletedTopic, '__module__', 'dex_connectors.resend.models')


# DeleteSegmentInput selects a segment for deletion.
@dataclass(frozen=True, slots=True)
class DeleteSegmentInput:
    # ID is the segment ID.
    id: str = ''


setattr(DeleteSegmentInput, '__module__', 'dex_connectors.resend.models')


# DeletedSegment records a provider deletion acknowledgement.
@dataclass(frozen=True, slots=True)
class DeletedSegment:
    # ID is the deleted segment ID.
    id: str = ''
    # Deleted confirms that deletion succeeded.
    deleted: bool = False


setattr(DeletedSegment, '__module__', 'dex_connectors.resend.models')


# DeleteContactPropertyInput selects a property for deletion.
@dataclass(frozen=True, slots=True)
class DeleteContactPropertyInput:
    # ID is the property ID.
    id: str = ''


setattr(DeleteContactPropertyInput, '__module__', 'dex_connectors.resend.models')


# DeletedContactProperty records a provider deletion acknowledgement.
@dataclass(frozen=True, slots=True)
class DeletedContactProperty:
    # ID is the deleted property ID.
    id: str = ''
    # Deleted confirms that deletion succeeded.
    deleted: bool = False


setattr(DeletedContactProperty, '__module__', 'dex_connectors.resend.models')


# DeleteBroadcastInput selects a draft broadcast for deletion.
@dataclass(frozen=True, slots=True)
class DeleteBroadcastInput:
    # ID is the draft broadcast ID.
    id: str = ''


setattr(DeleteBroadcastInput, '__module__', 'dex_connectors.resend.models')


# DeletedBroadcast records a draft deletion acknowledgement.
@dataclass(frozen=True, slots=True)
class DeletedBroadcast:
    # ID is the deleted broadcast ID.
    id: str = ''
    # Deleted confirms that deletion succeeded.
    deleted: bool = False


setattr(DeletedBroadcast, '__module__', 'dex_connectors.resend.models')


# DeleteTemplateInput selects a template for deletion.
@dataclass(frozen=True, slots=True)
class DeleteTemplateInput:
    # ID is the template ID or alias.
    id: str = ''


setattr(DeleteTemplateInput, '__module__', 'dex_connectors.resend.models')


# DeletedTemplate records a deletion acknowledgement.
@dataclass(frozen=True, slots=True)
class DeletedTemplate:
    # ID is the deleted template ID.
    id: str = ''
    # Deleted confirms the deletion.
    deleted: bool = False


setattr(DeletedTemplate, '__module__', 'dex_connectors.resend.models')


# DeleteSuppressionInput selects a suppression by ID or email.
@dataclass(frozen=True, slots=True)
class DeleteSuppressionInput:
    # Suppression is the ID or email address.
    suppression: str = ''


setattr(DeleteSuppressionInput, '__module__', 'dex_connectors.resend.models')


# DeletedSuppression confirms one removal.
@dataclass(frozen=True, slots=True)
class DeletedSuppression:
    # ID is the removed suppression ID.
    id: str = ''
    # Deleted confirms removal.
    deleted: bool = False


setattr(DeletedSuppression, '__module__', 'dex_connectors.resend.models')


# DeleteWebhookInput selects a webhook for removal.
@dataclass(frozen=True, slots=True)
class DeleteWebhookInput:
    # ID is the webhook ID.
    id: str = ''


setattr(DeleteWebhookInput, '__module__', 'dex_connectors.resend.models')


# DeletedWebhook confirms one removal.
@dataclass(frozen=True, slots=True)
class DeletedWebhook:
    # ID is the removed webhook ID.
    id: str = ''
    # Deleted confirms removal.
    deleted: bool = False


setattr(DeletedWebhook, '__module__', 'dex_connectors.resend.models')


# DeleteEventInput selects an event type for removal.
@dataclass(frozen=True, slots=True)
class DeleteEventInput:
    # Identifier is the event ID or name.
    identifier: str = ''


setattr(DeleteEventInput, '__module__', 'dex_connectors.resend.models')


# DeletedEvent confirms one event type removal.
@dataclass(frozen=True, slots=True)
class DeletedEvent:
    # ID is the removed event ID.
    id: str = ''
    # Deleted confirms removal.
    deleted: bool = False


setattr(DeletedEvent, '__module__', 'dex_connectors.resend.models')


# DeleteAutomationInput selects an automation for removal.
@dataclass(frozen=True, slots=True)
class DeleteAutomationInput:
    # ID is the automation ID.
    id: str = ''


setattr(DeleteAutomationInput, '__module__', 'dex_connectors.resend.models')


# DeletedAutomation confirms one removal.
@dataclass(frozen=True, slots=True)
class DeletedAutomation:
    # ID is the removed automation ID.
    id: str = ''
    # Deleted confirms removal.
    deleted: bool = False


setattr(DeletedAutomation, '__module__', 'dex_connectors.resend.models')


# DeleteInboxInput selects an inbox for removal.
@dataclass(frozen=True, slots=True)
class DeleteInboxInput:
    # ID is the inbox ID or email address.
    id: str = ''


setattr(DeleteInboxInput, '__module__', 'dex_connectors.resend.models')


# DeletedInbox confirms one removal.
@dataclass(frozen=True, slots=True)
class DeletedInbox:
    # ID is the removed inbox ID.
    id: str = ''
    # Deleted confirms removal.
    deleted: bool = False


setattr(DeletedInbox, '__module__', 'dex_connectors.resend.models')


# DeleteInboxLabelInput selects one inbox label for removal.
@dataclass(frozen=True, slots=True)
class DeleteInboxLabelInput:
    # InboxID is the inbox ID or email address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # LabelID is the label ID.
    label_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'labelId'})


setattr(DeleteInboxLabelInput, '__module__', 'dex_connectors.resend.models')


# DeletedInboxLabel confirms one label removal.
@dataclass(frozen=True, slots=True)
class DeletedInboxLabel:
    # ID is the removed label ID.
    id: str = ''
    # Deleted confirms removal.
    deleted: bool = False


setattr(DeletedInboxLabel, '__module__', 'dex_connectors.resend.models')


# DeleteInboxThreadInput identifies a thread to move to trash.
@dataclass(frozen=True, slots=True)
class DeleteInboxThreadInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # ThreadID is the thread ID.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})


setattr(DeleteInboxThreadInput, '__module__', 'dex_connectors.resend.models')


# DeletedInboxThread confirms a move to trash.
@dataclass(frozen=True, slots=True)
class DeletedInboxThread:
    # ID is the thread ID.
    id: str = ''
    # Deleted is true when this call moved the thread.
    deleted: bool = False


setattr(DeletedInboxThread, '__module__', 'dex_connectors.resend.models')


# DeleteInboxDraftInput identifies a draft to discard.
@dataclass(frozen=True, slots=True)
class DeleteInboxDraftInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # DraftID is the draft ID.
    draft_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'draftId'})


setattr(DeleteInboxDraftInput, '__module__', 'dex_connectors.resend.models')


# DeletedInboxDraft confirms draft removal.
@dataclass(frozen=True, slots=True)
class DeletedInboxDraft:
    # ID is the removed draft ID.
    id: str = ''
    # Deleted confirms removal.
    deleted: bool = False


setattr(DeletedInboxDraft, '__module__', 'dex_connectors.resend.models')


# StopAutomationInput selects an automation to disable.
@dataclass(frozen=True, slots=True)
class StopAutomationInput:
    # ID is the automation ID.
    id: str = ''


setattr(StopAutomationInput, '__module__', 'dex_connectors.resend.models')


# AutomationStatus reports the state after stopping.
@dataclass(frozen=True, slots=True)
class AutomationStatus:
    # ID is the automation ID.
    id: str = ''
    # Status is the resulting disabled state.
    status: str = ''


setattr(AutomationStatus, '__module__', 'dex_connectors.resend.models')


# PublishTemplateInput selects a draft for publication.
@dataclass(frozen=True, slots=True)
class PublishTemplateInput:
    # ID is the template ID or alias.
    id: str = ''


setattr(PublishTemplateInput, '__module__', 'dex_connectors.resend.models')


# TemplateReference identifies a created or changed template.
@dataclass(frozen=True, slots=True)
class TemplateReference:
    # ID is the stable provider template ID.
    id: str = ''


setattr(TemplateReference, '__module__', 'dex_connectors.resend.models')


# CancelBroadcastInput selects a scheduled or queued broadcast.
@dataclass(frozen=True, slots=True)
class CancelBroadcastInput:
    # ID is the broadcast ID.
    id: str = ''


setattr(CancelBroadcastInput, '__module__', 'dex_connectors.resend.models')


# BroadcastReference identifies a changed broadcast.
@dataclass(frozen=True, slots=True)
class BroadcastReference:
    # ID is the stable provider broadcast ID.
    id: str = ''


setattr(BroadcastReference, '__module__', 'dex_connectors.resend.models')


# VerifyDomainInput selects a domain for DNS verification.
@dataclass(frozen=True, slots=True)
class VerifyDomainInput:
    # ID is the domain ID from Resend's Domains page.
    id: str = ''


setattr(VerifyDomainInput, '__module__', 'dex_connectors.resend.models')


# DomainReference identifies a newly created domain.
@dataclass(frozen=True, slots=True)
class DomainReference:
    # ID is the stable Resend domain ID.
    id: str = ''


setattr(DomainReference, '__module__', 'dex_connectors.resend.models')


# CancelScheduledEmailInput selects one scheduled email.
@dataclass(frozen=True, slots=True)
class CancelScheduledEmailInput:
    # ID is the scheduled email ID.
    id: str = ''


setattr(CancelScheduledEmailInput, '__module__', 'dex_connectors.resend.models')


# EmailReference identifies a changed scheduled email.
@dataclass(frozen=True, slots=True)
class EmailReference:
    # ID is the changed scheduled email's identifier.
    id: str = ''


setattr(EmailReference, '__module__', 'dex_connectors.resend.models')


# VerifyDomainClaimInput selects a claim for asynchronous DNS verification.
@dataclass(frozen=True, slots=True)
class VerifyDomainClaimInput:
    # DomainID is the placeholder domain ID.
    domain_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'domainId'})


setattr(VerifyDomainClaimInput, '__module__', 'dex_connectors.resend.models')


# ContactSegmentInput identifies a contact and segment membership.
@dataclass(frozen=True, slots=True)
class ContactSegmentInput:
    # ContactID is the contact ID or email address.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # SegmentID is the segment ID.
    segment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'segmentId'})


setattr(ContactSegmentInput, '__module__', 'dex_connectors.resend.models')


# ContactSegmentReference identifies an added segment membership.
@dataclass(frozen=True, slots=True)
class ContactSegmentReference:
    # ContactID is the provider contact ID.
    contact_id: str = ''
    # SegmentID is the provider segment ID.
    segment_id: str = ''


setattr(ContactSegmentReference, '__module__', 'dex_connectors.resend.models')


# RemovedContactSegment records a removed segment membership.
@dataclass(frozen=True, slots=True)
class RemovedContactSegment:
    # ContactID is the provider contact ID.
    contact_id: str = ''
    # SegmentID is the provider segment ID.
    segment_id: str = ''
    # Deleted confirms that removal succeeded.
    deleted: bool = False


setattr(RemovedContactSegment, '__module__', 'dex_connectors.resend.models')


# UpdateContactInput replaces a contact's name and global subscription state.
@dataclass(frozen=True, slots=True)
class UpdateContactInput:
    # IDOrEmail is the contact ID or email address.
    id_or_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'idOrEmail'})
    # FirstName is the contact's given name; blank clears it.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the contact's family name; blank clears it.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # Unsubscribed is the desired global subscription state.
    unsubscribed: bool = False


setattr(UpdateContactInput, '__module__', 'dex_connectors.resend.models')


# ContactReference identifies a changed contact.
@dataclass(frozen=True, slots=True)
class ContactReference:
    # ID is the changed contact's stable identifier.
    id: str = ''


setattr(ContactReference, '__module__', 'dex_connectors.resend.models')


# UpdateDomainInput sets selected absolute domain settings; nil fields are omitted.
@dataclass(frozen=True, slots=True)
class UpdateDomainInput:
    # ID is the domain ID from Resend's Domains page.
    id: str = ''
    # OpenTracking sets whether email opens are tracked.
    open_tracking: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'openTracking', 'dex_json_omit_default': True})
    # ClickTracking sets whether link clicks are tracked.
    click_tracking: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'clickTracking', 'dex_json_omit_default': True})
    # TrackingSubdomain is the desired DNS label for tracking links.
    tracking_subdomain: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'trackingSubdomain', 'dex_json_omit_default': True})
    # TLS is opportunistic or enforced.
    tls: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Sending is enabled or disabled; nil preserves the current capability.
    sending: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Receiving is enabled or disabled; nil preserves the current capability.
    receiving: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateDomainInput, '__module__', 'dex_connectors.resend.models')


# UpdateSegmentInput renames a segment.
@dataclass(frozen=True, slots=True)
class UpdateSegmentInput:
    # ID is the segment ID.
    id: str = ''
    # Name is the replacement segment name.
    name: str = ''


setattr(UpdateSegmentInput, '__module__', 'dex_connectors.resend.models')


# SegmentReference identifies a created or updated segment.
@dataclass(frozen=True, slots=True)
class SegmentReference:
    # ID is the stable provider segment ID.
    id: str = ''


setattr(SegmentReference, '__module__', 'dex_connectors.resend.models')


# UpdateTopicInput changes selected absolute topic fields.
@dataclass(frozen=True, slots=True)
class UpdateTopicInput:
    # ID is the topic ID.
    id: str = ''
    # Name changes the topic name when non-nil.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Description changes the description when non-nil; blank clears it.
    description: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Visibility changes public or private visibility when non-nil.
    visibility: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateTopicInput, '__module__', 'dex_connectors.resend.models')


# TopicReference identifies a created or updated topic.
@dataclass(frozen=True, slots=True)
class TopicReference:
    # ID is the stable provider topic ID.
    id: str = ''


setattr(TopicReference, '__module__', 'dex_connectors.resend.models')


# UpdateInboxLabelInput replaces selected absolute label fields.
@dataclass(frozen=True, slots=True)
class UpdateInboxLabelInput:
    # InboxID is the inbox ID or email address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # LabelID is the label ID.
    label_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'labelId'})
    # Name replaces the label name when non-nil.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Color replaces the #RRGGBB color when non-nil.
    color: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateInboxLabelInput, '__module__', 'dex_connectors.resend.models')


# InboxLabelReference identifies a created or changed label.
@dataclass(frozen=True, slots=True)
class InboxLabelReference:
    # ID is the provider label ID.
    id: str = ''


setattr(InboxLabelReference, '__module__', 'dex_connectors.resend.models')


# UpdateInboxInput replaces selected absolute inbox names.
@dataclass(frozen=True, slots=True)
class UpdateInboxInput:
    # ID is the inbox ID or email address.
    id: str = ''
    # Name replaces the internal name when non-nil.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # FromName replaces the recipient-visible name; blank clears it.
    from_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'fromName', 'dex_json_omit_default': True})


setattr(UpdateInboxInput, '__module__', 'dex_connectors.resend.models')


# InboxReference identifies a created or changed inbox.
@dataclass(frozen=True, slots=True)
class InboxReference:
    # ID is the provider inbox ID.
    id: str = ''


setattr(InboxReference, '__module__', 'dex_connectors.resend.models')


# UpdateInboxThreadInput replaces read state or folder.
@dataclass(frozen=True, slots=True)
class UpdateInboxThreadInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # ThreadID is the thread ID.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})
    # Read marks all emails read or unread when supplied.
    read: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Folder moves the thread to inbox, archive, spam, or trash.
    folder: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateInboxThreadInput, '__module__', 'dex_connectors.resend.models')


# ChangeInboxThreadLabelsInput supplies a thread and label IDs.
@dataclass(frozen=True, slots=True)
class ChangeInboxThreadLabelsInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # ThreadID is the thread ID.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})
    # Labels are provider label IDs; an empty set is allowed only for replacement.
    labels: tuple[str, ...] | None = None

    def __post_init__(self) -> None:
        if self.labels is not None:
            object.__setattr__(self, 'labels', _replace_nil_slices(self.labels, 1))


ChangeInboxThreadLabelsInput.__annotations__['labels'] = tuple[str, ...] | None
ChangeInboxThreadLabelsInput.__dataclass_fields__['labels'].type = tuple[str, ...] | None
setattr(ChangeInboxThreadLabelsInput, '__module__', 'dex_connectors.resend.models')


# InboxThreadLabelList contains labels after a change.
@dataclass(frozen=True, slots=True)
class InboxThreadLabelList:
    # Data contains label metadata.
    data: tuple[InboxLabel, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


InboxThreadLabelList.__annotations__['data'] = tuple[InboxLabel, ...] | None
InboxThreadLabelList.__dataclass_fields__['data'].type = tuple[InboxLabel, ...] | None
setattr(InboxThreadLabelList, '__module__', 'dex_connectors.resend.models')


# RemoveInboxThreadLabelInput identifies one label to remove.
@dataclass(frozen=True, slots=True)
class RemoveInboxThreadLabelInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # ThreadID is the thread ID.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})
    # LabelID is the provider label ID.
    label_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'labelId'})


setattr(RemoveInboxThreadLabelInput, '__module__', 'dex_connectors.resend.models')


# UpdateInboxAgentInput replaces selected agent settings.
@dataclass(frozen=True, slots=True)
class UpdateInboxAgentInput:
    # InboxID is the inbox ID or email address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # Instructions replaces the agent instructions when non-nil; do not include secrets.
    instructions: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # ClearInstructions removes existing instructions.
    clear_instructions: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'clearInstructions', 'dex_json_omit_default': True})
    # Tone replaces the agent's writing tone when non-nil.
    tone: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # ClearTone removes an existing tone.
    clear_tone: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'clearTone', 'dex_json_omit_default': True})
    # Actions replaces the enabled action set when non-nil; empty disables all.
    actions: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateInboxAgentInput, '__module__', 'dex_connectors.resend.models')


# InboxAgentReference identifies changed agent settings.
@dataclass(frozen=True, slots=True)
class InboxAgentReference:
    # ID is the provider agent ID.
    id: str = ''


setattr(InboxAgentReference, '__module__', 'dex_connectors.resend.models')


# UpdateBroadcastInput sets selected absolute draft fields.
@dataclass(frozen=True, slots=True)
class UpdateBroadcastInput:
    # ID is the draft broadcast ID.
    id: str = ''
    # Name replaces the draft name when non-nil.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # SegmentID replaces the target segment when non-nil.
    segment_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'segmentId', 'dex_json_omit_default': True})
    # From replaces the verified sender when non-nil.
    from_: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'from', 'dex_json_omit_default': True})
    # Subject replaces the subject when non-nil.
    subject: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # ReplyTo replaces reply addresses when non-nil; an empty slice clears them.
    reply_to: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'replyTo', 'dex_json_omit_default': True})
    # PreviewText replaces preview text when non-nil; blank clears it.
    preview_text: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'previewText', 'dex_json_omit_default': True})
    # HTML replaces the HTML body when non-nil; blank clears it.
    html: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Text replaces the plain-text body when non-nil; blank clears it.
    text: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # TopicID replaces the topic scope when non-nil; blank clears it.
    topic_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'topicId', 'dex_json_omit_default': True})


setattr(UpdateBroadcastInput, '__module__', 'dex_connectors.resend.models')


# UpdateWebhookInput replaces selected absolute webhook fields.
@dataclass(frozen=True, slots=True)
class UpdateWebhookInput:
    # ID is the webhook ID.
    id: str = ''
    # Endpoint replaces the receiver URL when non-nil.
    endpoint: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Events replaces subscriptions when non-nil.
    events: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Status is enabled or disabled when non-nil.
    status: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateWebhookInput, '__module__', 'dex_connectors.resend.models')


# WebhookReference identifies a created or changed webhook.
@dataclass(frozen=True, slots=True)
class WebhookReference:
    # ID is the provider webhook ID.
    id: str = ''


setattr(WebhookReference, '__module__', 'dex_connectors.resend.models')


# UpdateInboxDraftInput replaces selected absolute draft fields.
@dataclass(frozen=True, slots=True)
class UpdateInboxDraftInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # DraftID is the draft ID.
    draft_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'draftId'})
    # To replaces recipients when non-nil; empty clears them.
    to: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Cc replaces CC recipients when non-nil.
    cc: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Bcc replaces BCC recipients when non-nil.
    bcc: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Subject replaces the subject when non-nil.
    subject: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Text replaces the plain-text body when non-nil.
    text: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Html replaces the HTML body when non-nil.
    html: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateInboxDraftInput, '__module__', 'dex_connectors.resend.models')


# InboxDraftReference identifies a created or updated draft.
@dataclass(frozen=True, slots=True)
class InboxDraftReference:
    # ID is the provider draft ID.
    id: str = ''


setattr(InboxDraftReference, '__module__', 'dex_connectors.resend.models')


# UpdateEventInput replaces an event type's payload schema.
@dataclass(frozen=True, slots=True)
class UpdateEventInput:
    # Identifier is the event ID or name.
    identifier: str = ''
    # Schema replaces the flat field map when non-nil.
    schema: dict[str, str] | None = None
    # ClearSchema removes the provider schema instead of replacing it.
    clear_schema: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'clearSchema', 'dex_json_omit_default': True})


setattr(UpdateEventInput, '__module__', 'dex_connectors.resend.models')


# EventReference identifies a created or changed event type.
@dataclass(frozen=True, slots=True)
class EventReference:
    # ID is the provider event ID.
    id: str = ''


setattr(EventReference, '__module__', 'dex_connectors.resend.models')


# UpdateScheduledEmailInput replaces one email's delivery time.
@dataclass(frozen=True, slots=True)
class UpdateScheduledEmailInput:
    # ID is the scheduled email ID.
    id: str = ''
    # ScheduledAt is an RFC 3339 timestamp in the future.
    scheduled_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'scheduledAt'})


setattr(UpdateScheduledEmailInput, '__module__', 'dex_connectors.resend.models')


# UpdateContactPropertyInput replaces a property's fallback value.
@dataclass(frozen=True, slots=True)
class UpdateContactPropertyInput:
    # ID is the property ID.
    id: str = ''
    # FallbackValue is a string or number matching the property's type.
    fallback_value: Any = _dataclass_field(default=None, metadata={'dex_json_name': 'fallbackValue'})


setattr(UpdateContactPropertyInput, '__module__', 'dex_connectors.resend.models')


# ContactPropertyReference identifies a created or updated property.
@dataclass(frozen=True, slots=True)
class ContactPropertyReference:
    # ID is the stable provider property ID.
    id: str = ''


setattr(ContactPropertyReference, '__module__', 'dex_connectors.resend.models')


# ContactTopicSubscription describes a contact's topic choice.
@dataclass(frozen=True, slots=True)
class ContactTopicSubscription:
    # ID is the topic ID.
    id: str = ''
    # Subscription is opt_in or opt_out.
    subscription: str = ''


setattr(ContactTopicSubscription, '__module__', 'dex_connectors.resend.models')


# UpdateContactTopicsInput sets absolute topic subscriptions for a contact.
@dataclass(frozen=True, slots=True)
class UpdateContactTopicsInput:
    # ContactID is the contact ID or email address.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Topics contains topic IDs and opt_in or opt_out subscription choices.
    topics: tuple[ContactTopicSubscription, ...] | None = None

    def __post_init__(self) -> None:
        if self.topics is not None:
            object.__setattr__(self, 'topics', _replace_nil_slices(self.topics, 1))


UpdateContactTopicsInput.__annotations__['topics'] = tuple[ContactTopicSubscription, ...] | None
UpdateContactTopicsInput.__dataclass_fields__['topics'].type = tuple[ContactTopicSubscription, ...] | None
setattr(UpdateContactTopicsInput, '__module__', 'dex_connectors.resend.models')


# UpdatedContactTopics confirms a contact's topic subscriptions.
@dataclass(frozen=True, slots=True)
class UpdatedContactTopics:
    # ContactID is the provider contact ID.
    contact_id: str = ''
    # Topics contains confirmed topic subscriptions.
    topics: tuple[ContactTopicSubscription, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'topics', _replace_nil_slices(self.topics, 1))


UpdatedContactTopics.__annotations__['topics'] = tuple[ContactTopicSubscription, ...] | None
UpdatedContactTopics.__dataclass_fields__['topics'].type = tuple[ContactTopicSubscription, ...] | None
setattr(UpdatedContactTopics, '__module__', 'dex_connectors.resend.models')


# SendBatchEmailsInput contains up to 100 emails to send together.
@dataclass(frozen=True, slots=True)
class SendBatchEmailsInput:
    # Emails are the keyed batch messages, in response order.
    emails: tuple[_PublicSendEmailInput, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'emails', _replace_nil_slices(self.emails, 1))


SendBatchEmailsInput.__annotations__['emails'] = tuple[_PublicSendEmailInput, ...] | None
SendBatchEmailsInput.__dataclass_fields__['emails'].type = tuple[_PublicSendEmailInput, ...] | None
setattr(SendBatchEmailsInput, '__module__', 'dex_connectors.resend.models')


# SentEmailPage contains the provider IDs for one accepted batch.
@dataclass(frozen=True, slots=True)
class SentEmailPage:
    # Data contains one ID for every input email in the same order.
    data: tuple[SentEmail, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


SentEmailPage.__annotations__['data'] = tuple[SentEmail, ...] | None
SentEmailPage.__dataclass_fields__['data'].type = tuple[SentEmail, ...] | None
setattr(SentEmailPage, '__module__', 'dex_connectors.resend.models')


# TemplateVariable declares one reusable template value.
@dataclass(frozen=True, slots=True)
class TemplateVariable:
    # Key is the placeholder name.
    key: str = ''
    # Type is string, number, boolean, object, or list.
    type: str = ''
    # FallbackValue is optional JSON used when a send omits this variable.
    fallback_value: Any = _dataclass_field(default=_ABSENT_JSON, metadata={'dex_json_omit_default': True})


setattr(TemplateVariable, '__module__', 'dex_connectors.resend.models')


# UpdateTemplateInput replaces selected absolute template fields.
@dataclass(frozen=True, slots=True)
class UpdateTemplateInput:
    # ID is the template ID or alias.
    id: str = ''
    # Name replaces the template name when non-nil.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Alias replaces the lookup alias when non-nil.
    alias: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # From replaces the verified sender when non-nil.
    from_: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'from', 'dex_json_omit_default': True})
    # Subject replaces the subject when non-nil.
    subject: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # ReplyTo replaces reply addresses when non-nil.
    reply_to: tuple[str, ...] | None = _dataclass_field(default=None, metadata={'dex_json_name': 'replyTo', 'dex_json_omit_default': True})
    # HTML replaces the HTML body when non-nil.
    html: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Text replaces the plain-text body when non-nil.
    text: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Variables replaces all placeholders when non-nil.
    variables: tuple[TemplateVariable, ...] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateTemplateInput, '__module__', 'dex_connectors.resend.models')


# AutomationStep defines a provider automation graph node.
@dataclass(frozen=True, slots=True)
class AutomationStep:
    # Key uniquely identifies the node within its graph.
    key: str = ''
    # Type is trigger, send_email, delay, wait_for_event, condition, contact_update, contact_delete, or add_to_segment.
    type: str = ''
    # Config is the provider-defined JSON for the selected type; do not include secrets.
    config: Any = _dataclass_field(default=_ABSENT_JSON, metadata={'dex_json_omit_default': True})


setattr(AutomationStep, '__module__', 'dex_connectors.resend.models')


# AutomationConnection links two graph nodes.
@dataclass(frozen=True, slots=True)
class AutomationConnection:
    # From is the source step key.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # To is the destination step key.
    to: str = ''
    # Type is default, condition_met, condition_not_met, timeout, or event_received.
    type: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(AutomationConnection, '__module__', 'dex_connectors.resend.models')


# UpdateAutomationInput replaces selected absolute automation fields.
@dataclass(frozen=True, slots=True)
class UpdateAutomationInput:
    # ID is the automation ID.
    id: str = ''
    # Name replaces the name when non-nil.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Status replaces enabled or disabled state when non-nil.
    status: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Steps replaces the graph nodes together with Connections.
    steps: tuple[AutomationStep, ...] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Connections replaces graph edges together with Steps.
    connections: tuple[AutomationConnection, ...] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateAutomationInput, '__module__', 'dex_connectors.resend.models')


# AutomationReference identifies a created or changed automation.
@dataclass(frozen=True, slots=True)
class AutomationReference:
    # ID is the provider automation ID.
    id: str = ''


setattr(AutomationReference, '__module__', 'dex_connectors.resend.models')


# BatchRemoveSuppressionsInput removes suppressions by email or ID.
@dataclass(frozen=True, slots=True)
class BatchRemoveSuppressionsInput:
    # Emails contains 1 through 100 addresses when IDs is empty.
    emails: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # IDs contains 1 through 100 suppression IDs when Emails is empty.
    ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(BatchRemoveSuppressionsInput, '__module__', 'dex_connectors.resend.models')


# RemovedSuppressionBatch contains removed suppression IDs.
@dataclass(frozen=True, slots=True)
class RemovedSuppressionBatch:
    # Data contains removal acknowledgements.
    data: tuple[DeletedSuppression, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


RemovedSuppressionBatch.__annotations__['data'] = tuple[DeletedSuppression, ...] | None
RemovedSuppressionBatch.__dataclass_fields__['data'].type = tuple[DeletedSuppression, ...] | None
setattr(RemovedSuppressionBatch, '__module__', 'dex_connectors.resend.models')


# ReplyInboxThreadEmailInput sends a keyed reply without a stored draft.
@dataclass(frozen=True, slots=True)
class ReplyInboxThreadEmailInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # ThreadID is the thread ID.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})
    # EmailID is the email ID.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})
    # Html is the HTML body; supply Html or Text.
    html: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Text is the plain-text body; supply Html or Text.
    text: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Subject overrides the default reply subject.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ReplyAll copies all eligible original recipients.
    reply_all: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'replyAll', 'dex_json_omit_default': True})
    # Cc adds CC recipients.
    cc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Bcc adds BCC recipients.
    bcc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(ReplyInboxThreadEmailInput, '__module__', 'dex_connectors.resend.models')


# SentInboxThreadEmail identifies a keyed sent message.
@dataclass(frozen=True, slots=True)
class SentInboxThreadEmail:
    # ID is the sent message ID.
    id: str = ''


setattr(SentInboxThreadEmail, '__module__', 'dex_connectors.resend.models')


# ForwardInboxThreadEmailInput sends a keyed forward without a stored draft.
@dataclass(frozen=True, slots=True)
class ForwardInboxThreadEmailInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # ThreadID is the thread ID.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId'})
    # EmailID is the email ID.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})
    # To contains at least one recipient address.
    to: tuple[str, ...] = ()
    # Cc adds CC recipients.
    cc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Bcc adds BCC recipients.
    bcc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Html is an optional HTML note above the forwarded message.
    html: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Text is an optional plain-text note above the forwarded message.
    text: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Subject overrides the default forward subject.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))


ForwardInboxThreadEmailInput.__annotations__['to'] = tuple[str, ...] | None
ForwardInboxThreadEmailInput.__dataclass_fields__['to'].type = tuple[str, ...] | None
setattr(ForwardInboxThreadEmailInput, '__module__', 'dex_connectors.resend.models')


# CreateInboxDraftInput creates an unsent draft.
@dataclass(frozen=True, slots=True)
class CreateInboxDraftInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # To lists recipients.
    to: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Cc lists CC recipients.
    cc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Bcc lists BCC recipients.
    bcc: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Subject is the optional draft subject.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Text is the optional plain-text body.
    text: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Html is the optional HTML body.
    html: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ThreadID identifies the reply thread when paired with ReplyToEmailID.
    thread_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'threadId', 'dex_json_omit_default': True})
    # ReplyToEmailID identifies the replied-to email when paired with ThreadID.
    reply_to_email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'replyToEmailId', 'dex_json_omit_default': True})


setattr(CreateInboxDraftInput, '__module__', 'dex_connectors.resend.models')


# SendInboxDraftInput identifies an unsent draft to send.
@dataclass(frozen=True, slots=True)
class SendInboxDraftInput:
    # InboxID is the inbox ID or address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # DraftID is the draft ID.
    draft_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'draftId'})


setattr(SendInboxDraftInput, '__module__', 'dex_connectors.resend.models')


# SentInboxDraft identifies the sent email.
@dataclass(frozen=True, slots=True)
class SentInboxDraft:
    # ID is the sent email ID.
    id: str = ''


setattr(SentInboxDraft, '__module__', 'dex_connectors.resend.models')


# DuplicateAutomationInput selects an automation to copy.
@dataclass(frozen=True, slots=True)
class DuplicateAutomationInput:
    # ID is the source automation ID.
    id: str = ''


setattr(DuplicateAutomationInput, '__module__', 'dex_connectors.resend.models')


# DuplicateBroadcastInput selects a broadcast to copy into a new draft.
@dataclass(frozen=True, slots=True)
class DuplicateBroadcastInput:
    # ID is the source broadcast ID.
    id: str = ''


setattr(DuplicateBroadcastInput, '__module__', 'dex_connectors.resend.models')


# DuplicateTemplateInput selects a template to copy.
@dataclass(frozen=True, slots=True)
class DuplicateTemplateInput:
    # ID is the source template ID or alias.
    id: str = ''


setattr(DuplicateTemplateInput, '__module__', 'dex_connectors.resend.models')


# ReplayWebhookEventInput requests another delivery of an existing event.
@dataclass(frozen=True, slots=True)
class ReplayWebhookEventInput:
    # WebhookID is the enabled subscription ID.
    webhook_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'webhookId'})
    # EventID is the event to replay.
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})


setattr(ReplayWebhookEventInput, '__module__', 'dex_connectors.resend.models')


# SendEventInput delivers one automation event for a contact.
@dataclass(frozen=True, slots=True)
class SendEventInput:
    # Event is the registered event name.
    event: str = ''
    # ContactID identifies the contact; use exactly one of ContactID or Email.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId', 'dex_json_omit_default': True})
    # Email identifies the contact; use exactly one of Email or ContactID.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Payload supplies declared event values; do not include secrets.
    payload: dict[str, Any] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(SendEventInput, '__module__', 'dex_connectors.resend.models')


# EventSendReference confirms an accepted event delivery.
@dataclass(frozen=True, slots=True)
class EventSendReference:
    # Event is the delivered event name.
    event: str = ''


setattr(EventSendReference, '__module__', 'dex_connectors.resend.models')


# CreateContactInput creates a global contact under its unique email address.
@dataclass(frozen=True, slots=True)
class CreateContactInput:
    # Email is the contact's unique email address.
    email: str = ''
    # FirstName is the optional given name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the optional family name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # Unsubscribed is the desired global subscription state.
    unsubscribed: bool = False


setattr(CreateContactInput, '__module__', 'dex_connectors.resend.models')


# CreateInboxInput creates a sending and receiving inbox on a verified domain.
@dataclass(frozen=True, slots=True)
class CreateInboxInput:
    # EmailAddress is the inbox address on a verified domain.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})
    # Name is an optional internal name; blank uses the address.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # FromName is the optional recipient-visible sender name.
    from_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromName', 'dex_json_omit_default': True})
    # Forwarding provisions a receiving address without requiring an inbound MX record.
    forwarding: bool = _dataclass_field(default=False, metadata={'dex_json_omit_default': True})


setattr(CreateInboxInput, '__module__', 'dex_connectors.resend.models')


# CreateSuppressionInput blocks delivery to one email address.
@dataclass(frozen=True, slots=True)
class CreateSuppressionInput:
    # Email is the address to suppress.
    email: str = ''


setattr(CreateSuppressionInput, '__module__', 'dex_connectors.resend.models')


# SuppressionReference identifies a created suppression.
@dataclass(frozen=True, slots=True)
class SuppressionReference:
    # ID is the provider suppression ID.
    id: str = ''


setattr(SuppressionReference, '__module__', 'dex_connectors.resend.models')


# BatchAddSuppressionsInput blocks up to 100 addresses.
@dataclass(frozen=True, slots=True)
class BatchAddSuppressionsInput:
    # Emails contains 1 through 100 addresses.
    emails: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'emails', _replace_nil_slices(self.emails, 1))


BatchAddSuppressionsInput.__annotations__['emails'] = tuple[str, ...] | None
BatchAddSuppressionsInput.__dataclass_fields__['emails'].type = tuple[str, ...] | None
setattr(BatchAddSuppressionsInput, '__module__', 'dex_connectors.resend.models')


# SuppressionBatch contains created suppression IDs.
@dataclass(frozen=True, slots=True)
class SuppressionBatch:
    # Data contains created suppression IDs.
    data: tuple[SuppressionReference, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


SuppressionBatch.__annotations__['data'] = tuple[SuppressionReference, ...] | None
SuppressionBatch.__dataclass_fields__['data'].type = tuple[SuppressionReference, ...] | None
setattr(SuppressionBatch, '__module__', 'dex_connectors.resend.models')


# SendBroadcastInput sends or schedules a draft broadcast.
@dataclass(frozen=True, slots=True)
class SendBroadcastInput:
    # ID is the draft broadcast ID.
    id: str = ''
    # ScheduledAt is an optional RFC 3339 delivery time; blank sends now.
    scheduled_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'scheduledAt', 'dex_json_omit_default': True})


setattr(SendBroadcastInput, '__module__', 'dex_connectors.resend.models')


# CreateDomainInput creates one sending domain.
@dataclass(frozen=True, slots=True)
class CreateDomainInput:
    # Name is the DNS domain name to register.
    name: str = ''


setattr(CreateDomainInput, '__module__', 'dex_connectors.resend.models')


# CreateDomainClaimInput begins ownership verification for a domain.
@dataclass(frozen=True, slots=True)
class CreateDomainClaimInput:
    # Name is the DNS domain to claim.
    name: str = ''
    # Region is a Resend sending region; blank uses the provider default.
    region: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # CustomReturnPath is the optional Return-Path subdomain.
    custom_return_path: str = _dataclass_field(default='', metadata={'dex_json_name': 'customReturnPath', 'dex_json_omit_default': True})
    # OpenTracking controls open tracking when non-nil.
    open_tracking: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'openTracking', 'dex_json_omit_default': True})
    # ClickTracking controls click tracking when non-nil.
    click_tracking: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'clickTracking', 'dex_json_omit_default': True})
    # TrackingSubdomain is the optional tracking DNS label.
    tracking_subdomain: str = _dataclass_field(default='', metadata={'dex_json_name': 'trackingSubdomain', 'dex_json_omit_default': True})


setattr(CreateDomainClaimInput, '__module__', 'dex_connectors.resend.models')


# CreateInboxLabelInput creates one named inbox label.
@dataclass(frozen=True, slots=True)
class CreateInboxLabelInput:
    # InboxID is the inbox ID or email address.
    inbox_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'inboxId'})
    # Name is unique within the inbox, ignoring case.
    name: str = ''
    # Color is optional #RRGGBB; blank uses Resend's palette.
    color: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateInboxLabelInput, '__module__', 'dex_connectors.resend.models')


# CreateSegmentInput creates a named contact segment.
@dataclass(frozen=True, slots=True)
class CreateSegmentInput:
    # Name is the segment name.
    name: str = ''


setattr(CreateSegmentInput, '__module__', 'dex_connectors.resend.models')


# CreateTopicInput creates a topic with an immutable default subscription.
@dataclass(frozen=True, slots=True)
class CreateTopicInput:
    # Name is the topic name, up to 50 characters.
    name: str = ''
    # DefaultSubscription is opt_in or opt_out.
    default_subscription: str = _dataclass_field(default='', metadata={'dex_json_name': 'defaultSubscription'})
    # Description is optional text, up to 200 characters.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Visibility is public or private; blank uses Resend's private default.
    visibility: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateTopicInput, '__module__', 'dex_connectors.resend.models')


# CreateContactPropertyInput creates a typed contact property.
@dataclass(frozen=True, slots=True)
class CreateContactPropertyInput:
    # Key is an alphanumeric or underscore identifier, at most 50 characters.
    key: str = ''
    # Type is string or number and is immutable after creation.
    type: str = ''
    # FallbackValue is an optional string or number matching Type.
    fallback_value: Any = _dataclass_field(default=None, metadata={'dex_json_name': 'fallbackValue', 'dex_json_omit_default': True})


setattr(CreateContactPropertyInput, '__module__', 'dex_connectors.resend.models')


# CreateWebhookInput subscribes an HTTPS endpoint to provider events.
@dataclass(frozen=True, slots=True)
class CreateWebhookInput:
    # Endpoint is the publicly reachable HTTPS receiver URL.
    endpoint: str = ''
    # Events contains the event types to deliver.
    events: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'events', _replace_nil_slices(self.events, 1))


CreateWebhookInput.__annotations__['events'] = tuple[str, ...] | None
CreateWebhookInput.__dataclass_fields__['events'].type = tuple[str, ...] | None
setattr(CreateWebhookInput, '__module__', 'dex_connectors.resend.models')


# CreateEventInput declares a reusable automation event type.
@dataclass(frozen=True, slots=True)
class CreateEventInput:
    # Name is the event name and cannot use Resend's reserved prefix.
    name: str = ''
    # Schema maps payload keys to string, number, boolean, or date.
    schema: dict[str, str] | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(CreateEventInput, '__module__', 'dex_connectors.resend.models')


# CreateBroadcastInput creates a draft broadcast; delivery uses SendBroadcast.
@dataclass(frozen=True, slots=True)
class CreateBroadcastInput:
    # Name is the draft name used to confirm an uncertain create.
    name: str = ''
    # SegmentID is the target segment ID.
    segment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'segmentId'})
    # From is a verified sender address.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from'})
    # Subject is the email subject.
    subject: str = ''
    # ReplyTo contains optional reply addresses.
    reply_to: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'replyTo', 'dex_json_omit_default': True})
    # PreviewText is optional message preview text.
    preview_text: str = _dataclass_field(default='', metadata={'dex_json_name': 'previewText', 'dex_json_omit_default': True})
    # HTML is an optional HTML body; at least one body format is required.
    html: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Text is an optional plain-text body; at least one body format is required.
    text: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # TopicID optionally scopes the broadcast to a topic.
    topic_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'topicId', 'dex_json_omit_default': True})


setattr(CreateBroadcastInput, '__module__', 'dex_connectors.resend.models')


# CreateTemplateInput creates an unpublished email template.
@dataclass(frozen=True, slots=True)
class CreateTemplateInput:
    # Name is the template name used to confirm an uncertain create.
    name: str = ''
    # Alias is an optional stable lookup name.
    alias: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # From is an optional verified sender.
    from_: str = _dataclass_field(default='', metadata={'dex_json_name': 'from', 'dex_json_omit_default': True})
    # Subject is an optional subject.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ReplyTo contains optional reply addresses.
    reply_to: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'replyTo', 'dex_json_omit_default': True})
    # HTML is the required HTML body.
    html: str = ''
    # Text is the optional plain-text body.
    text: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Variables declares optional placeholders.
    variables: tuple[TemplateVariable, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(CreateTemplateInput, '__module__', 'dex_connectors.resend.models')


# CreateAutomationInput creates a disabled or enabled automation graph.
@dataclass(frozen=True, slots=True)
class CreateAutomationInput:
    # Name is the automation name.
    name: str = ''
    # Status is enabled or disabled; blank uses the provider's disabled default.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Steps contains 1 through 150 nodes including a trigger.
    steps: tuple[AutomationStep, ...] = ()
    # Connections links the graph nodes and may be empty.
    connections: tuple[AutomationConnection, ...] | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, 'steps', _replace_nil_slices(self.steps, 1))
        if self.connections is not None:
            object.__setattr__(self, 'connections', _replace_nil_slices(self.connections, 1))


CreateAutomationInput.__annotations__['steps'] = tuple[AutomationStep, ...] | None
CreateAutomationInput.__dataclass_fields__['steps'].type = tuple[AutomationStep, ...] | None
CreateAutomationInput.__annotations__['connections'] = tuple[AutomationConnection, ...] | None
CreateAutomationInput.__dataclass_fields__['connections'].type = tuple[AutomationConnection, ...] | None
setattr(CreateAutomationInput, '__module__', 'dex_connectors.resend.models')
