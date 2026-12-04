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


# GetCompanyInput selects the company for the connected Harvest account.
@dataclass(frozen=True, slots=True)
class GetCompanyInput:
    pass


setattr(GetCompanyInput, '__module__', 'dex_connectors.harvest.models')


# CompanyRecord contains the account's company settings.
@dataclass(frozen=True, slots=True)
class CompanyRecord:
    # Name is the company name.
    name: str = ''
    # FullDomain is the Harvest account's domain.
    full_domain: str = _dataclass_field(default='', metadata={'dex_json_name': 'fullDomain'})
    # IsActive reports whether the company is active.
    is_active: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isActive'})
    # WantsTimestampTimers identifies the account's timer style.
    wants_timestamp_timers: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'wantsTimestampTimers'})
    # WeeklyCapacitySeconds is the company's weekly capacity in seconds.
    weekly_capacity_seconds: int = _dataclass_field(default=0, metadata={'dex_json_name': 'weeklyCapacitySeconds'})


setattr(CompanyRecord, '__module__', 'dex_connectors.harvest.models')


# ListClientsInput selects one cursor-paginated page of Harvest clients.
@dataclass(frozen=True, slots=True)
class ListClientsInput:
    # Cursor is the opaque cursor from the previous page; blank starts a listing.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PerPage is the page size, from 1 through 2000; zero uses 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListClientsInput, '__module__', 'dex_connectors.harvest.models')


# ClientRecord is the public identity and editable details of a Harvest client.
@dataclass(frozen=True, slots=True)
class ClientRecord:
    # ID is assigned by Harvest.
    id: int = 0
    # Name is the client display name.
    name: str = ''
    # IsActive reports whether the client is active rather than archived.
    is_active: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isActive'})
    # Address is the optional physical or mailing address.
    address: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Currency is the client's ISO currency code.
    currency: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ClientRecord, '__module__', 'dex_connectors.harvest.models')


# ClientPage contains one page of clients and its next cursor.
@dataclass(frozen=True, slots=True)
class ClientPage:
    # Clients are returned in Harvest's creation-date order.
    clients: tuple[ClientRecord, ...] = ()
    # NextCursor is blank on the final page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'clients', _replace_nil_slices(self.clients, 1))


ClientPage.__annotations__['clients'] = tuple[ClientRecord, ...] | None
ClientPage.__dataclass_fields__['clients'].type = tuple[ClientRecord, ...] | None
setattr(ClientPage, '__module__', 'dex_connectors.harvest.models')


# GetClientInput identifies a client by its positive Harvest ID.
@dataclass(frozen=True, slots=True)
class GetClientInput:
    # ID is the client ID in Harvest.
    id: int = 0


setattr(GetClientInput, '__module__', 'dex_connectors.harvest.models')


# ListContactsInput selects a page of Harvest client contacts.
@dataclass(frozen=True, slots=True)
class ListContactsInput:
    # ClientID optionally restricts results to one client.
    client_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'clientId', 'dex_json_omit_default': True})
    # Cursor is the opaque cursor returned by the prior page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PerPage is from 1 to 2000; zero uses 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListContactsInput, '__module__', 'dex_connectors.harvest.models')


# ContactRecord is a Harvest client contact.
@dataclass(frozen=True, slots=True)
class ContactRecord:
    # ID is assigned by Harvest.
    id: int = 0
    # ClientID identifies the owning client.
    client_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'clientId'})
    # FirstName is the contact's given name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the contact's family name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # Email is the optional contact email.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ContactRecord, '__module__', 'dex_connectors.harvest.models')


# ContactPage contains one page of contacts and its next cursor.
@dataclass(frozen=True, slots=True)
class ContactPage:
    # Contacts are the records in this page.
    contacts: tuple[ContactRecord, ...] = ()
    # NextCursor is blank for the final page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'contacts', _replace_nil_slices(self.contacts, 1))


ContactPage.__annotations__['contacts'] = tuple[ContactRecord, ...] | None
ContactPage.__dataclass_fields__['contacts'].type = tuple[ContactRecord, ...] | None
setattr(ContactPage, '__module__', 'dex_connectors.harvest.models')


# GetContactInput identifies a Harvest contact.
@dataclass(frozen=True, slots=True)
class GetContactInput:
    id: int = 0


setattr(GetContactInput, '__module__', 'dex_connectors.harvest.models')


# ListTasksInput selects one cursor-paginated page of tasks.
@dataclass(frozen=True, slots=True)
class ListTasksInput:
    # Cursor is the opaque cursor returned by the prior page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PerPage is from 1 to 2000; zero uses 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # IsActive optionally filters by active state.
    is_active: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isActive', 'dex_json_omit_default': True})


setattr(ListTasksInput, '__module__', 'dex_connectors.harvest.models')


# TaskRecord is a Harvest task and its project defaults.
@dataclass(frozen=True, slots=True)
class TaskRecord:
    # ID is assigned by Harvest.
    id: int = 0
    # Name is the task label.
    name: str = ''
    # BillableByDefault is the default billable state.
    billable_by_default: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'billableByDefault'})
    # DefaultHourlyRate is the rate in the account currency.
    default_hourly_rate: float = _dataclass_field(default=0.0, metadata={'dex_json_name': 'defaultHourlyRate'})
    # IsDefault controls automatic assignment to new projects.
    is_default: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isDefault'})
    # IsActive reports whether the task is active.
    is_active: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isActive'})


setattr(TaskRecord, '__module__', 'dex_connectors.harvest.models')


# TaskPage contains a task page and cursor.
@dataclass(frozen=True, slots=True)
class TaskPage:
    # Tasks are the records in this page.
    tasks: tuple[TaskRecord, ...] = ()
    # NextCursor is blank on the final page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tasks', _replace_nil_slices(self.tasks, 1))


TaskPage.__annotations__['tasks'] = tuple[TaskRecord, ...] | None
TaskPage.__dataclass_fields__['tasks'].type = tuple[TaskRecord, ...] | None
setattr(TaskPage, '__module__', 'dex_connectors.harvest.models')


# GetTaskInput identifies a task by its Harvest ID.
@dataclass(frozen=True, slots=True)
class GetTaskInput:
    id: int = 0


setattr(GetTaskInput, '__module__', 'dex_connectors.harvest.models')


# ListInvoicesInput selects one cursor-paginated invoice page.
@dataclass(frozen=True, slots=True)
class ListInvoicesInput:
    # Cursor is the opaque cursor returned by the prior page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PerPage is from 1 to 2000; zero uses 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # ClientID optionally restricts invoices to one client.
    client_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'clientId', 'dex_json_omit_default': True})
    # State optionally selects draft, open, paid, or closed invoices.
    state: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListInvoicesInput, '__module__', 'dex_connectors.harvest.models')


# InvoiceRecord contains summary fields for a Harvest invoice.
@dataclass(frozen=True, slots=True)
class InvoiceRecord:
    # ID is assigned by Harvest.
    id: int = 0
    # ClientID identifies the billed client.
    client_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'clientId'})
    # Number is the invoice number.
    number: str = ''
    # Subject is the invoice subject.
    subject: str = ''
    # State is draft, open, paid, or closed.
    state: str = ''
    # Amount is the invoice total in its currency.
    amount: float = 0.0
    # DueAmount is the unpaid amount in its currency.
    due_amount: float = _dataclass_field(default=0.0, metadata={'dex_json_name': 'dueAmount'})
    # IssueDate is the issue date in YYYY-MM-DD form.
    issue_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'issueDate'})
    # DueDate is the due date in YYYY-MM-DD form.
    due_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'dueDate'})


setattr(InvoiceRecord, '__module__', 'dex_connectors.harvest.models')


# InvoicePage contains one invoice page and its next cursor.
@dataclass(frozen=True, slots=True)
class InvoicePage:
    # Invoices are the records in this page.
    invoices: tuple[InvoiceRecord, ...] = ()
    # NextCursor is blank on the final page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'invoices', _replace_nil_slices(self.invoices, 1))


InvoicePage.__annotations__['invoices'] = tuple[InvoiceRecord, ...] | None
InvoicePage.__dataclass_fields__['invoices'].type = tuple[InvoiceRecord, ...] | None
setattr(InvoicePage, '__module__', 'dex_connectors.harvest.models')


# GetInvoiceInput identifies an invoice by its Harvest ID.
@dataclass(frozen=True, slots=True)
class GetInvoiceInput:
    id: int = 0


setattr(GetInvoiceInput, '__module__', 'dex_connectors.harvest.models')


# ListExpensesInput selects one cursor-paginated expense page.
@dataclass(frozen=True, slots=True)
class ListExpensesInput:
    # Cursor is the opaque cursor returned by the prior page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PerPage is from 1 to 2000; zero uses 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # ProjectID optionally filters by project.
    project_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'projectId', 'dex_json_omit_default': True})


setattr(ListExpensesInput, '__module__', 'dex_connectors.harvest.models')


# ExpenseRecord summarizes a Harvest expense.
@dataclass(frozen=True, slots=True)
class ExpenseRecord:
    # ID is assigned by Harvest.
    id: int = 0
    # ProjectID identifies the charged project.
    project_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'projectId'})
    # CategoryID identifies the expense category.
    category_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'categoryId'})
    # Notes describe the expense.
    notes: str = ''
    # TotalCost is the cost in the client's currency.
    total_cost: float = _dataclass_field(default=0.0, metadata={'dex_json_name': 'totalCost'})
    # SpentDate is the date the expense occurred.
    spent_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'spentDate'})
    # Billable reports whether the expense is billable.
    billable: bool = False


setattr(ExpenseRecord, '__module__', 'dex_connectors.harvest.models')


# ExpensePage contains one expense page and its next cursor.
@dataclass(frozen=True, slots=True)
class ExpensePage:
    # Expenses are the records in this page.
    expenses: tuple[ExpenseRecord, ...] = ()
    # NextCursor is blank on the final page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'expenses', _replace_nil_slices(self.expenses, 1))


ExpensePage.__annotations__['expenses'] = tuple[ExpenseRecord, ...] | None
ExpensePage.__dataclass_fields__['expenses'].type = tuple[ExpenseRecord, ...] | None
setattr(ExpensePage, '__module__', 'dex_connectors.harvest.models')


# GetExpenseInput identifies an expense by Harvest ID.
@dataclass(frozen=True, slots=True)
class GetExpenseInput:
    id: int = 0


setattr(GetExpenseInput, '__module__', 'dex_connectors.harvest.models')


# ListEstimatesInput selects one cursor-paginated estimate page.
@dataclass(frozen=True, slots=True)
class ListEstimatesInput:
    # Cursor is the opaque cursor returned by the prior page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PerPage is from 1 to 2000; zero uses 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # ClientID optionally restricts estimates to one client.
    client_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'clientId', 'dex_json_omit_default': True})
    # State optionally selects draft, sent, accepted, or declined estimates.
    state: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListEstimatesInput, '__module__', 'dex_connectors.harvest.models')


# EstimateRecord contains summary fields for a Harvest estimate.
@dataclass(frozen=True, slots=True)
class EstimateRecord:
    # ID is assigned by Harvest.
    id: int = 0
    # ClientID identifies the quoted client.
    client_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'clientId'})
    # Number is the estimate number.
    number: str = ''
    # Subject is the estimate subject.
    subject: str = ''
    # State is draft, sent, accepted, or declined.
    state: str = ''
    # Amount is the estimate total in its currency.
    amount: float = 0.0
    # IssueDate is the issue date in YYYY-MM-DD form.
    issue_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'issueDate'})


setattr(EstimateRecord, '__module__', 'dex_connectors.harvest.models')


# EstimatePage contains one estimate page and its next cursor.
@dataclass(frozen=True, slots=True)
class EstimatePage:
    # Estimates are the records in this page.
    estimates: tuple[EstimateRecord, ...] = ()
    # NextCursor is blank on the final page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'estimates', _replace_nil_slices(self.estimates, 1))


EstimatePage.__annotations__['estimates'] = tuple[EstimateRecord, ...] | None
EstimatePage.__dataclass_fields__['estimates'].type = tuple[EstimateRecord, ...] | None
setattr(EstimatePage, '__module__', 'dex_connectors.harvest.models')


# GetEstimateInput identifies an estimate by Harvest ID.
@dataclass(frozen=True, slots=True)
class GetEstimateInput:
    id: int = 0


setattr(GetEstimateInput, '__module__', 'dex_connectors.harvest.models')


# ListUsersInput selects one cursor-paginated page of Harvest users.
@dataclass(frozen=True, slots=True)
class ListUsersInput:
    # Cursor is the opaque cursor from the previous page; blank starts a listing.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PerPage is the page size, from 1 through 2000; zero uses 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListUsersInput, '__module__', 'dex_connectors.harvest.models')


# UserRecord is a Harvest teammate's identity and active state.
@dataclass(frozen=True, slots=True)
class UserRecord:
    # ID is assigned by Harvest.
    id: int = 0
    # FirstName is the user's first name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the user's last name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # Email is the user's account email address.
    email: str = ''
    # IsActive reports whether the user is active.
    is_active: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isActive'})


setattr(UserRecord, '__module__', 'dex_connectors.harvest.models')


# UserPage contains one page of users and its next cursor.
@dataclass(frozen=True, slots=True)
class UserPage:
    # Users are returned in Harvest's creation-date order.
    users: tuple[UserRecord, ...] = ()
    # NextCursor is blank on the final page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'users', _replace_nil_slices(self.users, 1))


UserPage.__annotations__['users'] = tuple[UserRecord, ...] | None
UserPage.__dataclass_fields__['users'].type = tuple[UserRecord, ...] | None
setattr(UserPage, '__module__', 'dex_connectors.harvest.models')


# GetUserInput identifies one Harvest user.
@dataclass(frozen=True, slots=True)
class GetUserInput:
    # ID is the positive Harvest user ID.
    id: int = 0


setattr(GetUserInput, '__module__', 'dex_connectors.harvest.models')


# GetCurrentUserInput selects the user who owns the connection.
@dataclass(frozen=True, slots=True)
class GetCurrentUserInput:
    pass


setattr(GetCurrentUserInput, '__module__', 'dex_connectors.harvest.models')


# ListProjectsInput selects a Harvest project page; Cursor comes from the prior result.
@dataclass(frozen=True, slots=True)
class ListProjectsInput:
    # Cursor is the opaque token from the prior page; blank selects the first.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PerPage caps records in one page; zero uses 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListProjectsInput, '__module__', 'dex_connectors.harvest.models')


# Project is a Harvest project identity, name, and active state.
@dataclass(frozen=True, slots=True)
class Project:
    # ID is the provider-assigned resource identity.
    id: int = 0
    # Name is the resource display name.
    name: str = ''
    # IsActive reports whether the project is active.
    is_active: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isActive'})


setattr(Project, '__module__', 'dex_connectors.harvest.models')


# ProjectPage contains projects and a cursor for the next page.
@dataclass(frozen=True, slots=True)
class ProjectPage:
    # Projects contains the returned Harvest projects.
    projects: tuple[Project, ...] = ()
    # NextCursor selects the next page; blank means this was the last page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'projects', _replace_nil_slices(self.projects, 1))


ProjectPage.__annotations__['projects'] = tuple[Project, ...] | None
ProjectPage.__dataclass_fields__['projects'].type = tuple[Project, ...] | None
setattr(ProjectPage, '__module__', 'dex_connectors.harvest.models')


# GetTimeEntryInput identifies one Harvest time entry.
@dataclass(frozen=True, slots=True)
class GetTimeEntryInput:
    # ID is the positive time-entry ID.
    id: int = 0


setattr(GetTimeEntryInput, '__module__', 'dex_connectors.harvest.models')


@dataclass(frozen=True, slots=True)
class TimeEntryProject:
    # ID is the provider-assigned resource identity.
    id: int = 0


setattr(TimeEntryProject, '__module__', 'dex_connectors.harvest.models')


# TimeEntry is a tracked-time record with its project identity.
@dataclass(frozen=True, slots=True)
class TimeEntry:
    # ID is the provider-assigned resource identity.
    id: int = 0
    # Project identifies the time entry's Harvest project.
    project: TimeEntryProject = _dataclass_field(default_factory=TimeEntryProject)
    # Hours is the tracked duration in decimal hours.
    hours: float = 0.0
    # SpentDate is the tracked calendar day in YYYY-MM-DD format.
    spent_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'spentDate'})


setattr(TimeEntry, '__module__', 'dex_connectors.harvest.models')


# GetProjectInput identifies one Harvest project.
@dataclass(frozen=True, slots=True)
class GetProjectInput:
    # ID is the positive Harvest project ID.
    id: int = 0


setattr(GetProjectInput, '__module__', 'dex_connectors.harvest.models')


# ListTimeEntriesInput selects a Harvest time-entry page; Cursor comes from the prior result.
@dataclass(frozen=True, slots=True)
class ListTimeEntriesInput:
    # Cursor is the opaque token from the prior page; blank selects the first.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PerPage caps records in one page; zero uses 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})


setattr(ListTimeEntriesInput, '__module__', 'dex_connectors.harvest.models')


# TimeEntryPage contains tracked time and a cursor for the next page.
@dataclass(frozen=True, slots=True)
class TimeEntryPage:
    # TimeEntries contains the returned Harvest time records.
    time_entries: tuple[TimeEntry, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'timeEntries'})
    # NextCursor selects the next page; blank means this was the last page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'time_entries', _replace_nil_slices(self.time_entries, 1))


TimeEntryPage.__annotations__['time_entries'] = tuple[TimeEntry, ...] | None
TimeEntryPage.__dataclass_fields__['time_entries'].type = tuple[TimeEntry, ...] | None
setattr(TimeEntryPage, '__module__', 'dex_connectors.harvest.models')


# DeleteClientInput identifies the client to delete.
@dataclass(frozen=True, slots=True)
class DeleteClientInput:
    # ID is the positive Harvest client ID.
    id: int = 0


setattr(DeleteClientInput, '__module__', 'dex_connectors.harvest.models')


# DeletedClient identifies a client whose deletion Harvest confirmed.
@dataclass(frozen=True, slots=True)
class DeletedClient:
    # ID is the deleted client's Harvest ID.
    id: int = 0


setattr(DeletedClient, '__module__', 'dex_connectors.harvest.models')


# DeleteProjectInput identifies one project for deletion.
@dataclass(frozen=True, slots=True)
class DeleteProjectInput:
    # ID is the positive Harvest project ID.
    id: int = 0


setattr(DeleteProjectInput, '__module__', 'dex_connectors.harvest.models')


# DeletedProject identifies a project whose deletion Harvest confirmed.
@dataclass(frozen=True, slots=True)
class DeletedProject:
    # ID is the deleted Harvest project ID.
    id: int = 0


setattr(DeletedProject, '__module__', 'dex_connectors.harvest.models')


# DeleteTimeEntryInput identifies one time entry for deletion.
@dataclass(frozen=True, slots=True)
class DeleteTimeEntryInput:
    # ID is the positive time-entry ID.
    id: int = 0


setattr(DeleteTimeEntryInput, '__module__', 'dex_connectors.harvest.models')


# DeletedTimeEntry identifies a time entry whose deletion Harvest confirmed.
@dataclass(frozen=True, slots=True)
class DeletedTimeEntry:
    # ID is the deleted Harvest time-entry ID.
    id: int = 0


setattr(DeletedTimeEntry, '__module__', 'dex_connectors.harvest.models')


# DeletedTimeEntryExternalReference identifies a cleared external reference.
@dataclass(frozen=True, slots=True)
class DeletedTimeEntryExternalReference:
    # ID is the Harvest time-entry ID.
    id: int = 0


setattr(DeletedTimeEntryExternalReference, '__module__', 'dex_connectors.harvest.models')


# DeleteUserInput identifies one user for deletion.
@dataclass(frozen=True, slots=True)
class DeleteUserInput:
    # ID is the positive Harvest user ID.
    id: int = 0


setattr(DeleteUserInput, '__module__', 'dex_connectors.harvest.models')


# DeletedUser identifies a user whose deletion Harvest confirmed.
@dataclass(frozen=True, slots=True)
class DeletedUser:
    # ID is the deleted Harvest user ID.
    id: int = 0


setattr(DeletedUser, '__module__', 'dex_connectors.harvest.models')


# DeleteContactInput identifies a contact to delete.
@dataclass(frozen=True, slots=True)
class DeleteContactInput:
    id: int = 0


setattr(DeleteContactInput, '__module__', 'dex_connectors.harvest.models')


# DeletedContact identifies a deleted contact.
@dataclass(frozen=True, slots=True)
class DeletedContact:
    id: int = 0


setattr(DeletedContact, '__module__', 'dex_connectors.harvest.models')


# DeleteTaskInput identifies a task to delete.
@dataclass(frozen=True, slots=True)
class DeleteTaskInput:
    id: int = 0


setattr(DeleteTaskInput, '__module__', 'dex_connectors.harvest.models')


# DeletedTask identifies a deleted task.
@dataclass(frozen=True, slots=True)
class DeletedTask:
    id: int = 0


setattr(DeletedTask, '__module__', 'dex_connectors.harvest.models')


# DeleteInvoiceInput identifies an invoice to delete.
@dataclass(frozen=True, slots=True)
class DeleteInvoiceInput:
    id: int = 0


setattr(DeleteInvoiceInput, '__module__', 'dex_connectors.harvest.models')


# DeletedInvoice identifies a deleted invoice.
@dataclass(frozen=True, slots=True)
class DeletedInvoice:
    id: int = 0


setattr(DeletedInvoice, '__module__', 'dex_connectors.harvest.models')


# DeleteExpenseInput identifies an expense to delete.
@dataclass(frozen=True, slots=True)
class DeleteExpenseInput:
    id: int = 0


setattr(DeleteExpenseInput, '__module__', 'dex_connectors.harvest.models')


# DeletedExpense identifies a deleted expense.
@dataclass(frozen=True, slots=True)
class DeletedExpense:
    id: int = 0


setattr(DeletedExpense, '__module__', 'dex_connectors.harvest.models')


# DeleteEstimateInput identifies an estimate to delete.
@dataclass(frozen=True, slots=True)
class DeleteEstimateInput:
    id: int = 0


setattr(DeleteEstimateInput, '__module__', 'dex_connectors.harvest.models')


# DeletedEstimate identifies a deleted estimate.
@dataclass(frozen=True, slots=True)
class DeletedEstimate:
    id: int = 0


setattr(DeletedEstimate, '__module__', 'dex_connectors.harvest.models')


# UpdateClientInput identifies a client and the absolute values to set.
@dataclass(frozen=True, slots=True)
class UpdateClientInput:
    # ID is the positive Harvest client ID.
    id: int = 0
    # Name replaces the display name when supplied.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # IsActive sets the active or archived state when supplied.
    is_active: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isActive', 'dex_json_omit_default': True})
    # Address replaces the address when supplied; empty clears it.
    address: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Currency replaces the ISO 4217 currency when supplied.
    currency: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateClientInput, '__module__', 'dex_connectors.harvest.models')


# UpdateProjectInput identifies a project and absolute fields to set.
@dataclass(frozen=True, slots=True)
class UpdateProjectInput:
    # ID is the positive Harvest project ID.
    id: int = 0
    # Name replaces the project name when supplied.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # IsActive sets whether the project is active or archived.
    is_active: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isActive', 'dex_json_omit_default': True})
    # Code replaces the project code when supplied.
    code: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Notes replace project notes when supplied.
    notes: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateProjectInput, '__module__', 'dex_connectors.harvest.models')


# UpdateTimeEntryInput sets absolute values on a logged time entry.
@dataclass(frozen=True, slots=True)
class UpdateTimeEntryInput:
    # ID is the positive time-entry ID.
    id: int = 0
    # ProjectID replaces the project when supplied.
    project_id: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'projectId', 'dex_json_omit_default': True})
    # TaskID replaces the task when supplied.
    task_id: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'taskId', 'dex_json_omit_default': True})
    # SpentDate replaces the YYYY-MM-DD calendar date when supplied.
    spent_date: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'spentDate', 'dex_json_omit_default': True})
    # Hours replaces the decimal duration when supplied.
    hours: float | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Notes replace the text when supplied; empty clears it.
    notes: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateTimeEntryInput, '__module__', 'dex_connectors.harvest.models')


# UpdateUserInput sets absolute user details.
@dataclass(frozen=True, slots=True)
class UpdateUserInput:
    # ID is the positive Harvest user ID.
    id: int = 0
    # FirstName replaces the first name when supplied.
    first_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName replaces the last name when supplied.
    last_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})
    # IsActive archives or restores the user when supplied.
    is_active: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isActive', 'dex_json_omit_default': True})
    # IsContractor sets contractor status when supplied.
    is_contractor: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isContractor', 'dex_json_omit_default': True})


setattr(UpdateUserInput, '__module__', 'dex_connectors.harvest.models')


# UpdateContactInput replaces supplied contact fields.
@dataclass(frozen=True, slots=True)
class UpdateContactInput:
    # ID is the positive contact ID.
    id: int = 0
    # FirstName replaces the given name when supplied.
    first_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName replaces the family name when supplied.
    last_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})
    # Email replaces the email when supplied; blank clears it.
    email: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateContactInput, '__module__', 'dex_connectors.harvest.models')


# UpdateCompanyInput changes the two mutable Harvest company settings.
@dataclass(frozen=True, slots=True)
class UpdateCompanyInput:
    # WantsTimestampTimers selects start-and-end tracking when true, or duration tracking when false.
    wants_timestamp_timers: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'wantsTimestampTimers', 'dex_json_omit_default': True})
    # WeeklyCapacitySeconds is the positive number of working seconds per week.
    weekly_capacity_seconds: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'weeklyCapacitySeconds', 'dex_json_omit_default': True})


setattr(UpdateCompanyInput, '__module__', 'dex_connectors.harvest.models')


# UpdateTaskInput replaces supplied task fields.
@dataclass(frozen=True, slots=True)
class UpdateTaskInput:
    # ID is the positive Harvest task ID.
    id: int = 0
    # Name replaces the task label when supplied.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # BillableByDefault replaces the default billable state.
    billable_by_default: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'billableByDefault', 'dex_json_omit_default': True})
    # DefaultHourlyRate replaces the nonnegative rate in the account currency.
    default_hourly_rate: float | None = _dataclass_field(default=None, metadata={'dex_json_name': 'defaultHourlyRate', 'dex_json_omit_default': True})
    # IsDefault replaces the automatic assignment setting.
    is_default: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isDefault', 'dex_json_omit_default': True})
    # IsActive archives or restores the task.
    is_active: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isActive', 'dex_json_omit_default': True})


setattr(UpdateTaskInput, '__module__', 'dex_connectors.harvest.models')


# UpdateInvoiceInput sets absolute invoice header fields.
@dataclass(frozen=True, slots=True)
class UpdateInvoiceInput:
    # ID is the positive Harvest invoice ID.
    id: int = 0
    # Number replaces the invoice number when supplied.
    number: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Subject replaces the subject when supplied.
    subject: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Notes replaces the notes when supplied; blank clears them.
    notes: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # DueDate replaces the due date as an ISO calendar date.
    due_date: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'dueDate', 'dex_json_omit_default': True})
    # PaymentTerm replaces the payment term.
    payment_term: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'paymentTerm', 'dex_json_omit_default': True})


setattr(UpdateInvoiceInput, '__module__', 'dex_connectors.harvest.models')


# UpdateExpenseInput replaces supplied expense fields.
@dataclass(frozen=True, slots=True)
class UpdateExpenseInput:
    # ID is the positive Harvest expense ID.
    id: int = 0
    # SpentDate replaces the occurrence date in ISO form.
    spent_date: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'spentDate', 'dex_json_omit_default': True})
    # TotalCost replaces the positive cost in client currency.
    total_cost: float | None = _dataclass_field(default=None, metadata={'dex_json_name': 'totalCost', 'dex_json_omit_default': True})
    # Notes replaces the description; blank clears it.
    notes: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Billable replaces whether the expense is billed.
    billable: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateExpenseInput, '__module__', 'dex_connectors.harvest.models')


# UpdateEstimateInput replaces supplied estimate header fields.
@dataclass(frozen=True, slots=True)
class UpdateEstimateInput:
    # ID is the positive Harvest estimate ID.
    id: int = 0
    # Number replaces the estimate number when supplied.
    number: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Subject replaces the subject when supplied.
    subject: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Notes replaces the notes when supplied; blank clears them.
    notes: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateEstimateInput, '__module__', 'dex_connectors.harvest.models')


# TimeEntryActionInput identifies a running time entry for a state change.
@dataclass(frozen=True, slots=True)
class TimeEntryActionInput:
    # ID is the positive time-entry ID.
    id: int = 0


setattr(TimeEntryActionInput, '__module__', 'dex_connectors.harvest.models')


# CreateClientInput contains the required name and optional client details.
@dataclass(frozen=True, slots=True)
class CreateClientInput:
    # Name is the new client's nonempty display name.
    name: str = ''
    # IsActive sets the active state; nil lets Harvest use its default.
    is_active: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isActive', 'dex_json_omit_default': True})
    # Address is the optional physical or mailing address.
    address: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Currency is an optional ISO 4217 currency code.
    currency: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateClientInput, '__module__', 'dex_connectors.harvest.models')


# CreateContactInput creates a contact under a Harvest client.
@dataclass(frozen=True, slots=True)
class CreateContactInput:
    # ClientID is the positive owner client ID.
    client_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'clientId'})
    # FirstName is the contact's given name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the contact's family name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # Email is an optional email address.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateContactInput, '__module__', 'dex_connectors.harvest.models')


# EstimateLineItemInput describes one estimate item.
@dataclass(frozen=True, slots=True)
class EstimateLineItemInput:
    # Kind is a configured Harvest estimate item category.
    kind: str = ''
    # Description describes the quoted work.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Quantity is a positive item count or duration.
    quantity: float = 0.0
    # UnitPrice is a nonnegative amount in the estimate currency.
    unit_price: float = _dataclass_field(default=0.0, metadata={'dex_json_name': 'unitPrice'})
    # Taxed applies the estimate's first tax percentage.
    taxed: bool = False


setattr(EstimateLineItemInput, '__module__', 'dex_connectors.harvest.models')


# CreateEstimateInput creates a draft estimate.
@dataclass(frozen=True, slots=True)
class CreateEstimateInput:
    # ClientID identifies the quoted client.
    client_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'clientId'})
    # Number optionally sets the estimate number; blank lets Harvest assign one.
    number: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Subject is the estimate subject.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Notes appear on the estimate.
    notes: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # LineItems are the quoted items.
    line_items: tuple[EstimateLineItemInput, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'lineItems'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'line_items', _replace_nil_slices(self.line_items, 1))


CreateEstimateInput.__annotations__['line_items'] = tuple[EstimateLineItemInput, ...] | None
CreateEstimateInput.__dataclass_fields__['line_items'].type = tuple[EstimateLineItemInput, ...] | None
setattr(CreateEstimateInput, '__module__', 'dex_connectors.harvest.models')


# CreateExpenseInput creates a non-receipt expense.
@dataclass(frozen=True, slots=True)
class CreateExpenseInput:
    # ProjectID identifies the project charged.
    project_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'projectId'})
    # CategoryID identifies the expense category.
    category_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'categoryId'})
    # SpentDate is the ISO date when the expense occurred.
    spent_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'spentDate'})
    # TotalCost is a positive amount in the client's currency.
    total_cost: float = _dataclass_field(default=0.0, metadata={'dex_json_name': 'totalCost'})
    # Notes describe the expense.
    notes: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Billable optionally sets whether the expense is billed to the client.
    billable: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(CreateExpenseInput, '__module__', 'dex_connectors.harvest.models')


# InvoiceLineItemInput describes one free-form invoice line item.
@dataclass(frozen=True, slots=True)
class InvoiceLineItemInput:
    # Kind is a configured Harvest invoice item category.
    kind: str = ''
    # Description describes the billed work or item.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Quantity is a positive item count or duration.
    quantity: float = 0.0
    # UnitPrice is a nonnegative amount in the invoice currency.
    unit_price: float = _dataclass_field(default=0.0, metadata={'dex_json_name': 'unitPrice'})
    # Taxed applies the invoice's first tax percentage.
    taxed: bool = False


setattr(InvoiceLineItemInput, '__module__', 'dex_connectors.harvest.models')


# CreateInvoiceInput creates a free-form invoice for a client.
@dataclass(frozen=True, slots=True)
class CreateInvoiceInput:
    # ClientID identifies the billed client.
    client_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'clientId'})
    # Number optionally sets the invoice number; blank lets Harvest assign one.
    number: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Subject is the invoice subject.
    subject: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Notes appear on the invoice.
    notes: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # DueDate is an ISO calendar date; blank uses the payment term.
    due_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'dueDate', 'dex_json_omit_default': True})
    # PaymentTerm is one of Harvest's supported terms; blank uses its default.
    payment_term: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentTerm', 'dex_json_omit_default': True})
    # LineItems are the items to bill.
    line_items: tuple[InvoiceLineItemInput, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'lineItems'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'line_items', _replace_nil_slices(self.line_items, 1))


CreateInvoiceInput.__annotations__['line_items'] = tuple[InvoiceLineItemInput, ...] | None
CreateInvoiceInput.__dataclass_fields__['line_items'].type = tuple[InvoiceLineItemInput, ...] | None
setattr(CreateInvoiceInput, '__module__', 'dex_connectors.harvest.models')


# CreateProjectInput supplies the fields required by Harvest project creation.
@dataclass(frozen=True, slots=True)
class CreateProjectInput:
    # ClientID identifies the owning Harvest client.
    client_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'clientId'})
    # Name is the nonempty project name.
    name: str = ''
    # IsBillable selects whether work can be invoiced.
    is_billable: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isBillable'})
    # BillBy is Project, Tasks, People, or none.
    bill_by: str = _dataclass_field(default='', metadata={'dex_json_name': 'billBy'})
    # BudgetBy is project, project_cost, task, task_fees, person, or none.
    budget_by: str = _dataclass_field(default='', metadata={'dex_json_name': 'budgetBy'})
    # Code is an optional project code.
    code: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Notes are optional project notes.
    notes: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateProjectInput, '__module__', 'dex_connectors.harvest.models')


# CreateTaskInput creates a Harvest task with optional defaults.
@dataclass(frozen=True, slots=True)
class CreateTaskInput:
    # Name is the task label.
    name: str = ''
    # BillableByDefault optionally sets the billable state for new projects.
    billable_by_default: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'billableByDefault', 'dex_json_omit_default': True})
    # DefaultHourlyRate optionally sets a nonnegative rate in the account currency.
    default_hourly_rate: float | None = _dataclass_field(default=None, metadata={'dex_json_name': 'defaultHourlyRate', 'dex_json_omit_default': True})
    # IsDefault optionally adds this task to new projects.
    is_default: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isDefault', 'dex_json_omit_default': True})
    # IsActive optionally selects active or archived state.
    is_active: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isActive', 'dex_json_omit_default': True})


setattr(CreateTaskInput, '__module__', 'dex_connectors.harvest.models')


# CreateTimeEntryByDurationInput logs a completed duration against a project task.
@dataclass(frozen=True, slots=True)
class CreateTimeEntryByDurationInput:
    # ProjectID identifies the project.
    project_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'projectId'})
    # TaskID identifies a task assigned to that project.
    task_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'taskId'})
    # SpentDate is the ISO calendar date YYYY-MM-DD.
    spent_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'spentDate'})
    # Hours is a positive duration in decimal hours; a completed entry does not start a timer.
    hours: float = 0.0
    # Notes are optional text attached to the entry.
    notes: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateTimeEntryByDurationInput, '__module__', 'dex_connectors.harvest.models')


# CreateTimeEntryByStartEndInput logs a completed clock-time interval.
@dataclass(frozen=True, slots=True)
class CreateTimeEntryByStartEndInput:
    # ProjectID identifies the project.
    project_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'projectId'})
    # TaskID identifies a task assigned to that project.
    task_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'taskId'})
    # SpentDate is the ISO calendar date YYYY-MM-DD.
    spent_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'spentDate'})
    # StartedTime is a local 24-hour HH:MM time.
    started_time: str = _dataclass_field(default='', metadata={'dex_json_name': 'startedTime'})
    # EndedTime is a local 24-hour HH:MM time after StartedTime.
    ended_time: str = _dataclass_field(default='', metadata={'dex_json_name': 'endedTime'})
    # Notes are optional text attached to the entry.
    notes: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateTimeEntryByStartEndInput, '__module__', 'dex_connectors.harvest.models')


# CreateUserInput invites a teammate to the Harvest account.
@dataclass(frozen=True, slots=True)
class CreateUserInput:
    # FirstName is the invited user's first name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the invited user's last name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # Email is the invited user's email address.
    email: str = ''
    # IsContractor optionally marks the teammate as a contractor.
    is_contractor: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isContractor', 'dex_json_omit_default': True})


setattr(CreateUserInput, '__module__', 'dex_connectors.harvest.models')
