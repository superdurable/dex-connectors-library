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


# ListRecordsInput selects one page of contacts, deals, tasks, or notes.
@dataclass(frozen=True, slots=True)
class ListRecordsInput:
    # Resource is contacts, deals, tasks, or notes.
    resource: str
    # Page is a positive one-based page number.
    page: int = 0
    # PerPage is the page size, from 1 through 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})


setattr(ListRecordsInput, '__module__', 'dex_connectors.zendesk_sell.models')


# SellRecord contains provider identity and common non-secret fields.
@dataclass(frozen=True, slots=True)
class SellRecord:
    # ID is the positive Sell record ID.
    id: int = 0
    # Resource identifies the record family.
    resource: str = _dataclass_field(kw_only=True)
    # Name is a contact or deal name when present.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # EmailAddress is a contact email when present.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})
    # Content is task or note text when present.
    content: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Status is the account-defined status when present.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Completed reports a task's completion state when present.
    completed: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # RelatedResourceType is the attached lead, contact, or deal family when present.
    related_resource_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'relatedResourceType', 'dex_json_omit_default': True})
    # RelatedResourceID is the attached Sell record ID when present.
    related_resource_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'relatedResourceId', 'dex_json_omit_default': True})


setattr(SellRecord, '__module__', 'dex_connectors.zendesk_sell.models')


# RecordsPage contains one bounded page of Sell records.
@dataclass(frozen=True, slots=True)
class RecordsPage:
    # Resource is the selected record family.
    resource: str
    # Records are the records returned on this page.
    records: tuple[SellRecord, ...] = ()
    # Page is the one-based page number.
    page: int = 0
    # PerPage is the requested maximum page size.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'records', _replace_nil_slices(self.records, 1))


RecordsPage.__annotations__['records'] = tuple[SellRecord, ...] | None
RecordsPage.__dataclass_fields__['records'].type = tuple[SellRecord, ...] | None
setattr(RecordsPage, '__module__', 'dex_connectors.zendesk_sell.models')


# GetRecordInput identifies one contact, deal, task, or note.
@dataclass(frozen=True, slots=True)
class GetRecordInput:
    # Resource is contacts, deals, tasks, or notes.
    resource: str
    # RecordID is the positive decimal record ID.
    record_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'recordId'})


setattr(GetRecordInput, '__module__', 'dex_connectors.zendesk_sell.models')


# CreateRecordInput supplies writable provider fields for one new record.
@dataclass(frozen=True, slots=True)
class CreateRecordInput:
    # Resource is contacts, deals, tasks, or notes.
    resource: str
    # Fields uses the selected resource's Sell API v2 JSON field names.
    fields: dict[str, Any] | None = None


setattr(CreateRecordInput, '__module__', 'dex_connectors.zendesk_sell.models')


# UpdateRecordInput supplies absolute field values for one existing record.
@dataclass(frozen=True, slots=True)
class UpdateRecordInput:
    # Resource is contacts, deals, tasks, or notes.
    resource: str
    # RecordID is the positive decimal record ID.
    record_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'recordId'})
    # Fields uses the selected resource's Sell API v2 JSON field names; omitted keys stay unchanged.
    fields: dict[str, Any] | None = None


setattr(UpdateRecordInput, '__module__', 'dex_connectors.zendesk_sell.models')


# DeleteRecordInput identifies the record to delete.
@dataclass(frozen=True, slots=True)
class DeleteRecordInput:
    # Resource is contacts, deals, tasks, or notes.
    resource: str
    # RecordID is the positive decimal record ID.
    record_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'recordId'})


setattr(DeleteRecordInput, '__module__', 'dex_connectors.zendesk_sell.models')


# DeleteRecordOutput identifies the record deleted by Sell.
@dataclass(frozen=True, slots=True)
class DeleteRecordOutput:
    # Resource is the deleted record family.
    resource: str
    # RecordID is the deleted record's ID.
    record_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'recordId'})


setattr(DeleteRecordOutput, '__module__', 'dex_connectors.zendesk_sell.models')


# CreateLeadInput supplies the editable identity of a new individual or organization lead.
@dataclass(frozen=True, slots=True)
class CreateLeadInput:
    # FirstName is the optional given name of an individual.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName is required for an individual lead.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})
    # OrganizationName is required for an organization lead.
    organization_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'organizationName', 'dex_json_omit_default': True})
    # EmailAddress is an optional email address.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})
    # Phone is an optional phone number.
    phone: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Status is the optional account-defined lead status.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # OwnerID is an optional Sell user ID; zero uses the authenticated user.
    owner_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'ownerId', 'dex_json_omit_default': True})


setattr(CreateLeadInput, '__module__', 'dex_connectors.zendesk_sell.models')


# LeadMetadata contains lead identity without custom fields or links.
@dataclass(frozen=True, slots=True)
class LeadMetadata:
    # ID is the stable Zendesk Sell lead identifier.
    id: int = 0
    # FirstName is the lead's given name when available.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the lead's family name when available.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # EmailAddress is the lead's email address when available.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})
    # OrganizationName is the lead's organization when available.
    organization_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'organizationName'})


setattr(LeadMetadata, '__module__', 'dex_connectors.zendesk_sell.models')


# UpdateLeadInput changes supplied fields of an existing lead; nil pointers leave fields unchanged.
@dataclass(frozen=True, slots=True)
class UpdateLeadInput:
    # LeadID is the positive decimal Sell lead ID.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # FirstName sets or clears the lead's given name when supplied.
    first_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName sets or clears the lead's family name when supplied.
    last_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})
    # OrganizationName sets or clears the lead's organization when supplied.
    organization_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'organizationName', 'dex_json_omit_default': True})
    # EmailAddress sets or clears the lead's email when supplied.
    email_address: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})
    # Phone sets or clears the lead's phone when supplied.
    phone: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Status sets or clears the account-defined status when supplied.
    status: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # OwnerID assigns the lead to a Sell user when supplied.
    owner_id: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'ownerId', 'dex_json_omit_default': True})


setattr(UpdateLeadInput, '__module__', 'dex_connectors.zendesk_sell.models')


# DeleteLeadInput identifies the lead to delete.
@dataclass(frozen=True, slots=True)
class DeleteLeadInput:
    # LeadID is the positive decimal Sell lead ID.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})


setattr(DeleteLeadInput, '__module__', 'dex_connectors.zendesk_sell.models')


# DeleteLeadOutput records the deleted lead's ID.
@dataclass(frozen=True, slots=True)
class DeleteLeadOutput:
    # LeadID is the deleted lead's ID.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})


setattr(DeleteLeadOutput, '__module__', 'dex_connectors.zendesk_sell.models')


# ListLeadsInput selects one bounded Zendesk Sell lead page.
@dataclass(frozen=True, slots=True)
class ListLeadsInput:
    # Page is the one-based page number.
    page: int = 0
    # PerPage is the number of leads to return, from 1 to 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})


setattr(ListLeadsInput, '__module__', 'dex_connectors.zendesk_sell.models')


# LeadsPage contains one requested page of lead identities.
@dataclass(frozen=True, slots=True)
class LeadsPage:
    # Leads contains only identity fields from the provider response.
    leads: tuple[LeadMetadata, ...] = ()
    # Page is the one-based page number requested from the provider.
    page: int = 0
    # PerPage is the requested maximum page size.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'leads', _replace_nil_slices(self.leads, 1))


LeadsPage.__annotations__['leads'] = tuple[LeadMetadata, ...] | None
LeadsPage.__dataclass_fields__['leads'].type = tuple[LeadMetadata, ...] | None
setattr(LeadsPage, '__module__', 'dex_connectors.zendesk_sell.models')


# GetLeadInput selects a lead by its positive numeric ID.
@dataclass(frozen=True, slots=True)
class GetLeadInput:
    # LeadID is the decimal ID shown in Zendesk Sell and its API.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})


setattr(GetLeadInput, '__module__', 'dex_connectors.zendesk_sell.models')
