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


# GetContactInput identifies one Keap CRM contact.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    # ContactID is the exact Keap contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(GetContactInput, '__module__', 'dex_connectors.keap.models')


# ContactProfile contains the selected contact's ID and optional names.
@dataclass(frozen=True, slots=True)
class ContactProfile:
    # ID is the Keap contact ID.
    id: str = ''
    # GivenName is the contact's first name when available.
    given_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'givenName'})
    # FamilyName is the contact's surname when available.
    family_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'familyName'})


setattr(ContactProfile, '__module__', 'dex_connectors.keap.models')


# ListContactsInput selects a bounded page of CRM contacts.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    # PageSize is the maximum contacts to return; zero uses 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is the opaque token returned by a prior page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListContactsInput, '__module__', 'dex_connectors.keap.models')


# ContactsPage contains contact identities and a possible continuation token.
@dataclass(frozen=True, slots=True)
class ContactsPage:
    # Contacts are the returned contact identities and names.
    contacts: tuple[ContactProfile, ...] = ()
    # NextPageToken selects the following page, when present.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contacts', _replace_nil_slices(self.contacts, 1))


ContactsPage.__annotations__['contacts'] = tuple[ContactProfile, ...] | None
ContactsPage.__dataclass_fields__['contacts'].type = tuple[ContactProfile, ...] | None
setattr(ContactsPage, '__module__', 'dex_connectors.keap.models')


# UpsertContactInput supplies the email identity and names to replace.
@dataclass(frozen=True, slots=True)
class UpsertContactInput:
    # Email is the non-secret contact email used for Keap duplicate matching.
    email: str = ''
    # GivenName is the contact's replacement first name.
    given_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'givenName'})
    # FamilyName is the contact's replacement surname.
    family_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'familyName'})


setattr(UpsertContactInput, '__module__', 'dex_connectors.keap.models')


# ContactDeletion confirms a contact deletion.
@dataclass(frozen=True, slots=True)
class ContactDeletion:
    # ContactID is the deleted provider contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Deleted reports Keap's acceptance of the deletion.
    deleted: bool = False


setattr(ContactDeletion, '__module__', 'dex_connectors.keap.models')


# CompanyIDInput selects a company by its Keap ID.
@dataclass(frozen=True, slots=True)
class CompanyIDInput:
    # CompanyID is the company ID shown in Keap CRM.
    company_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'companyId'})


setattr(CompanyIDInput, '__module__', 'dex_connectors.keap.models')


# CompanyProfile contains the identity and display name of a company.
@dataclass(frozen=True, slots=True)
class CompanyProfile:
    # ID is Keap's stable company ID.
    id: str = ''
    # Name is the company's display name.
    name: str = ''


setattr(CompanyProfile, '__module__', 'dex_connectors.keap.models')


# ListCompaniesInput selects a bounded page of companies.
@dataclass(frozen=True, slots=True)
class ListCompaniesInput:
    # PageSize is the maximum number of companies; zero uses 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is the opaque token from the preceding page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListCompaniesInput, '__module__', 'dex_connectors.keap.models')


# CompaniesPage contains a page of companies and its continuation token.
@dataclass(frozen=True, slots=True)
class CompaniesPage:
    # Companies are the returned company identities and names.
    companies: tuple[CompanyProfile, ...] = ()
    # NextPageToken selects the following page, when present.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'companies', _replace_nil_slices(self.companies, 1))


CompaniesPage.__annotations__['companies'] = tuple[CompanyProfile, ...] | None
CompaniesPage.__dataclass_fields__['companies'].type = tuple[CompanyProfile, ...] | None
setattr(CompaniesPage, '__module__', 'dex_connectors.keap.models')


# CompanyNameInput supplies the display name of a new company.
@dataclass(frozen=True, slots=True)
class CompanyNameInput:
    # Name is the non-empty company name.
    name: str = ''


setattr(CompanyNameInput, '__module__', 'dex_connectors.keap.models')


# UpdateCompanyInput replaces the name of an existing company.
@dataclass(frozen=True, slots=True)
class UpdateCompanyInput:
    # CompanyID is the existing company ID.
    company_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'companyId'})
    # Name is the replacement company name.
    name: str = ''


setattr(UpdateCompanyInput, '__module__', 'dex_connectors.keap.models')


# CompanyDeletion confirms deletion of a company.
@dataclass(frozen=True, slots=True)
class CompanyDeletion:
    # CompanyID is the deleted company ID.
    company_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'companyId'})
    # Deleted reports Keap's acceptance of the deletion.
    deleted: bool = False


setattr(CompanyDeletion, '__module__', 'dex_connectors.keap.models')


# ContactNoteIDInput selects a note attached to one contact.
@dataclass(frozen=True, slots=True)
class ContactNoteIDInput:
    # ContactID is the parent contact ID shown in Keap CRM.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # NoteID is the note ID shown on that contact.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(ContactNoteIDInput, '__module__', 'dex_connectors.keap.models')


# ContactNote contains one note's identity, title, and text.
@dataclass(frozen=True, slots=True)
class ContactNote:
    # ID is the note's Keap ID.
    id: str = ''
    # ContactID is its parent contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Title is the note's title.
    title: str = ''
    # Text is the note's body.
    text: str = ''


setattr(ContactNote, '__module__', 'dex_connectors.keap.models')


# ListContactNotesInput selects one page of a contact's notes.
@dataclass(frozen=True, slots=True)
class ListContactNotesInput:
    # ContactID is the parent contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # PageSize is the maximum notes to return; zero uses 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is an opaque continuation token; blank starts the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListContactNotesInput, '__module__', 'dex_connectors.keap.models')


# ContactNotesPage contains a page of notes and its continuation token.
@dataclass(frozen=True, slots=True)
class ContactNotesPage:
    # Notes are the returned notes.
    notes: tuple[ContactNote, ...] = ()
    # NextPageToken selects the next page, when present.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'notes', _replace_nil_slices(self.notes, 1))


ContactNotesPage.__annotations__['notes'] = tuple[ContactNote, ...] | None
ContactNotesPage.__dataclass_fields__['notes'].type = tuple[ContactNote, ...] | None
setattr(ContactNotesPage, '__module__', 'dex_connectors.keap.models')


# CreateContactNoteInput supplies a title, text, and Keap author identity.
@dataclass(frozen=True, slots=True)
class CreateContactNoteInput:
    # ContactID is the contact selected in Keap CRM > Contacts.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # UserID is the author ID from Keap CRM > Settings > Users.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userId'})
    # Title is the required note title.
    title: str = ''
    # Text is the note body; blank creates an empty body.
    text: str = ''


setattr(CreateContactNoteInput, '__module__', 'dex_connectors.keap.models')


# UpdateContactNoteInput replaces a note's title and text.
@dataclass(frozen=True, slots=True)
class UpdateContactNoteInput:
    # ContactID is the parent contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # NoteID is the note ID on that contact.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})
    # Title is the replacement title.
    title: str = ''
    # Text is the replacement body; blank clears it.
    text: str = ''


setattr(UpdateContactNoteInput, '__module__', 'dex_connectors.keap.models')


# ContactNoteDeletion confirms deletion of one note.
@dataclass(frozen=True, slots=True)
class ContactNoteDeletion:
    # ContactID is the parent contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # NoteID is the deleted note ID.
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})
    # Deleted reports Keap's acceptance of the deletion.
    deleted: bool = False


setattr(ContactNoteDeletion, '__module__', 'dex_connectors.keap.models')


# ListContactTagsInput selects one page of tags on a contact.
@dataclass(frozen=True, slots=True)
class ListContactTagsInput:
    # ContactID is the contact ID in Keap CRM > Contacts.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # PageSize is the maximum number of tags; zero uses 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is the opaque continuation token; blank starts the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListContactTagsInput, '__module__', 'dex_connectors.keap.models')


# ContactTag contains the identity and name of an applied tag.
@dataclass(frozen=True, slots=True)
class ContactTag:
    # ID is Keap's tag ID.
    id: str = ''
    # Name is the tag's display name.
    name: str = ''


setattr(ContactTag, '__module__', 'dex_connectors.keap.models')


# ContactTagsPage contains one page of applied tags.
@dataclass(frozen=True, slots=True)
class ContactTagsPage:
    # Tags are the applied tags.
    tags: tuple[ContactTag, ...] = ()
    # NextPageToken selects the next page, when present.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tags', _replace_nil_slices(self.tags, 1))


ContactTagsPage.__annotations__['tags'] = tuple[ContactTag, ...] | None
ContactTagsPage.__dataclass_fields__['tags'].type = tuple[ContactTag, ...] | None
setattr(ContactTagsPage, '__module__', 'dex_connectors.keap.models')


# ContactTagInput selects a contact and an existing tag.
@dataclass(frozen=True, slots=True)
class ContactTagInput:
    # ContactID is the contact ID in Keap CRM > Contacts.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # TagID is the tag ID in Keap CRM > Settings > Tags.
    tag_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagId'})


setattr(ContactTagInput, '__module__', 'dex_connectors.keap.models')


# ContactTagChange confirms a tag assignment or removal.
@dataclass(frozen=True, slots=True)
class ContactTagChange:
    # ContactID is the affected contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # TagID is the affected tag ID.
    tag_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagId'})
    # Changed reports Keap's acceptance of the requested state.
    changed: bool = False


setattr(ContactTagChange, '__module__', 'dex_connectors.keap.models')


# OrderIDInput selects a Keap order by ID.
@dataclass(frozen=True, slots=True)
class OrderIDInput:
    # OrderID is the ID shown in Keap CRM > Sales > Orders.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})


setattr(OrderIDInput, '__module__', 'dex_connectors.keap.models')


# OrderProfile contains an order's identity, title, and status.
@dataclass(frozen=True, slots=True)
class OrderProfile:
    # ID is Keap's order ID.
    id: str = ''
    # Title is the order display title.
    title: str = ''
    # Status is Keap's order status.
    status: str = ''


setattr(OrderProfile, '__module__', 'dex_connectors.keap.models')


# ListOrdersInput selects a bounded page of orders.
@dataclass(frozen=True, slots=True)
class ListOrdersInput:
    # PageSize is the maximum orders to return; zero uses 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is an opaque continuation token; blank starts the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListOrdersInput, '__module__', 'dex_connectors.keap.models')


# OrdersPage contains a page of orders and its continuation token.
@dataclass(frozen=True, slots=True)
class OrdersPage:
    # Orders are the returned orders.
    orders: tuple[OrderProfile, ...] = ()
    # NextPageToken selects the next page, when present.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'orders', _replace_nil_slices(self.orders, 1))


OrdersPage.__annotations__['orders'] = tuple[OrderProfile, ...] | None
OrdersPage.__dataclass_fields__['orders'].type = tuple[OrderProfile, ...] | None
setattr(OrdersPage, '__module__', 'dex_connectors.keap.models')


# CreateOrderInput supplies one product line for a new Keap order.
@dataclass(frozen=True, slots=True)
class CreateOrderInput:
    # ContactID is the buyer's Keap contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # ProductID is an existing Keap product ID.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})
    # Quantity is the number of product units, from 1 to 1000.
    quantity: int = 0
    # Title is the non-empty order title.
    title: str = ''
    # OrderTime is the order time in RFC 3339 format.
    order_time: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderTime'})
    # OrderType is ONLINE or OFFLINE.
    order_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderType'})


setattr(CreateOrderInput, '__module__', 'dex_connectors.keap.models')


# UpdateOrderTitleInput replaces an order's title.
@dataclass(frozen=True, slots=True)
class UpdateOrderTitleInput:
    # OrderID is the existing Keap order ID.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})
    # Title is the replacement order title.
    title: str = ''


setattr(UpdateOrderTitleInput, '__module__', 'dex_connectors.keap.models')


# OrderDeletion confirms deletion of one order.
@dataclass(frozen=True, slots=True)
class OrderDeletion:
    # OrderID is the deleted Keap order ID.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})
    # Deleted reports Keap's acceptance of the deletion.
    deleted: bool = False


setattr(OrderDeletion, '__module__', 'dex_connectors.keap.models')


# ProductIDInput selects a Keap product by ID.
@dataclass(frozen=True, slots=True)
class ProductIDInput:
    # ProductID is the ID shown in Keap CRM > Products.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})


setattr(ProductIDInput, '__module__', 'dex_connectors.keap.models')


# ProductProfile contains a product's identity, name, SKU, and price.
@dataclass(frozen=True, slots=True)
class ProductProfile:
    # ID is Keap's product ID.
    id: str = ''
    # Name is the product display name.
    name: str = ''
    # SKU is the optional stock-keeping identifier.
    sku: str = ''
    # PriceMinor is the price in the smallest currency unit.
    price_minor: int = _dataclass_field(default=0, metadata={'dex_json_name': 'priceMinor'})


setattr(ProductProfile, '__module__', 'dex_connectors.keap.models')


# ListProductsInput selects a bounded page of products.
@dataclass(frozen=True, slots=True)
class ListProductsInput:
    # PageSize is the maximum products to return; zero uses 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is an opaque continuation token; blank starts the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListProductsInput, '__module__', 'dex_connectors.keap.models')


# ProductsPage contains a page of products and its continuation token.
@dataclass(frozen=True, slots=True)
class ProductsPage:
    # Products are the returned products.
    products: tuple[ProductProfile, ...] = ()
    # NextPageToken selects the next page, when present.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'products', _replace_nil_slices(self.products, 1))


ProductsPage.__annotations__['products'] = tuple[ProductProfile, ...] | None
ProductsPage.__dataclass_fields__['products'].type = tuple[ProductProfile, ...] | None
setattr(ProductsPage, '__module__', 'dex_connectors.keap.models')


# CreateProductInput supplies a new Keap product's catalog details.
@dataclass(frozen=True, slots=True)
class CreateProductInput:
    # Name is the non-empty product name, at most 256 bytes.
    name: str = ''
    # ShortDescription is the required product description, at most 4096 bytes.
    short_description: str = _dataclass_field(default='', metadata={'dex_json_name': 'shortDescription'})
    # SKU is an optional stock-keeping identifier, at most 128 bytes.
    sku: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PriceMinor is the price in the smallest currency unit, at least zero.
    price_minor: int = _dataclass_field(default=0, metadata={'dex_json_name': 'priceMinor'})


setattr(CreateProductInput, '__module__', 'dex_connectors.keap.models')


# UpdateProductInput replaces a product's name and price.
@dataclass(frozen=True, slots=True)
class UpdateProductInput:
    # ProductID is the existing Keap product ID.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})
    # Name is the replacement non-empty name, at most 256 bytes.
    name: str = ''
    # PriceMinor is the replacement price in the smallest currency unit.
    price_minor: int = _dataclass_field(default=0, metadata={'dex_json_name': 'priceMinor'})


setattr(UpdateProductInput, '__module__', 'dex_connectors.keap.models')


# ProductDeletion confirms deletion of one product.
@dataclass(frozen=True, slots=True)
class ProductDeletion:
    # ProductID is the deleted Keap product ID.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})
    # Deleted reports Keap's acceptance of the deletion.
    deleted: bool = False


setattr(ProductDeletion, '__module__', 'dex_connectors.keap.models')


# ListEmailsInput selects a bounded page of sent-email records.
@dataclass(frozen=True, slots=True)
class ListEmailsInput:
    # PageSize is the maximum records to return; zero uses 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is an opaque continuation token; blank starts the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListEmailsInput, '__module__', 'dex_connectors.keap.models')


# EmailRecord contains safe identifying fields from a sent-email record.
@dataclass(frozen=True, slots=True)
class EmailRecord:
    # ID is Keap's sent-email record ID.
    id: str = ''
    # Subject is the message subject.
    subject: str = ''
    # ContactID is the receiving contact's Keap ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # SentToAddress is the recipient email address.
    sent_to_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'sentToAddress'})


setattr(EmailRecord, '__module__', 'dex_connectors.keap.models')


# EmailsPage contains a page of sent-email records and its continuation token.
@dataclass(frozen=True, slots=True)
class EmailsPage:
    # Emails are the returned records.
    emails: tuple[EmailRecord, ...] = ()
    # NextPageToken selects the next page, when present.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'emails', _replace_nil_slices(self.emails, 1))


EmailsPage.__annotations__['emails'] = tuple[EmailRecord, ...] | None
EmailsPage.__dataclass_fields__['emails'].type = tuple[EmailRecord, ...] | None
setattr(EmailsPage, '__module__', 'dex_connectors.keap.models')


# CreateEmailRecordInput describes an email already sent outside Keap.
@dataclass(frozen=True, slots=True)
class CreateEmailRecordInput:
    # ContactID is the receiving contact's Keap ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # SentToAddress is the email address that received the message.
    sent_to_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'sentToAddress'})
    # Subject is the email subject, at most 998 bytes.
    subject: str = ''


setattr(CreateEmailRecordInput, '__module__', 'dex_connectors.keap.models')


# SendEmailInput describes one email to send to one Keap contact.
@dataclass(frozen=True, slots=True)
class SendEmailInput:
    # ContactID is the receiving contact's Keap ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # UserID is the Keap user on whose behalf to send.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userId'})
    # Subject is the email subject, at most 998 bytes.
    subject: str = ''
    # PlainContent is the plain-text message, at most 64 KiB.
    plain_content: str = _dataclass_field(default='', metadata={'dex_json_name': 'plainContent'})


setattr(SendEmailInput, '__module__', 'dex_connectors.keap.models')


# EmailSendReceipt confirms Keap accepted one send request.
@dataclass(frozen=True, slots=True)
class EmailSendReceipt:
    # ContactID is the recipient contact ID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Accepted reports that Keap accepted the send.
    accepted: bool = False


setattr(EmailSendReceipt, '__module__', 'dex_connectors.keap.models')


# EmailRecordIDInput selects a sent-email record by ID.
@dataclass(frozen=True, slots=True)
class EmailRecordIDInput:
    # EmailID is the Keap email-record ID.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})


setattr(EmailRecordIDInput, '__module__', 'dex_connectors.keap.models')


# EmailRecordDeletion confirms deletion of a sent-email record.
@dataclass(frozen=True, slots=True)
class EmailRecordDeletion:
    # EmailID is the deleted record ID.
    email_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailId'})
    # Deleted reports Keap's acceptance of the deletion.
    deleted: bool = False


setattr(EmailRecordDeletion, '__module__', 'dex_connectors.keap.models')


# ListFilesInput selects a bounded page of file metadata.
@dataclass(frozen=True, slots=True)
class ListFilesInput:
    # PageSize is the maximum files to return; zero uses 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is an opaque continuation token; blank starts the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListFilesInput, '__module__', 'dex_connectors.keap.models')


# FileMetadata contains a file's identifying metadata, not its contents.
@dataclass(frozen=True, slots=True)
class FileMetadata:
    # ID is Keap's file ID.
    id: str = ''
    # FileName is the filename with extension.
    file_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileName'})
    # FileSizeBytes is the file size in bytes.
    file_size_bytes: int = _dataclass_field(default=0, metadata={'dex_json_name': 'fileSizeBytes'})
    # IsPublic reports Keap's public-access flag.
    is_public: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isPublic'})


setattr(FileMetadata, '__module__', 'dex_connectors.keap.models')


# FilesPage contains a page of file metadata and a continuation token.
@dataclass(frozen=True, slots=True)
class FilesPage:
    # Files are the returned file metadata records.
    files: tuple[FileMetadata, ...] = ()
    # NextPageToken selects the next page, when present.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'files', _replace_nil_slices(self.files, 1))


FilesPage.__annotations__['files'] = tuple[FileMetadata, ...] | None
FilesPage.__dataclass_fields__['files'].type = tuple[FileMetadata, ...] | None
setattr(FilesPage, '__module__', 'dex_connectors.keap.models')


# FileIDInput selects a Keap file by ID.
@dataclass(frozen=True, slots=True)
class FileIDInput:
    # FileID is the Keap file ID.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})


setattr(FileIDInput, '__module__', 'dex_connectors.keap.models')


# FileDeletion confirms deletion of one Keap file.
@dataclass(frozen=True, slots=True)
class FileDeletion:
    # FileID is the deleted file ID.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})
    # Deleted reports Keap's acceptance of deletion.
    deleted: bool = False


setattr(FileDeletion, '__module__', 'dex_connectors.keap.models')
