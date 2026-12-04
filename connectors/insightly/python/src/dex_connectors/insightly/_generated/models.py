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


# ListContactsInput selects a bounded Insightly contact page.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    # Top is the maximum page size, from 1 to 500 records.
    top: int = 0
    # Skip is the nonnegative number of contacts to omit before this page; zero starts at the first contact.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListContactsInput, '__module__', 'dex_connectors.insightly.models')


# ContactMetadata contains public contact identity without custom fields or links.
@dataclass(frozen=True, slots=True)
class ContactMetadata:
    # ID is the stable Insightly contact identifier.
    id: int = 0
    # FirstName is the contact's given name when available.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the contact's family name when available.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # EmailAddress is the contact's primary email address when available.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})


setattr(ContactMetadata, '__module__', 'dex_connectors.insightly.models')


# ContactsPage contains the requested contact page.
@dataclass(frozen=True, slots=True)
class ContactsPage:
    # Contacts contains only contact identity fields.
    contacts: tuple[ContactMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contacts', _replace_nil_slices(self.contacts, 1))


ContactsPage.__annotations__['contacts'] = tuple[ContactMetadata, ...] | None
ContactsPage.__dataclass_fields__['contacts'].type = tuple[ContactMetadata, ...] | None
setattr(ContactsPage, '__module__', 'dex_connectors.insightly.models')


# GetContactInput selects one Insightly contact by its numeric ID.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    # ContactID is the decimal ID shown in Insightly and returned by its API.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(GetContactInput, '__module__', 'dex_connectors.insightly.models')


# ListRecordsInput selects a bounded page of primary CRM records.
@dataclass(frozen=True, slots=True)
class ListRecordsInput:
    # RecordType selects contacts, leads, organisations, opportunities, projects, or tasks.
    record_type: str = _dataclass_field(metadata={'dex_json_name': 'recordType'})
    # Top is the page size from 1 through 500.
    top: int = 0
    # Skip is the number of records before this page.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListRecordsInput, '__module__', 'dex_connectors.insightly.models')


# Record is one CRM resource with the complete provider field graph.
@dataclass(frozen=True, slots=True)
class Record:
    # RecordType is the selected CRM resource.
    record_type: str = _dataclass_field(metadata={'dex_json_name': 'recordType'})
    # ID is Insightly's positive numeric record identifier.
    id: int = 0
    # Fields holds the provider JSON fields, including custom fields and subcollections.
    fields: dict[str, Any] | None = None


setattr(Record, '__module__', 'dex_connectors.insightly.models')


# RecordsPage is one bounded page of CRM records.
@dataclass(frozen=True, slots=True)
class RecordsPage:
    # Records are the records on this page.
    records: tuple[Record, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'records', _replace_nil_slices(self.records, 1))


RecordsPage.__annotations__['records'] = tuple[Record, ...] | None
RecordsPage.__dataclass_fields__['records'].type = tuple[Record, ...] | None
setattr(RecordsPage, '__module__', 'dex_connectors.insightly.models')


# GetRecordInput identifies a primary CRM record.
@dataclass(frozen=True, slots=True)
class GetRecordInput:
    # RecordType selects the CRM resource.
    record_type: str = _dataclass_field(metadata={'dex_json_name': 'recordType'})
    # ID is the positive numeric record identifier.
    id: int = 0


setattr(GetRecordInput, '__module__', 'dex_connectors.insightly.models')


# SearchRecordsInput selects one page by an Insightly field's exact value.
@dataclass(frozen=True, slots=True)
class SearchRecordsInput:
    # RecordType selects the CRM resource.
    record_type: str = _dataclass_field(metadata={'dex_json_name': 'recordType'})
    # FieldName is a provider field name such as EMAIL_ADDRESS.
    field_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'fieldName'})
    # FieldValue is the value to match.
    field_value: str = _dataclass_field(default='', metadata={'dex_json_name': 'fieldValue'})
    # Top is the page size from 1 through 500.
    top: int = 0
    # Skip is the number of records before this page.
    skip: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(SearchRecordsInput, '__module__', 'dex_connectors.insightly.models')


# CreateRecordInput supplies the provider fields for one new CRM record.
@dataclass(frozen=True, slots=True)
class CreateRecordInput:
    # RecordType selects the CRM resource.
    record_type: str = _dataclass_field(metadata={'dex_json_name': 'recordType'})
    # Fields are Insightly's uppercase JSON field names and exact JSON values.
    fields: dict[str, Any] | None = None


setattr(CreateRecordInput, '__module__', 'dex_connectors.insightly.models')


# UpdateRecordInput changes the listed fields of one CRM record.
@dataclass(frozen=True, slots=True)
class UpdateRecordInput:
    # RecordType selects the CRM resource.
    record_type: str = _dataclass_field(metadata={'dex_json_name': 'recordType'})
    # ID is the positive numeric record identifier.
    id: int = 0
    # Fields are the new values, including null to clear a field.
    fields: dict[str, Any] | None = None


setattr(UpdateRecordInput, '__module__', 'dex_connectors.insightly.models')


# DeleteRecordInput identifies one CRM record to remove.
@dataclass(frozen=True, slots=True)
class DeleteRecordInput:
    # RecordType selects the CRM resource.
    record_type: str = _dataclass_field(metadata={'dex_json_name': 'recordType'})
    # ID is the positive numeric record identifier.
    id: int = 0


setattr(DeleteRecordInput, '__module__', 'dex_connectors.insightly.models')


# DeletedRecord reports the removed record identity.
@dataclass(frozen=True, slots=True)
class DeletedRecord:
    # RecordType is the removed CRM resource.
    record_type: str = _dataclass_field(metadata={'dex_json_name': 'recordType'})
    # ID is the removed record identifier.
    id: int = 0


setattr(DeletedRecord, '__module__', 'dex_connectors.insightly.models')
