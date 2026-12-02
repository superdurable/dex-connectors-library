# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from datetime import UTC, datetime
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetOpportunityByExternalIDInput identifies one opportunity by its stable external key.
@dataclass(frozen=True, slots=True)
class GetOpportunityByExternalIDInput:
    # ExternalOpportunityID is the key supplied when the opportunity was created.
    external_opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalOpportunityId'})


setattr(GetOpportunityByExternalIDInput, '__module__', 'dex_connectors.adobe_marketo.models')


# OpportunityProfile contains only the provider GUID and name.
@dataclass(frozen=True, slots=True)
class OpportunityProfile:
    # MarketoGUID is the provider opportunity identifier.
    marketo_guid: str = _dataclass_field(default='', metadata={'dex_json_name': 'marketoGUID'})
    # Name is the opportunity display name.
    name: str = ''


setattr(OpportunityProfile, '__module__', 'dex_connectors.adobe_marketo.models')


# CreateOpportunityInput creates an opportunity under an external identifier.
@dataclass(frozen=True, slots=True)
class CreateOpportunityInput:
    # ExternalOpportunityID is a stable, unique key in the source system.
    external_opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalOpportunityId'})
    # Name is the display name to create.
    name: str = ''


setattr(CreateOpportunityInput, '__module__', 'dex_connectors.adobe_marketo.models')


# OpportunityWriteResult identifies a created or updated opportunity.
@dataclass(frozen=True, slots=True)
class OpportunityWriteResult:
    # MarketoGUID is the provider opportunity identifier.
    marketo_guid: str = _dataclass_field(default='', metadata={'dex_json_name': 'marketoGUID'})
    # Status is created or updated.
    status: str = ''


setattr(OpportunityWriteResult, '__module__', 'dex_connectors.adobe_marketo.models')


# UpsertOpportunityInput replaces an opportunity's name by external identifier.
@dataclass(frozen=True, slots=True)
class UpsertOpportunityInput:
    # ExternalOpportunityID is the stable deduplication key.
    external_opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalOpportunityId'})
    # Name is the display name to create or replace.
    name: str = ''


setattr(UpsertOpportunityInput, '__module__', 'dex_connectors.adobe_marketo.models')


# DeleteOpportunityInput identifies an opportunity to remove by external key.
@dataclass(frozen=True, slots=True)
class DeleteOpportunityInput:
    # ExternalOpportunityID is the stable deduplication key.
    external_opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalOpportunityId'})


setattr(DeleteOpportunityInput, '__module__', 'dex_connectors.adobe_marketo.models')


# DeletedOpportunity confirms the target opportunity is absent.
@dataclass(frozen=True, slots=True)
class DeletedOpportunity:
    # Deleted is true for both removed and already-absent opportunities.
    deleted: bool = False


setattr(DeletedOpportunity, '__module__', 'dex_connectors.adobe_marketo.models')


# GetCompanyByExternalIDInput identifies one company by its stable external key.
@dataclass(frozen=True, slots=True)
class GetCompanyByExternalIDInput:
    # ExternalCompanyID is the key supplied when the company was created.
    external_company_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalCompanyId'})


setattr(GetCompanyByExternalIDInput, '__module__', 'dex_connectors.adobe_marketo.models')


# CompanyProfile contains only the provider ID and display name.
@dataclass(frozen=True, slots=True)
class CompanyProfile:
    # ID is the Marketo company ID.
    id: int = 0
    # Company is the company display name.
    company: str = ''


setattr(CompanyProfile, '__module__', 'dex_connectors.adobe_marketo.models')


# CreateCompanyInput creates a company under an external identifier.
@dataclass(frozen=True, slots=True)
class CreateCompanyInput:
    # ExternalCompanyID is a stable, unique key in the source system.
    external_company_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalCompanyId'})
    # Company is the display name to create.
    company: str = ''


setattr(CreateCompanyInput, '__module__', 'dex_connectors.adobe_marketo.models')


# CompanyWriteResult identifies a created or updated company.
@dataclass(frozen=True, slots=True)
class CompanyWriteResult:
    # ID is the Marketo company ID.
    id: int = 0
    # Status is created or updated.
    status: str = ''


setattr(CompanyWriteResult, '__module__', 'dex_connectors.adobe_marketo.models')


# UpsertCompanyInput replaces a company's name by external identifier.
@dataclass(frozen=True, slots=True)
class UpsertCompanyInput:
    # ExternalCompanyID is the stable deduplication key.
    external_company_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalCompanyId'})
    # Company is the display name to create or replace.
    company: str = ''


setattr(UpsertCompanyInput, '__module__', 'dex_connectors.adobe_marketo.models')


# DeleteCompanyInput identifies a company to remove by external key.
@dataclass(frozen=True, slots=True)
class DeleteCompanyInput:
    # ExternalCompanyID is the stable deduplication key.
    external_company_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalCompanyId'})


setattr(DeleteCompanyInput, '__module__', 'dex_connectors.adobe_marketo.models')


# DeletedCompany confirms the target company is absent.
@dataclass(frozen=True, slots=True)
class DeletedCompany:
    # Deleted is true for both removed and already-absent companies.
    deleted: bool = False


setattr(DeletedCompany, '__module__', 'dex_connectors.adobe_marketo.models')


# GetActivityPagingTokenInput selects the first activity timestamp to read.
@dataclass(frozen=True, slots=True)
class GetActivityPagingTokenInput:
    # SinceDatetime is an RFC 3339 timestamp with a timezone.
    since_datetime: str = _dataclass_field(default='', metadata={'dex_json_name': 'sinceDatetime'})


setattr(GetActivityPagingTokenInput, '__module__', 'dex_connectors.adobe_marketo.models')


# ActivityPagingToken is a Marketo cursor for activity queries.
@dataclass(frozen=True, slots=True)
class ActivityPagingToken:
    # NextPageToken is passed to ListActivities.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})


setattr(ActivityPagingToken, '__module__', 'dex_connectors.adobe_marketo.models')


# ListActivityTypesInput requests all activity types in a subscription.
@dataclass(frozen=True, slots=True)
class ListActivityTypesInput:
    pass


setattr(ListActivityTypesInput, '__module__', 'dex_connectors.adobe_marketo.models')


# ActivityType identifies an activity kind without exposing its attribute schema.
@dataclass(frozen=True, slots=True)
class ActivityType:
    # ID is the Marketo activity type ID.
    id: int = 0
    # Name is the activity type's display name.
    name: str = ''


setattr(ActivityType, '__module__', 'dex_connectors.adobe_marketo.models')


# ActivityTypes contains the subscription's available activity types.
@dataclass(frozen=True, slots=True)
class ActivityTypes:
    # Types contains only IDs and display names.
    types: tuple[ActivityType, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'types', _replace_nil_slices(self.types, 1))


ActivityTypes.__annotations__['types'] = tuple[ActivityType, ...] | None
ActivityTypes.__dataclass_fields__['types'].type = tuple[ActivityType, ...] | None
setattr(ActivityTypes, '__module__', 'dex_connectors.adobe_marketo.models')


# ListActivitiesInput selects one page and up to ten activity types.
@dataclass(frozen=True, slots=True)
class ListActivitiesInput:
    # NextPageToken comes from GetActivityPagingToken or the preceding page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})
    # ActivityTypeIDs contains one to ten IDs from ListActivityTypes.
    activity_type_ids: tuple[int, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'activityTypeIds'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'activity_type_ids', _replace_nil_slices(self.activity_type_ids, 1))


ListActivitiesInput.__annotations__['activity_type_ids'] = tuple[int, ...] | None
ListActivitiesInput.__dataclass_fields__['activity_type_ids'].type = tuple[int, ...] | None
setattr(ListActivitiesInput, '__module__', 'dex_connectors.adobe_marketo.models')


# ActivityMetadata omits provider attributes, form fields, and URL values.
@dataclass(frozen=True, slots=True)
class ActivityMetadata:
    # MarketoGUID uniquely identifies an activity; older responses use the numeric ID.
    marketo_guid: str = _dataclass_field(default='', metadata={'dex_json_name': 'marketoGUID'})
    # LeadID identifies the lead associated with the activity.
    lead_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'leadId'})
    # ActivityTypeID identifies the activity type.
    activity_type_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'activityTypeId'})
    # ActivityDate is the provider timestamp.
    activity_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'activityDate'})


setattr(ActivityMetadata, '__module__', 'dex_connectors.adobe_marketo.models')


# ActivityPage contains safe activity metadata and the next cursor.
@dataclass(frozen=True, slots=True)
class ActivityPage:
    # Activities contains one page of activity metadata.
    activities: tuple[ActivityMetadata, ...] = ()
    # NextPageToken is the cursor for the following page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})
    # MoreResult is true while Marketo has more records in this result set.
    more_result: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'moreResult'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'activities', _replace_nil_slices(self.activities, 1))


ActivityPage.__annotations__['activities'] = tuple[ActivityMetadata, ...] | None
ActivityPage.__dataclass_fields__['activities'].type = tuple[ActivityMetadata, ...] | None
setattr(ActivityPage, '__module__', 'dex_connectors.adobe_marketo.models')


# CreateLeadInput creates one lead using an email as Marketo's deduplication key.
@dataclass(frozen=True, slots=True)
class CreateLeadInput:
    # Email is the lead's exact ASCII email address and is omitted from results.
    email: str = ''
    # FirstName is the lead's first name when supplied.
    first_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName is the lead's last name when supplied.
    last_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})


setattr(CreateLeadInput, '__module__', 'dex_connectors.adobe_marketo.models')


# CreatedLead identifies a lead accepted by Marketo.
@dataclass(frozen=True, slots=True)
class CreatedLead:
    # ID is the Marketo lead ID.
    id: int = 0
    # Status is created.
    status: str = ''


setattr(CreatedLead, '__module__', 'dex_connectors.adobe_marketo.models')


# UpsertLeadByEmailInput creates or updates one lead matched by email.
@dataclass(frozen=True, slots=True)
class UpsertLeadByEmailInput:
    # Email is the exact lookup address and is never returned in the result.
    email: str = ''
    # FirstName replaces the first name when supplied.
    first_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName replaces the last name when supplied.
    last_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})


setattr(UpsertLeadByEmailInput, '__module__', 'dex_connectors.adobe_marketo.models')


# SyncedLead identifies a lead created or updated by Marketo.
@dataclass(frozen=True, slots=True)
class SyncedLead:
    # ID is the Marketo lead ID.
    id: int = 0
    # Status is created or updated.
    status: str = ''


setattr(SyncedLead, '__module__', 'dex_connectors.adobe_marketo.models')


# GetLeadInput selects one non-secret positive Marketo lead ID.
@dataclass(frozen=True, slots=True)
class GetLeadInput:
    # LeadID is the ID shown on a lead detail page or returned by a lead query.
    lead_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'leadId'})


setattr(GetLeadInput, '__module__', 'dex_connectors.adobe_marketo.models')


# LeadProfile contains the selected ID and optional names, excluding email and other fields.
@dataclass(frozen=True, slots=True)
class LeadProfile:
    # ID is the Marketo lead ID.
    id: int = 0
    # FirstName is the lead's first name, or empty when absent.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the lead's last name, or empty when absent.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})


setattr(LeadProfile, '__module__', 'dex_connectors.adobe_marketo.models')


# FindLeadsByEmailInput selects a page of Marketo leads with one exact email.
@dataclass(frozen=True, slots=True)
class FindLeadsByEmailInput:
    # Email is the address to match; it is sent as a query value and excluded from results.
    email: str = ''
    # NextPageToken is an opaque token returned by a previous page; blank starts a search.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})


setattr(FindLeadsByEmailInput, '__module__', 'dex_connectors.adobe_marketo.models')


# LeadProfilesPage contains matching IDs and names without email addresses.
@dataclass(frozen=True, slots=True)
class LeadProfilesPage:
    # Leads contains the matching lead profiles.
    leads: tuple[LeadProfile, ...] = ()
    # NextPageToken selects the next page, or is blank when no more results remain.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'leads', _replace_nil_slices(self.leads, 1))


LeadProfilesPage.__annotations__['leads'] = tuple[LeadProfile, ...] | None
LeadProfilesPage.__dataclass_fields__['leads'].type = tuple[LeadProfile, ...] | None
setattr(LeadProfilesPage, '__module__', 'dex_connectors.adobe_marketo.models')


# UpdateLeadInput replaces selected fields on an existing lead.
@dataclass(frozen=True, slots=True)
class UpdateLeadInput:
    # LeadID is the positive ID of the existing lead.
    lead_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'leadId'})
    # FirstName replaces the first name when supplied.
    first_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName replaces the last name when supplied.
    last_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})


setattr(UpdateLeadInput, '__module__', 'dex_connectors.adobe_marketo.models')


# UpdatedLead identifies an accepted lead update.
@dataclass(frozen=True, slots=True)
class UpdatedLead:
    # ID is the lead ID.
    id: int = 0
    # Status is Marketo's update status.
    status: str = ''


setattr(UpdatedLead, '__module__', 'dex_connectors.adobe_marketo.models')
