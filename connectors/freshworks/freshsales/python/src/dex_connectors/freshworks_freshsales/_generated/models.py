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


# ListContactViewsInput selects the visible Freshsales contact views.
@dataclass(frozen=True, slots=True)
class ListContactViewsInput:
    pass


setattr(ListContactViewsInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# ContactViewMetadata identifies one Freshsales contact view.
@dataclass(frozen=True, slots=True)
class ContactViewMetadata:
    # ID is the stable view identifier used by the contacts view API.
    id: int = 0
    # Name is the label shown in Freshsales.
    name: str = ''


setattr(ContactViewMetadata, '__module__', 'dex_connectors.freshworks_freshsales.models')


# ContactViews contains the contact views visible to the API user.
@dataclass(frozen=True, slots=True)
class ContactViews:
    # Views contains IDs and names without filter internals.
    views: tuple[ContactViewMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'views', _replace_nil_slices(self.views, 1))


ContactViews.__annotations__['views'] = tuple[ContactViewMetadata, ...] | None
ContactViews.__dataclass_fields__['views'].type = tuple[ContactViewMetadata, ...] | None
setattr(ContactViews, '__module__', 'dex_connectors.freshworks_freshsales.models')


# GetContactInput selects one Freshsales contact by numeric ID.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    # ContactID is the decimal ID shown by Freshsales and its API.
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(GetContactInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# ContactMetadata contains contact identity without custom fields or links.
@dataclass(frozen=True, slots=True)
class ContactMetadata:
    # ID is the stable Freshsales contact identifier.
    id: int = 0
    # FirstName is the contact's given name when available.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the contact's family name when available.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # EmailAddress is the contact's email address when available.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress'})


setattr(ContactMetadata, '__module__', 'dex_connectors.freshworks_freshsales.models')


# ListContactsInput selects a one-based page from a Freshsales contact view.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    view_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'viewId'})
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListContactsInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# ContactsPage contains one page of contact identities and the provider total.
@dataclass(frozen=True, slots=True)
class ContactsPage:
    contacts: tuple[ContactMetadata, ...] = ()
    page: int = 0
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contacts', _replace_nil_slices(self.contacts, 1))


ContactsPage.__annotations__['contacts'] = tuple[ContactMetadata, ...] | None
ContactsPage.__dataclass_fields__['contacts'].type = tuple[ContactMetadata, ...] | None
setattr(ContactsPage, '__module__', 'dex_connectors.freshworks_freshsales.models')


# CreateContactInput contains the contact names and optional email.
@dataclass(frozen=True, slots=True)
class CreateContactInput:
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})


setattr(CreateContactInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# UpdateContactInput replaces a contact's first and last names.
@dataclass(frozen=True, slots=True)
class UpdateContactInput:
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})


setattr(UpdateContactInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# DeleteContactInput identifies the contact to remove.
@dataclass(frozen=True, slots=True)
class DeleteContactInput:
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})


setattr(DeleteContactInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# DeletedContact confirms that a contact ID is absent.
@dataclass(frozen=True, slots=True)
class DeletedContact:
    contact_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'contactId'})
    deleted: bool = False


setattr(DeletedContact, '__module__', 'dex_connectors.freshworks_freshsales.models')


# ListAccountViewsInput requests accessible sales account views.
@dataclass(frozen=True, slots=True)
class ListAccountViewsInput:
    pass


setattr(ListAccountViewsInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# CRMViewMetadata identifies a provider filter view.
@dataclass(frozen=True, slots=True)
class CRMViewMetadata:
    id: int = 0
    name: str = ''


setattr(CRMViewMetadata, '__module__', 'dex_connectors.freshworks_freshsales.models')


# CRMViews lists provider filter views.
@dataclass(frozen=True, slots=True)
class CRMViews:
    views: tuple[CRMViewMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'views', _replace_nil_slices(self.views, 1))


CRMViews.__annotations__['views'] = tuple[CRMViewMetadata, ...] | None
CRMViews.__dataclass_fields__['views'].type = tuple[CRMViewMetadata, ...] | None
setattr(CRMViews, '__module__', 'dex_connectors.freshworks_freshsales.models')


# GetAccountInput identifies one sales account.
@dataclass(frozen=True, slots=True)
class GetAccountInput:
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(GetAccountInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# CRMRecordMetadata contains a sales account or deal identity and name.
@dataclass(frozen=True, slots=True)
class CRMRecordMetadata:
    id: int = 0
    name: str = ''


setattr(CRMRecordMetadata, '__module__', 'dex_connectors.freshworks_freshsales.models')


# ListAccountsInput selects a one-based page of a sales account view.
@dataclass(frozen=True, slots=True)
class ListAccountsInput:
    view_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'viewId'})
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListAccountsInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# CRMRecordsPage contains one page of sales accounts or deals.
@dataclass(frozen=True, slots=True)
class CRMRecordsPage:
    records: tuple[CRMRecordMetadata, ...] = ()
    page: int = 0
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'records', _replace_nil_slices(self.records, 1))


CRMRecordsPage.__annotations__['records'] = tuple[CRMRecordMetadata, ...] | None
CRMRecordsPage.__dataclass_fields__['records'].type = tuple[CRMRecordMetadata, ...] | None
setattr(CRMRecordsPage, '__module__', 'dex_connectors.freshworks_freshsales.models')


# CreateAccountInput names one new sales account.
@dataclass(frozen=True, slots=True)
class CreateAccountInput:
    name: str = ''


setattr(CreateAccountInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# UpdateAccountInput replaces one sales account name.
@dataclass(frozen=True, slots=True)
class UpdateAccountInput:
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    name: str = ''


setattr(UpdateAccountInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# DeleteAccountInput identifies the sales account to delete.
@dataclass(frozen=True, slots=True)
class DeleteAccountInput:
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(DeleteAccountInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# DeletedCRMRecord confirms a sales account or deal ID is absent.
@dataclass(frozen=True, slots=True)
class DeletedCRMRecord:
    id: int = 0
    deleted: bool = False


setattr(DeletedCRMRecord, '__module__', 'dex_connectors.freshworks_freshsales.models')


# ListDealViewsInput requests accessible deal views.
@dataclass(frozen=True, slots=True)
class ListDealViewsInput:
    pass


setattr(ListDealViewsInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# GetDealInput identifies one deal.
@dataclass(frozen=True, slots=True)
class GetDealInput:
    deal_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dealId'})


setattr(GetDealInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# ListDealsInput selects a one-based page of a deal view.
@dataclass(frozen=True, slots=True)
class ListDealsInput:
    view_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'viewId'})
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListDealsInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# CreateDealInput names a deal, its decimal amount, and its existing sales account.
@dataclass(frozen=True, slots=True)
class CreateDealInput:
    name: str = ''
    amount: str = ''
    sales_account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'salesAccountId'})


setattr(CreateDealInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# UpdateDealInput replaces one deal name.
@dataclass(frozen=True, slots=True)
class UpdateDealInput:
    deal_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dealId'})
    name: str = ''


setattr(UpdateDealInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# DeleteDealInput identifies the deal to delete.
@dataclass(frozen=True, slots=True)
class DeleteDealInput:
    deal_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dealId'})


setattr(DeleteDealInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# CreateNoteInput attaches text to a contact, sales account, or deal.
@dataclass(frozen=True, slots=True)
class CreateNoteInput:
    description: str = ''
    target_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'targetType'})
    target_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'targetId'})


setattr(CreateNoteInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# NoteMetadata contains a note identity and text.
@dataclass(frozen=True, slots=True)
class NoteMetadata:
    id: int = 0
    description: str = ''


setattr(NoteMetadata, '__module__', 'dex_connectors.freshworks_freshsales.models')


# UpdateNoteInput replaces text on an existing note.
@dataclass(frozen=True, slots=True)
class UpdateNoteInput:
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})
    description: str = ''


setattr(UpdateNoteInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# DeleteNoteInput identifies a note to delete.
@dataclass(frozen=True, slots=True)
class DeleteNoteInput:
    note_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'noteId'})


setattr(DeleteNoteInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# GetAppointmentInput identifies one appointment.
@dataclass(frozen=True, slots=True)
class GetAppointmentInput:
    appointment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'appointmentId'})


setattr(GetAppointmentInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# AppointmentMetadata contains the provider identity and scheduled time range.
@dataclass(frozen=True, slots=True)
class AppointmentMetadata:
    id: int = 0
    title: str = ''
    from_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromDate'})
    end_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'endDate'})


setattr(AppointmentMetadata, '__module__', 'dex_connectors.freshworks_freshsales.models')


# ListAppointmentsInput selects open or completed appointments and a one-based page.
@dataclass(frozen=True, slots=True)
class ListAppointmentsInput:
    filter: str = ''
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListAppointmentsInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# AppointmentPage contains one filtered page and the provider total.
@dataclass(frozen=True, slots=True)
class AppointmentPage:
    appointments: tuple[AppointmentMetadata, ...] = ()
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'appointments', _replace_nil_slices(self.appointments, 1))


AppointmentPage.__annotations__['appointments'] = tuple[AppointmentMetadata, ...] | None
AppointmentPage.__dataclass_fields__['appointments'].type = tuple[AppointmentMetadata, ...] | None
setattr(AppointmentPage, '__module__', 'dex_connectors.freshworks_freshsales.models')


# CreateAppointmentInput schedules a titled appointment for a CRM record.
@dataclass(frozen=True, slots=True)
class CreateAppointmentInput:
    title: str = ''
    from_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromDate'})
    end_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'endDate'})
    target_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'targetType'})
    target_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'targetId'})


setattr(CreateAppointmentInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# UpdateAppointmentInput replaces an appointment title.
@dataclass(frozen=True, slots=True)
class UpdateAppointmentInput:
    appointment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'appointmentId'})
    title: str = ''


setattr(UpdateAppointmentInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# DeleteAppointmentInput identifies an appointment to delete.
@dataclass(frozen=True, slots=True)
class DeleteAppointmentInput:
    appointment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'appointmentId'})


setattr(DeleteAppointmentInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# GetSalesActivityInput identifies one sales activity.
@dataclass(frozen=True, slots=True)
class GetSalesActivityInput:
    sales_activity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'salesActivityId'})


setattr(GetSalesActivityInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# SalesActivityMetadata contains the provider identity and scheduled time range.
@dataclass(frozen=True, slots=True)
class SalesActivityMetadata:
    id: int = 0
    title: str = ''
    start_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'startDate'})
    end_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'endDate'})


setattr(SalesActivityMetadata, '__module__', 'dex_connectors.freshworks_freshsales.models')


# ListSalesActivitiesInput selects a one-based page.
@dataclass(frozen=True, slots=True)
class ListSalesActivitiesInput:
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListSalesActivitiesInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# SalesActivityPage contains one page and the provider total.
@dataclass(frozen=True, slots=True)
class SalesActivityPage:
    activities: tuple[SalesActivityMetadata, ...] = ()
    total: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'activities', _replace_nil_slices(self.activities, 1))


SalesActivityPage.__annotations__['activities'] = tuple[SalesActivityMetadata, ...] | None
SalesActivityPage.__dataclass_fields__['activities'].type = tuple[SalesActivityMetadata, ...] | None
setattr(SalesActivityPage, '__module__', 'dex_connectors.freshworks_freshsales.models')


# CreateSalesActivityInput schedules a titled sales activity for a CRM record.
@dataclass(frozen=True, slots=True)
class CreateSalesActivityInput:
    title: str = ''
    start_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'startDate'})
    end_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'endDate'})
    target_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'targetType'})
    target_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'targetId'})
    owner_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'ownerId'})
    activity_type_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'activityTypeId'})


setattr(CreateSalesActivityInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# UpdateSalesActivityInput replaces a sales activity title.
@dataclass(frozen=True, slots=True)
class UpdateSalesActivityInput:
    sales_activity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'salesActivityId'})
    title: str = ''


setattr(UpdateSalesActivityInput, '__module__', 'dex_connectors.freshworks_freshsales.models')


# DeleteSalesActivityInput identifies a sales activity to delete.
@dataclass(frozen=True, slots=True)
class DeleteSalesActivityInput:
    sales_activity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'salesActivityId'})


setattr(DeleteSalesActivityInput, '__module__', 'dex_connectors.freshworks_freshsales.models')
