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


# GetLeadInput identifies one Creatio lead by UUID.
@dataclass(frozen=True, slots=True)
class GetLeadInput:
    # LeadID is the Lead.Id UUID.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})


setattr(GetLeadInput, '__module__', 'dex_connectors.creatio.models')


# LeadSummary contains the stable identity and name of one Creatio lead.
@dataclass(frozen=True, slots=True)
class LeadSummary:
    # ID is the Lead.Id UUID.
    id: str = ''
    # Name is the lead display name.
    name: str = ''


setattr(LeadSummary, '__module__', 'dex_connectors.creatio.models')


# ListLeadsInput selects one bounded page of Creatio leads.
@dataclass(frozen=True, slots=True)
class ListLeadsInput:
    # PageNumber starts at one; zero selects the first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero selects 20 records.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListLeadsInput, '__module__', 'dex_connectors.creatio.models')


# LeadsPage contains one Creatio OData result page.
@dataclass(frozen=True, slots=True)
class LeadsPage:
    # Leads are the selected public lead fields.
    leads: tuple[LeadSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'leads', _replace_nil_slices(self.leads, 1))


LeadsPage.__annotations__['leads'] = tuple[LeadSummary, ...] | None
LeadsPage.__dataclass_fields__['leads'].type = tuple[LeadSummary, ...] | None
setattr(LeadsPage, '__module__', 'dex_connectors.creatio.models')


# CreateLeadInput supplies a name for a new lead.
@dataclass(frozen=True, slots=True)
class CreateLeadInput:
    # Name is the required full name.
    name: str = ''


setattr(CreateLeadInput, '__module__', 'dex_connectors.creatio.models')


# UpdateLeadInput replaces selected lead fields.
@dataclass(frozen=True, slots=True)
class UpdateLeadInput:
    # LeadID identifies an existing lead.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})
    # Name replaces the full name when set.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateLeadInput, '__module__', 'dex_connectors.creatio.models')


# LeadWriteOutput confirms the target UUID of an update or deletion.
@dataclass(frozen=True, slots=True)
class LeadWriteOutput:
    # ID is the target Lead.Id UUID.
    id: str = ''


setattr(LeadWriteOutput, '__module__', 'dex_connectors.creatio.models')


# DeleteLeadInput identifies a lead to delete.
@dataclass(frozen=True, slots=True)
class DeleteLeadInput:
    # LeadID is the Lead.Id UUID.
    lead_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'leadId'})


setattr(DeleteLeadInput, '__module__', 'dex_connectors.creatio.models')


# GetAccountInput identifies one Creatio account by UUID.
@dataclass(frozen=True, slots=True)
class GetAccountInput:
    # AccountID is the Account.Id UUID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(GetAccountInput, '__module__', 'dex_connectors.creatio.models')


# AccountSummary contains the stable identity and name of one Creatio account.
@dataclass(frozen=True, slots=True)
class AccountSummary:
    # ID is the Account.Id UUID.
    id: str = ''
    # Name is the account display name.
    name: str = ''


setattr(AccountSummary, '__module__', 'dex_connectors.creatio.models')


# ListAccountsInput selects one bounded page of Creatio accounts.
@dataclass(frozen=True, slots=True)
class ListAccountsInput:
    # PageNumber starts at one; zero selects the first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero selects 20 records.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListAccountsInput, '__module__', 'dex_connectors.creatio.models')


# AccountsPage contains one Creatio OData result page.
@dataclass(frozen=True, slots=True)
class AccountsPage:
    # Accounts are the selected public account fields.
    accounts: tuple[AccountSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'accounts', _replace_nil_slices(self.accounts, 1))


AccountsPage.__annotations__['accounts'] = tuple[AccountSummary, ...] | None
AccountsPage.__dataclass_fields__['accounts'].type = tuple[AccountSummary, ...] | None
setattr(AccountsPage, '__module__', 'dex_connectors.creatio.models')


# CreateAccountInput supplies a name for a new account.
@dataclass(frozen=True, slots=True)
class CreateAccountInput:
    # Name is the required full name.
    name: str = ''


setattr(CreateAccountInput, '__module__', 'dex_connectors.creatio.models')


# UpdateAccountInput replaces selected account fields.
@dataclass(frozen=True, slots=True)
class UpdateAccountInput:
    # AccountID identifies an existing account.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Name replaces the full name when set.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateAccountInput, '__module__', 'dex_connectors.creatio.models')


# AccountWriteOutput confirms the target UUID of an update or deletion.
@dataclass(frozen=True, slots=True)
class AccountWriteOutput:
    # ID is the target Account.Id UUID.
    id: str = ''


setattr(AccountWriteOutput, '__module__', 'dex_connectors.creatio.models')


# DeleteAccountInput identifies a account to delete.
@dataclass(frozen=True, slots=True)
class DeleteAccountInput:
    # AccountID is the Account.Id UUID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(DeleteAccountInput, '__module__', 'dex_connectors.creatio.models')


# GetOpportunityInput identifies one Creatio opportunity by UUID.
@dataclass(frozen=True, slots=True)
class GetOpportunityInput:
    # OpportunityID is the Opportunity.Id UUID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})


setattr(GetOpportunityInput, '__module__', 'dex_connectors.creatio.models')


# OpportunitySummary contains the stable identity and name of one Creatio opportunity.
@dataclass(frozen=True, slots=True)
class OpportunitySummary:
    # ID is the Opportunity.Id UUID.
    id: str = ''
    # Name is the opportunity display name.
    name: str = ''


setattr(OpportunitySummary, '__module__', 'dex_connectors.creatio.models')


# ListOpportunitiesInput selects one bounded page of Creatio opportunities.
@dataclass(frozen=True, slots=True)
class ListOpportunitiesInput:
    # PageNumber starts at one; zero selects the first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero selects 20 records.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListOpportunitiesInput, '__module__', 'dex_connectors.creatio.models')


# OpportunitiesPage contains one Creatio OData result page.
@dataclass(frozen=True, slots=True)
class OpportunitiesPage:
    # Opportunities are the selected public opportunity fields.
    opportunities: tuple[OpportunitySummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'opportunities', _replace_nil_slices(self.opportunities, 1))


OpportunitiesPage.__annotations__['opportunities'] = tuple[OpportunitySummary, ...] | None
OpportunitiesPage.__dataclass_fields__['opportunities'].type = tuple[OpportunitySummary, ...] | None
setattr(OpportunitiesPage, '__module__', 'dex_connectors.creatio.models')


# CreateOpportunityInput supplies the required deal and relationship fields.
@dataclass(frozen=True, slots=True)
class CreateOpportunityInput:
    # Name is the required full name.
    name: str = ''
    # ContactID is the buyer Contact.Id UUID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # AccountID is the buyer Account.Id UUID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # OwnerID is the responsible Contact.Id UUID.
    owner_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'ownerId'})


setattr(CreateOpportunityInput, '__module__', 'dex_connectors.creatio.models')


# UpdateOpportunityInput replaces selected opportunity fields.
@dataclass(frozen=True, slots=True)
class UpdateOpportunityInput:
    # OpportunityID identifies an existing opportunity.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})
    # Name replaces the full name when set.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # ContactID replaces the buyer contact UUID when set.
    contact_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'contactId', 'dex_json_omit_default': True})
    # AccountID replaces the buyer account UUID when set.
    account_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'accountId', 'dex_json_omit_default': True})
    # OwnerID replaces the responsible contact UUID when set.
    owner_id: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'ownerId', 'dex_json_omit_default': True})


setattr(UpdateOpportunityInput, '__module__', 'dex_connectors.creatio.models')


# OpportunityWriteOutput confirms the target UUID of an update or deletion.
@dataclass(frozen=True, slots=True)
class OpportunityWriteOutput:
    # ID is the target Opportunity.Id UUID.
    id: str = ''


setattr(OpportunityWriteOutput, '__module__', 'dex_connectors.creatio.models')


# DeleteOpportunityInput identifies a opportunity to delete.
@dataclass(frozen=True, slots=True)
class DeleteOpportunityInput:
    # OpportunityID is the Opportunity.Id UUID.
    opportunity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'opportunityId'})


setattr(DeleteOpportunityInput, '__module__', 'dex_connectors.creatio.models')


# GetActivityInput identifies one Creatio activity by UUID.
@dataclass(frozen=True, slots=True)
class GetActivityInput:
    # ActivityID is the Activity.Id UUID.
    activity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'activityId'})


setattr(GetActivityInput, '__module__', 'dex_connectors.creatio.models')


# ActivitySummary contains the stable identity and title of one Creatio activity.
@dataclass(frozen=True, slots=True)
class ActivitySummary:
    # ID is the Activity.Id UUID.
    id: str = ''
    # Title is the activity display title.
    title: str = ''


setattr(ActivitySummary, '__module__', 'dex_connectors.creatio.models')


# ListActivitiesInput selects one bounded page of Creatio activities.
@dataclass(frozen=True, slots=True)
class ListActivitiesInput:
    # PageNumber starts at one; zero selects the first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero selects 20 records.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListActivitiesInput, '__module__', 'dex_connectors.creatio.models')


# ActivitiesPage contains one Creatio OData result page.
@dataclass(frozen=True, slots=True)
class ActivitiesPage:
    # Activities are the selected public activity fields.
    activities: tuple[ActivitySummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'activities', _replace_nil_slices(self.activities, 1))


ActivitiesPage.__annotations__['activities'] = tuple[ActivitySummary, ...] | None
ActivitiesPage.__dataclass_fields__['activities'].type = tuple[ActivitySummary, ...] | None
setattr(ActivitiesPage, '__module__', 'dex_connectors.creatio.models')


# CreateActivityInput supplies a title and schedule for a new activity.
@dataclass(frozen=True, slots=True)
class CreateActivityInput:
    # Title is the required full title.
    title: str = ''
    # Start is the RFC3339 start time.
    start: str = ''
    # Due is the RFC3339 end time, later than Start.
    due: str = ''


setattr(CreateActivityInput, '__module__', 'dex_connectors.creatio.models')


# UpdateActivityInput replaces selected activity fields.
@dataclass(frozen=True, slots=True)
class UpdateActivityInput:
    # ActivityID identifies an existing activity.
    activity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'activityId'})
    # Title replaces the full title when set.
    title: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Start replaces the RFC3339 start time when set.
    start: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Due replaces the RFC3339 end time when set.
    due: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateActivityInput, '__module__', 'dex_connectors.creatio.models')


# ActivityWriteOutput confirms the target UUID of an update or deletion.
@dataclass(frozen=True, slots=True)
class ActivityWriteOutput:
    # ID is the target Activity.Id UUID.
    id: str = ''


setattr(ActivityWriteOutput, '__module__', 'dex_connectors.creatio.models')


# DeleteActivityInput identifies an activity to delete.
@dataclass(frozen=True, slots=True)
class DeleteActivityInput:
    # ActivityID is the Activity.Id UUID.
    activity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'activityId'})


setattr(DeleteActivityInput, '__module__', 'dex_connectors.creatio.models')


# GetContactInput identifies one Creatio contact by UUID.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    # ContactID is the Contact.Id value from the Creatio Contacts page or OData.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(GetContactInput, '__module__', 'dex_connectors.creatio.models')


# ContactSummary contains selected Creatio contact fields.
@dataclass(frozen=True, slots=True)
class ContactSummary:
    # ID is the stable Contact.Id UUID.
    id: str = ''
    # Name is the contact's displayed full name.
    name: str = ''
    # Email is the contact email, or blank when absent.
    email: str = ''


setattr(ContactSummary, '__module__', 'dex_connectors.creatio.models')


# ListContactsInput selects one bounded page of Creatio contacts.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    # PageNumber starts at one; zero selects the first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 through 200; zero selects 20 records.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListContactsInput, '__module__', 'dex_connectors.creatio.models')


# ContactsPage contains one Creatio OData result page.
@dataclass(frozen=True, slots=True)
class ContactsPage:
    # Contacts are the selected public contact fields.
    contacts: tuple[ContactSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contacts', _replace_nil_slices(self.contacts, 1))


ContactsPage.__annotations__['contacts'] = tuple[ContactSummary, ...] | None
ContactsPage.__dataclass_fields__['contacts'].type = tuple[ContactSummary, ...] | None
setattr(ContactsPage, '__module__', 'dex_connectors.creatio.models')


# CreateContactInput supplies a name and email for a new contact.
@dataclass(frozen=True, slots=True)
class CreateContactInput:
    # Name is the required full name.
    name: str = ''
    # Email is an optional address used for read-back after an unknown outcome.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateContactInput, '__module__', 'dex_connectors.creatio.models')


# UpdateContactInput replaces selected contact fields.
@dataclass(frozen=True, slots=True)
class UpdateContactInput:
    # ContactID identifies an existing contact.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    # Name replaces the full name when set.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Email replaces the email when set; an empty string clears it.
    email: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateContactInput, '__module__', 'dex_connectors.creatio.models')


# ContactWriteOutput confirms the target UUID of an update or deletion.
@dataclass(frozen=True, slots=True)
class ContactWriteOutput:
    # ID is the target Contact.Id UUID.
    id: str = ''


setattr(ContactWriteOutput, '__module__', 'dex_connectors.creatio.models')


# DeleteContactInput identifies a contact to delete.
@dataclass(frozen=True, slots=True)
class DeleteContactInput:
    # ContactID is the Contact.Id UUID.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(DeleteContactInput, '__module__', 'dex_connectors.creatio.models')
