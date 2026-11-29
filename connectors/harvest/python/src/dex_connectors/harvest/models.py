# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import ClientPage as ClientPage
from ._generated.models import ClientRecord as ClientRecord
from ._generated.models import CompanyRecord as CompanyRecord
from ._generated.models import ContactPage as ContactPage
from ._generated.models import ContactRecord as ContactRecord
from ._generated.models import CreateClientInput as CreateClientInput
from ._generated.models import CreateContactInput as CreateContactInput
from ._generated.models import CreateEstimateInput as CreateEstimateInput
from ._generated.models import CreateExpenseInput as CreateExpenseInput
from ._generated.models import CreateInvoiceInput as CreateInvoiceInput
from ._generated.models import CreateProjectInput as CreateProjectInput
from ._generated.models import CreateTaskInput as CreateTaskInput
from ._generated.models import CreateTimeEntryByDurationInput as CreateTimeEntryByDurationInput
from ._generated.models import CreateTimeEntryByStartEndInput as CreateTimeEntryByStartEndInput
from ._generated.models import CreateUserInput as CreateUserInput
from ._generated.models import DeleteClientInput as DeleteClientInput
from ._generated.models import DeleteContactInput as DeleteContactInput
from ._generated.models import DeletedClient as DeletedClient
from ._generated.models import DeletedContact as DeletedContact
from ._generated.models import DeletedEstimate as DeletedEstimate
from ._generated.models import DeletedExpense as DeletedExpense
from ._generated.models import DeletedInvoice as DeletedInvoice
from ._generated.models import DeletedProject as DeletedProject
from ._generated.models import DeletedTask as DeletedTask
from ._generated.models import DeletedTimeEntry as DeletedTimeEntry
from ._generated.models import DeletedTimeEntryExternalReference as DeletedTimeEntryExternalReference
from ._generated.models import DeletedUser as DeletedUser
from ._generated.models import DeleteEstimateInput as DeleteEstimateInput
from ._generated.models import DeleteExpenseInput as DeleteExpenseInput
from ._generated.models import DeleteInvoiceInput as DeleteInvoiceInput
from ._generated.models import DeleteProjectInput as DeleteProjectInput
from ._generated.models import DeleteTaskInput as DeleteTaskInput
from ._generated.models import DeleteTimeEntryInput as DeleteTimeEntryInput
from ._generated.models import DeleteUserInput as DeleteUserInput
from ._generated.models import EstimateLineItemInput as EstimateLineItemInput
from ._generated.models import EstimatePage as EstimatePage
from ._generated.models import EstimateRecord as EstimateRecord
from ._generated.models import ExpensePage as ExpensePage
from ._generated.models import ExpenseRecord as ExpenseRecord
from ._generated.models import GetClientInput as GetClientInput
from ._generated.models import GetCompanyInput as GetCompanyInput
from ._generated.models import GetContactInput as GetContactInput
from ._generated.models import GetCurrentUserInput as GetCurrentUserInput
from ._generated.models import GetEstimateInput as GetEstimateInput
from ._generated.models import GetExpenseInput as GetExpenseInput
from ._generated.models import GetInvoiceInput as GetInvoiceInput
from ._generated.models import GetProjectInput as GetProjectInput
from ._generated.models import GetTaskInput as GetTaskInput
from ._generated.models import GetTimeEntryInput as GetTimeEntryInput
from ._generated.models import GetUserInput as GetUserInput
from ._generated.models import InvoiceLineItemInput as InvoiceLineItemInput
from ._generated.models import InvoicePage as InvoicePage
from ._generated.models import InvoiceRecord as InvoiceRecord
from ._generated.models import ListClientsInput as ListClientsInput
from ._generated.models import ListContactsInput as ListContactsInput
from ._generated.models import ListEstimatesInput as ListEstimatesInput
from ._generated.models import ListExpensesInput as ListExpensesInput
from ._generated.models import ListInvoicesInput as ListInvoicesInput
from ._generated.models import (
    ListProjectsInput as ListProjectsInput,
)
from ._generated.models import ListTasksInput as ListTasksInput
from ._generated.models import (
    ListTimeEntriesInput as ListTimeEntriesInput,
)
from ._generated.models import ListUsersInput as ListUsersInput
from ._generated.models import (
    Project as Project,
)
from ._generated.models import ProjectPage as ProjectPage
from ._generated.models import TaskPage as TaskPage
from ._generated.models import TaskRecord as TaskRecord
from ._generated.models import (
    TimeEntry as TimeEntry,
)
from ._generated.models import TimeEntryActionInput as TimeEntryActionInput
from ._generated.models import TimeEntryPage as TimeEntryPage
from ._generated.models import (
    TimeEntryProject as TimeEntryProject,
)
from ._generated.models import UpdateClientInput as UpdateClientInput
from ._generated.models import UpdateCompanyInput as UpdateCompanyInput
from ._generated.models import UpdateContactInput as UpdateContactInput
from ._generated.models import UpdateEstimateInput as UpdateEstimateInput
from ._generated.models import UpdateExpenseInput as UpdateExpenseInput
from ._generated.models import UpdateInvoiceInput as UpdateInvoiceInput
from ._generated.models import UpdateProjectInput as UpdateProjectInput
from ._generated.models import UpdateTaskInput as UpdateTaskInput
from ._generated.models import UpdateTimeEntryInput as UpdateTimeEntryInput
from ._generated.models import UpdateUserInput as UpdateUserInput
from ._generated.models import UserPage as UserPage
from ._generated.models import UserRecord as UserRecord

ProjectPage.__doc__ = "One page of projects; next_cursor is blank on the last page."
TimeEntryPage.__doc__ = "One page of time entries; next_cursor is blank on the last page."

ListProjectsInput.__doc__ = "Cursor page of projects; per_page zero means 100, at most 2000."
Project.__doc__ = "Harvest project identity, name, and active flag."
ListTimeEntriesInput.__doc__ = "Cursor page of time entries; per_page zero means 100, at most 2000."
TimeEntryProject.__doc__ = "Project reference on a time entry."
TimeEntry.__doc__ = "Logged hours for one project on spent_date, Harvest's YYYY-MM-DD text."
