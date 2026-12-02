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


# CreateContactInput supplies a new email-identified contact.
@dataclass(frozen=True, slots=True)
class CreateContactInput:
    # Email is the new contact's plain email address.
    email: str = ''
    # Attributes sets existing uppercase Brevo contact attributes.
    attributes: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(CreateContactInput, '__module__', 'dex_connectors.brevo.models')


# ContactWriteResult confirms a contact create or update without exposing provider data.
@dataclass(frozen=True, slots=True)
class ContactWriteResult:
    # ID is available when Brevo created the contact.
    id: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Email is the submitted contact email.
    email: str = ''
    # Created distinguishes a 201 create from a 204 update.
    created: bool = False


setattr(ContactWriteResult, '__module__', 'dex_connectors.brevo.models')


# ListContactsInput selects a bounded page of contacts.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    # Limit is the number of contacts from 1 to 1000; zero uses 50.
    limit: int = 0
    # Offset is the zero-based starting index.
    offset: int = 0


setattr(ListContactsInput, '__module__', 'dex_connectors.brevo.models')


# ContactIdentity identifies an email or phone-only contact in a list.
@dataclass(frozen=True, slots=True)
class ContactIdentity:
    # ID is Brevo's contact identifier.
    id: int = 0
    # Email is present for email-identified contacts.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ContactIdentity, '__module__', 'dex_connectors.brevo.models')


# ContactsList contains minimal contact identities and the account's total count.
@dataclass(frozen=True, slots=True)
class ContactsList:
    # Contacts is the current page without attributes or statistics.
    contacts: tuple[ContactIdentity, ...] = ()
    # Count is Brevo's total matching contact count.
    count: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contacts', _replace_nil_slices(self.contacts, 1))


ContactsList.__annotations__['contacts'] = tuple[ContactIdentity, ...] | None
ContactsList.__dataclass_fields__['contacts'].type = tuple[ContactIdentity, ...] | None
setattr(ContactsList, '__module__', 'dex_connectors.brevo.models')


# UpdateContactInput sets absolute existing contact attributes by email.
@dataclass(frozen=True, slots=True)
class UpdateContactInput:
    # Email identifies the contact.
    email: str = ''
    # Attributes maps uppercase Brevo names to absolute string values.
    attributes: dict[str, str] | None = None


setattr(UpdateContactInput, '__module__', 'dex_connectors.brevo.models')


# ContactChangeResult identifies the updated or deleted contact.
@dataclass(frozen=True, slots=True)
class ContactChangeResult:
    # Email is the submitted address.
    email: str = ''


setattr(ContactChangeResult, '__module__', 'dex_connectors.brevo.models')


# DeleteContactInput identifies a contact to delete by email.
@dataclass(frozen=True, slots=True)
class DeleteContactInput:
    # Email identifies the contact.
    email: str = ''


setattr(DeleteContactInput, '__module__', 'dex_connectors.brevo.models')


# ListAttributesInput requests the account's contact attribute definitions.
@dataclass(frozen=True, slots=True)
class ListAttributesInput:
    pass


setattr(ListAttributesInput, '__module__', 'dex_connectors.brevo.models')


# AttributeIdentity describes a contact attribute without its values.
@dataclass(frozen=True, slots=True)
class AttributeIdentity:
    # Name is the Brevo attribute name.
    name: str = ''
    # Category identifies the attribute group.
    category: str = ''
    # Type identifies the attribute value type.
    type: str = ''


setattr(AttributeIdentity, '__module__', 'dex_connectors.brevo.models')


# AttributesList contains the account's attribute definitions.
@dataclass(frozen=True, slots=True)
class AttributesList:
    # Attributes contains names, categories, and types only.
    attributes: tuple[AttributeIdentity, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'attributes', _replace_nil_slices(self.attributes, 1))


AttributesList.__annotations__['attributes'] = tuple[AttributeIdentity, ...] | None
AttributesList.__dataclass_fields__['attributes'].type = tuple[AttributeIdentity, ...] | None
setattr(AttributesList, '__module__', 'dex_connectors.brevo.models')


# AttributeEnumerationValue defines one category attribute choice.
@dataclass(frozen=True, slots=True)
class AttributeEnumerationValue:
    # Value is Brevo's numeric category option value.
    value: int = 0
    # Label is the visible option label, up to 200 characters.
    label: str = ''


setattr(AttributeEnumerationValue, '__module__', 'dex_connectors.brevo.models')


# CreateAttributeInput defines a contact attribute.
@dataclass(frozen=True, slots=True)
class CreateAttributeInput:
    # Category is normal, transactional, category, calculated, or global.
    category: str = ''
    # Name is an uppercase contact attribute name.
    name: str = ''
    # Type is required for normal, transactional, and category attributes.
    type: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Value is required for calculated and global attributes.
    value: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Options holds normal multiple-choice values, each up to 200 characters.
    options: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Enumeration holds category choices.
    enumeration: tuple[AttributeEnumerationValue, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(CreateAttributeInput, '__module__', 'dex_connectors.brevo.models')


# AttributeChangeResult identifies the affected contact attribute.
@dataclass(frozen=True, slots=True)
class AttributeChangeResult:
    # Category is Brevo's attribute category.
    category: str = ''
    # Name is the attribute name.
    name: str = ''


setattr(AttributeChangeResult, '__module__', 'dex_connectors.brevo.models')


# UpdateAttributeInput replaces options or a calculated value.
@dataclass(frozen=True, slots=True)
class UpdateAttributeInput:
    # Category is normal, category, calculated, or global.
    category: str = ''
    # Name is an uppercase contact attribute name.
    name: str = ''
    # Options is the complete desired normal multiple-choice option set.
    options: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Enumeration is the complete desired category option set.
    enumeration: tuple[AttributeEnumerationValue, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Value replaces the calculated or global formula.
    value: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(UpdateAttributeInput, '__module__', 'dex_connectors.brevo.models')


# DeleteAttributeInput identifies an attribute by category and name.
@dataclass(frozen=True, slots=True)
class DeleteAttributeInput:
    # Category is normal, transactional, category, calculated, or global.
    category: str = ''
    # Name is an uppercase contact attribute name.
    name: str = ''


setattr(DeleteAttributeInput, '__module__', 'dex_connectors.brevo.models')


# ListSendersInput requests configured email senders.
@dataclass(frozen=True, slots=True)
class ListSendersInput:
    pass


setattr(ListSendersInput, '__module__', 'dex_connectors.brevo.models')


# SenderIdentity describes a configured sender without domain secrets.
@dataclass(frozen=True, slots=True)
class SenderIdentity:
    # ID is the Brevo sender identifier.
    id: int = 0
    # Name is the sender display name.
    name: str = ''
    # Email is the sender address.
    email: str = ''
    # Active indicates whether the sender is available for use.
    active: bool = False


setattr(SenderIdentity, '__module__', 'dex_connectors.brevo.models')


# SendersList contains configured sender identities.
@dataclass(frozen=True, slots=True)
class SendersList:
    # Senders is the current account sender collection.
    senders: tuple[SenderIdentity, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'senders', _replace_nil_slices(self.senders, 1))


SendersList.__annotations__['senders'] = tuple[SenderIdentity, ...] | None
SendersList.__dataclass_fields__['senders'].type = tuple[SenderIdentity, ...] | None
setattr(SendersList, '__module__', 'dex_connectors.brevo.models')


# CreateSenderInput supplies a sender address and display name.
@dataclass(frozen=True, slots=True)
class CreateSenderInput:
    # Email is an address the owner can verify through Brevo.
    email: str = ''
    # Name appears as the sender display name.
    name: str = ''


setattr(CreateSenderInput, '__module__', 'dex_connectors.brevo.models')


# SenderChangeResult identifies the created, updated, or deleted sender.
@dataclass(frozen=True, slots=True)
class SenderChangeResult:
    # ID is Brevo's numeric sender ID.
    id: int = 0


setattr(SenderChangeResult, '__module__', 'dex_connectors.brevo.models')


# UpdateSenderInput sets a sender's absolute display name.
@dataclass(frozen=True, slots=True)
class UpdateSenderInput:
    # ID is Brevo's numeric sender ID.
    id: int = 0
    # Name replaces the current sender display name.
    name: str = ''


setattr(UpdateSenderInput, '__module__', 'dex_connectors.brevo.models')


# DeleteSenderInput identifies the sender to delete.
@dataclass(frozen=True, slots=True)
class DeleteSenderInput:
    # ID is Brevo's numeric sender ID.
    id: int = 0


setattr(DeleteSenderInput, '__module__', 'dex_connectors.brevo.models')


# SendEmailInput supplies one recipient and inline transactional content.
@dataclass(frozen=True, slots=True)
class SendEmailInput:
    # SenderEmail is a verified Brevo sender address.
    sender_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'senderEmail'})
    # SenderName is the sender's visible display name.
    sender_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'senderName'})
    # ToEmail is the recipient address.
    to_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'toEmail'})
    # Subject is the email subject line.
    subject: str = ''
    # TextContent is the optional plain text body.
    text_content: str = _dataclass_field(default='', metadata={'dex_json_name': 'textContent', 'dex_json_omit_default': True})
    # HTMLContent is the optional HTML body.
    html_content: str = _dataclass_field(default='', metadata={'dex_json_name': 'htmlContent', 'dex_json_omit_default': True})


setattr(SendEmailInput, '__module__', 'dex_connectors.brevo.models')


# EmailSendResult contains Brevo's non-secret message identifier.
@dataclass(frozen=True, slots=True)
class EmailSendResult:
    # MessageID identifies the accepted transactional email.
    message_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'messageId'})


setattr(EmailSendResult, '__module__', 'dex_connectors.brevo.models')


# SendTemplateEmailInput identifies a Brevo template and recipient.
@dataclass(frozen=True, slots=True)
class SendTemplateEmailInput:
    # TemplateID is the numeric ID of an active transactional template.
    template_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'templateId'})
    # ToEmail is the recipient address.
    to_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'toEmail'})
    # Params supplies template variables without logging their values.
    params: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(SendTemplateEmailInput, '__module__', 'dex_connectors.brevo.models')


# CreateOrUpdateContactInput supplies an email and absolute attribute values.
@dataclass(frozen=True, slots=True)
class CreateOrUpdateContactInput:
    # Email identifies the contact and must be a plain email address.
    email: str = ''
    # Attributes sets existing Brevo contact attributes by their uppercase names.
    attributes: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(CreateOrUpdateContactInput, '__module__', 'dex_connectors.brevo.models')


# GetContactInput identifies a contact by email.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    # Email is a plain email address.
    email: str = ''


setattr(GetContactInput, '__module__', 'dex_connectors.brevo.models')


# Contact contains the minimal non-secret contact identity returned by Brevo.
@dataclass(frozen=True, slots=True)
class Contact:
    # ID is Brevo's contact identifier.
    id: int = 0
    # Email is the contact email.
    email: str = ''


setattr(Contact, '__module__', 'dex_connectors.brevo.models')
