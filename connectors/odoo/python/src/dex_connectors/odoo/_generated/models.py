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


# SearchPartnersInput selects an Odoo ilike name pattern and result bound.
@dataclass(frozen=True, slots=True)
class SearchPartnersInput:
    # NamePattern is an Odoo ilike pattern such as %Acme%.
    name_pattern: str = _dataclass_field(default='', metadata={'dex_json_name': 'namePattern'})
    # Limit is one through one hundred; zero uses twenty.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(SearchPartnersInput, '__module__', 'dex_connectors.odoo.models')


# Partner is one matching company partner's public identity.
@dataclass(frozen=True, slots=True)
class Partner:
    # ID is Odoo's numeric partner ID.
    id: int = 0
    # Name is the company partner's display name.
    name: str = ''


setattr(Partner, '__module__', 'dex_connectors.odoo.models')


# PartnerSearchPage contains a bounded set of company partners.
@dataclass(frozen=True, slots=True)
class PartnerSearchPage:
    # Partners are matching companies in Odoo's default search order.
    partners: tuple[Partner, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'partners', _replace_nil_slices(self.partners, 1))


PartnerSearchPage.__annotations__['partners'] = tuple[Partner, ...] | None
PartnerSearchPage.__dataclass_fields__['partners'].type = tuple[Partner, ...] | None
setattr(PartnerSearchPage, '__module__', 'dex_connectors.odoo.models')


# ListContactsInput selects a bounded contact page.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    # Limit is one through one hundred.
    limit: int = 0
    # Offset skips this many records.
    offset: int = 0


setattr(ListContactsInput, '__module__', 'dex_connectors.odoo.models')


# Contact is the public identity and communication fields of an Odoo partner.
@dataclass(frozen=True, slots=True)
class Contact:
    # ID is the positive Odoo record ID.
    id: int = 0
    # Name is the partner display name.
    name: str = ''
    # Email is the contact email, when set.
    email: str = ''
    # Phone is the contact phone, when set.
    phone: str = ''


setattr(Contact, '__module__', 'dex_connectors.odoo.models')


# ContactsPage contains one bounded page of contacts.
@dataclass(frozen=True, slots=True)
class ContactsPage:
    # Contacts are the records in Odoo's search order.
    contacts: tuple[Contact, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contacts', _replace_nil_slices(self.contacts, 1))


ContactsPage.__annotations__['contacts'] = tuple[Contact, ...] | None
ContactsPage.__dataclass_fields__['contacts'].type = tuple[Contact, ...] | None
setattr(ContactsPage, '__module__', 'dex_connectors.odoo.models')


# GetContactInput selects a contact by Odoo record ID.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    # ID is a positive contact record ID.
    id: int = 0


setattr(GetContactInput, '__module__', 'dex_connectors.odoo.models')


# CreateContactInput supplies one contact's communication fields.
@dataclass(frozen=True, slots=True)
class CreateContactInput:
    # Name is the required contact name.
    name: str = ''
    # Email is an optional contact email used for read-back.
    email: str = ''
    # Phone is an optional contact phone.
    phone: str = ''


setattr(CreateContactInput, '__module__', 'dex_connectors.odoo.models')


# CreatedContact identifies the new contact.
@dataclass(frozen=True, slots=True)
class CreatedContact:
    # ID is the created Odoo record ID.
    id: int = 0


setattr(CreatedContact, '__module__', 'dex_connectors.odoo.models')


# UpdateContactInput sets a contact's name, email, and phone to absolute values.
@dataclass(frozen=True, slots=True)
class UpdateContactInput:
    # ID is a positive contact record ID.
    id: int = 0
    # Name is the new required contact name.
    name: str = ''
    # Email is the new email; blank clears it.
    email: str = ''
    # Phone is the new phone; blank clears it.
    phone: str = ''


setattr(UpdateContactInput, '__module__', 'dex_connectors.odoo.models')


# UpdatedContact identifies the updated contact.
@dataclass(frozen=True, slots=True)
class UpdatedContact:
    # ID is the updated Odoo record ID.
    id: int = 0


setattr(UpdatedContact, '__module__', 'dex_connectors.odoo.models')


# DeleteContactInput selects a contact to delete.
@dataclass(frozen=True, slots=True)
class DeleteContactInput:
    # ID is a positive contact record ID.
    id: int = 0


setattr(DeleteContactInput, '__module__', 'dex_connectors.odoo.models')


# DeletedContact identifies the deleted contact.
@dataclass(frozen=True, slots=True)
class DeletedContact:
    # ID is the deleted Odoo record ID.
    id: int = 0


setattr(DeletedContact, '__module__', 'dex_connectors.odoo.models')


# ListOpportunitiesInput selects a bounded opportunity page.
@dataclass(frozen=True, slots=True)
class ListOpportunitiesInput:
    # Limit is one through one hundred.
    limit: int = 0
    # Offset skips this many records.
    offset: int = 0


setattr(ListOpportunitiesInput, '__module__', 'dex_connectors.odoo.models')


# Opportunity is a CRM opportunity's public contact information.
@dataclass(frozen=True, slots=True)
class Opportunity:
    # ID is the positive CRM record ID.
    id: int = 0
    # Name is the opportunity title.
    name: str = ''
    # EmailFrom is the prospect's email, when set.
    email_from: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailFrom'})
    # Phone is the prospect's phone, when set.
    phone: str = ''


setattr(Opportunity, '__module__', 'dex_connectors.odoo.models')


# OpportunitiesPage contains a bounded page of CRM opportunities.
@dataclass(frozen=True, slots=True)
class OpportunitiesPage:
    # Opportunities are the returned CRM records.
    opportunities: tuple[Opportunity, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'opportunities', _replace_nil_slices(self.opportunities, 1))


OpportunitiesPage.__annotations__['opportunities'] = tuple[Opportunity, ...] | None
OpportunitiesPage.__dataclass_fields__['opportunities'].type = tuple[Opportunity, ...] | None
setattr(OpportunitiesPage, '__module__', 'dex_connectors.odoo.models')


# GetOpportunityInput selects one opportunity.
@dataclass(frozen=True, slots=True)
class GetOpportunityInput:
    # ID is a positive CRM record ID.
    id: int = 0


setattr(GetOpportunityInput, '__module__', 'dex_connectors.odoo.models')


# CreateOpportunityInput supplies an opportunity title and prospect details.
@dataclass(frozen=True, slots=True)
class CreateOpportunityInput:
    # Name is the required opportunity title.
    name: str = ''
    # EmailFrom is an optional prospect email used for read-back.
    email_from: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailFrom'})
    # Phone is an optional prospect phone.
    phone: str = ''


setattr(CreateOpportunityInput, '__module__', 'dex_connectors.odoo.models')


# CreatedOpportunity identifies the new opportunity.
@dataclass(frozen=True, slots=True)
class CreatedOpportunity:
    # ID is the new CRM record ID.
    id: int = 0


setattr(CreatedOpportunity, '__module__', 'dex_connectors.odoo.models')


# UpdateOpportunityInput sets the title and prospect details.
@dataclass(frozen=True, slots=True)
class UpdateOpportunityInput:
    # ID is a positive CRM record ID.
    id: int = 0
    # Name is the required title.
    name: str = ''
    # EmailFrom is the new email; blank clears it.
    email_from: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailFrom'})
    # Phone is the new phone; blank clears it.
    phone: str = ''


setattr(UpdateOpportunityInput, '__module__', 'dex_connectors.odoo.models')


# UpdatedOpportunity identifies the updated opportunity.
@dataclass(frozen=True, slots=True)
class UpdatedOpportunity:
    # ID is the CRM record ID.
    id: int = 0


setattr(UpdatedOpportunity, '__module__', 'dex_connectors.odoo.models')


# DeleteOpportunityInput selects one opportunity.
@dataclass(frozen=True, slots=True)
class DeleteOpportunityInput:
    # ID is a positive CRM record ID.
    id: int = 0


setattr(DeleteOpportunityInput, '__module__', 'dex_connectors.odoo.models')


# DeletedOpportunity identifies the removed opportunity.
@dataclass(frozen=True, slots=True)
class DeletedOpportunity:
    # ID is the CRM record ID.
    id: int = 0


setattr(DeletedOpportunity, '__module__', 'dex_connectors.odoo.models')


# ListRecordsInput selects a model, safe fields, and a bounded page.
@dataclass(frozen=True, slots=True)
class ListRecordsInput:
    # Model is res.partner, crm.lead, mail.activity, or a custom x_ model.
    model: str = ''
    # Fields lists one to twenty non-secret fields to return.
    fields: tuple[str, ...] = ()
    # Limit is one through one hundred.
    limit: int = 0
    # Offset skips this many rows.
    offset: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'fields', _replace_nil_slices(self.fields, 1))


ListRecordsInput.__annotations__['fields'] = tuple[str, ...] | None
ListRecordsInput.__dataclass_fields__['fields'].type = tuple[str, ...] | None
setattr(ListRecordsInput, '__module__', 'dex_connectors.odoo.models')


# Record is an Odoo model row containing only explicitly selected safe fields.
@dataclass(frozen=True, slots=True)
class Record:
    # ID is the positive Odoo record ID.
    id: int = 0
    # Fields contains the selected non-secret model fields.
    fields: dict[str, Any] | None = None


setattr(Record, '__module__', 'dex_connectors.odoo.models')


# RecordsPage contains one bounded page of Odoo model rows.
@dataclass(frozen=True, slots=True)
class RecordsPage:
    # Records are the selected rows in Odoo search order.
    records: tuple[Record, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'records', _replace_nil_slices(self.records, 1))


RecordsPage.__annotations__['records'] = tuple[Record, ...] | None
RecordsPage.__dataclass_fields__['records'].type = tuple[Record, ...] | None
setattr(RecordsPage, '__module__', 'dex_connectors.odoo.models')


# GetRecordInput selects a model row and its returned fields.
@dataclass(frozen=True, slots=True)
class GetRecordInput:
    # Model is a supported Odoo model name.
    model: str = ''
    # ID is a positive record ID.
    id: int = 0
    # Fields lists one to twenty non-secret fields.
    fields: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'fields', _replace_nil_slices(self.fields, 1))


GetRecordInput.__annotations__['fields'] = tuple[str, ...] | None
GetRecordInput.__dataclass_fields__['fields'].type = tuple[str, ...] | None
setattr(GetRecordInput, '__module__', 'dex_connectors.odoo.models')


# CreateRecordInput supplies a model row.
@dataclass(frozen=True, slots=True)
class CreateRecordInput:
    # Model is a supported Odoo model name.
    model: str = ''
    # Values contains non-secret JSON field values.
    values: dict[str, Any] | None = None
    # ReadBackField is ignored; a caller-selected field cannot prove which request created a row.
    read_back_field: str = _dataclass_field(default='', metadata={'dex_json_name': 'readBackField', 'dex_json_omit_default': True})


setattr(CreateRecordInput, '__module__', 'dex_connectors.odoo.models')


# CreatedRecord identifies the new Odoo row.
@dataclass(frozen=True, slots=True)
class CreatedRecord:
    # ID is the positive new record ID.
    id: int = 0


setattr(CreatedRecord, '__module__', 'dex_connectors.odoo.models')


# UpdateRecordInput sets selected model fields to absolute values.
@dataclass(frozen=True, slots=True)
class UpdateRecordInput:
    # Model is a supported Odoo model name.
    model: str = ''
    # ID is a positive record ID.
    id: int = 0
    # Values contains non-secret absolute field values.
    values: dict[str, Any] | None = None


setattr(UpdateRecordInput, '__module__', 'dex_connectors.odoo.models')


# UpdatedRecord identifies the updated Odoo row.
@dataclass(frozen=True, slots=True)
class UpdatedRecord:
    # ID is the positive record ID.
    id: int = 0


setattr(UpdatedRecord, '__module__', 'dex_connectors.odoo.models')


# DeleteRecordInput selects a model row to delete.
@dataclass(frozen=True, slots=True)
class DeleteRecordInput:
    # Model is a supported Odoo model name.
    model: str = ''
    # ID is a positive record ID.
    id: int = 0


setattr(DeleteRecordInput, '__module__', 'dex_connectors.odoo.models')


# DeletedRecord identifies the removed Odoo row.
@dataclass(frozen=True, slots=True)
class DeletedRecord:
    # ID is the positive record ID.
    id: int = 0


setattr(DeletedRecord, '__module__', 'dex_connectors.odoo.models')
