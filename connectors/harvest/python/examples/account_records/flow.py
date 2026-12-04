# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run one selected Harvest read through its operation-specific Dex Step."""

from dataclasses import dataclass, field
from typing import Any

import dex
from dex_connectors.sdk import QueryResult

import dex_connectors.harvest as harvest

CONNECTION_NAME = "harvest"


@dataclass(frozen=True, slots=True)
class AccountRead:
    """Select a Harvest query and supply its record ID or page filters."""

    operation: str
    id: int = 0
    cursor: str = ""
    per_page: int = field(default=0, metadata={"dex_json_name": "perPage"})
    client_id: int = field(default=0, metadata={"dex_json_name": "clientId"})
    project_id: int = field(default=0, metadata={"dex_json_name": "projectId"})
    state: str = ""
    is_active: bool | None = field(default=None, metadata={"dex_json_name": "isActive"})


# dex:group group-id:harvest-read group-label:"Harvest account"
# dex:explanation text:"Select the requested record or page."
class SelectHarvestRead(dex.Step[AccountRead]):
    def execute(self, context: dex.Context, input: AccountRead) -> dex.StepDecision:
        if input.operation == "listProjects":
            return dex.go_to(dex.StepRef("ListProjects"), input)
        if input.operation == "listTimeEntries":
            return dex.go_to(dex.StepRef("ListTimeEntries"), input)
        if input.operation == "listClients":
            return dex.go_to(dex.StepRef("ListClients"), input)
        if input.operation == "getClient":
            return dex.go_to(dex.StepRef("GetClient"), input)
        if input.operation == "getProject":
            return dex.go_to(dex.StepRef("GetProject"), input)
        if input.operation == "getTimeEntry":
            return dex.go_to(dex.StepRef("GetTimeEntry"), input)
        if input.operation == "listUsers":
            return dex.go_to(dex.StepRef("ListUsers"), input)
        if input.operation == "getUser":
            return dex.go_to(dex.StepRef("GetUser"), input)
        if input.operation == "getCurrentUser":
            return dex.go_to(dex.StepRef("GetCurrentUser"), input)
        if input.operation == "listContacts":
            return dex.go_to(dex.StepRef("ListContacts"), input)
        if input.operation == "getContact":
            return dex.go_to(dex.StepRef("GetContact"), input)
        if input.operation == "getCompany":
            return dex.go_to(dex.StepRef("GetCompany"), input)
        if input.operation == "listTasks":
            return dex.go_to(dex.StepRef("ListTasks"), input)
        if input.operation == "getTask":
            return dex.go_to(dex.StepRef("GetTask"), input)
        if input.operation == "listInvoices":
            return dex.go_to(dex.StepRef("ListInvoices"), input)
        if input.operation == "getInvoice":
            return dex.go_to(dex.StepRef("GetInvoice"), input)
        if input.operation == "listExpenses":
            return dex.go_to(dex.StepRef("ListExpenses"), input)
        if input.operation == "getExpense":
            return dex.go_to(dex.StepRef("GetExpense"), input)
        if input.operation == "listEstimates":
            return dex.go_to(dex.StepRef("ListEstimates"), input)
        if input.operation == "getEstimate":
            return dex.go_to(dex.StepRef("GetEstimate"), input)
        return dex.force_fail("Unknown Harvest query")


# dex:group group-id:harvest-read group-label:"Harvest account"
# dex:explanation text:"Return the selected record or page."
class ReturnHarvestRead(dex.Step[QueryResult[Any]]):
    def execute(self, context: dex.Context, input: QueryResult[Any]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class HarvestAccountReadFlow(dex.Flow[AccountRead]):
    """Read one resource using the project's harvest connection."""

    def __init__(self, connection: harvest.Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the example requires the harvest connection")
        self.connection = connection

    def get_flow_type(self) -> str:
        return "HarvestAccountReadPython"

    def get_steps(self) -> dex.StepList[AccountRead]:
        complete = ReturnHarvestRead()
        return dex.StepList.start_step(SelectHarvestRead()).other_steps(
            harvest.new_list_projects_step(
                step_type="ListProjects",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read a page of projects.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.ListProjectsInput(
                    cursor=input.cursor, per_page=input.per_page
                ),
                listed=complete,
            ),
            harvest.new_list_time_entries_step(
                step_type="ListTimeEntries",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read a page of time entries.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.ListTimeEntriesInput(
                    cursor=input.cursor, per_page=input.per_page
                ),
                listed=complete,
            ),
            harvest.new_list_clients_step(
                step_type="ListClients",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read a page of clients.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.ListClientsInput(
                    cursor=input.cursor, per_page=input.per_page
                ),
                listed=complete,
            ),
            harvest.new_get_client_step(
                step_type="GetClient",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read the client.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.GetClientInput(id=input.id),
                found=complete,
            ),
            harvest.new_get_project_step(
                step_type="GetProject",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read the project.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.GetProjectInput(id=input.id),
                found=complete,
            ),
            harvest.new_get_time_entry_step(
                step_type="GetTimeEntry",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read the time entry.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.GetTimeEntryInput(id=input.id),
                found=complete,
            ),
            harvest.new_list_users_step(
                step_type="ListUsers",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read a page of users.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.ListUsersInput(
                    cursor=input.cursor, per_page=input.per_page
                ),
                listed=complete,
            ),
            harvest.new_get_user_step(
                step_type="GetUser",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read the user.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.GetUserInput(id=input.id),
                found=complete,
            ),
            harvest.new_get_current_user_step(
                step_type="GetCurrentUser",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read the current user.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.GetCurrentUserInput(),
                found=complete,
            ),
            harvest.new_list_contacts_step(
                step_type="ListContacts",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read a page of contacts.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.ListContactsInput(
                    client_id=input.client_id, cursor=input.cursor, per_page=input.per_page
                ),
                listed=complete,
            ),
            harvest.new_get_contact_step(
                step_type="GetContact",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read the contact.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.GetContactInput(id=input.id),
                found=complete,
            ),
            harvest.new_get_company_step(
                step_type="GetCompany",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read the company.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.GetCompanyInput(),
                found=complete,
            ),
            harvest.new_list_tasks_step(
                step_type="ListTasks",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read a page of tasks.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.ListTasksInput(
                    cursor=input.cursor, per_page=input.per_page, is_active=input.is_active
                ),
                listed=complete,
            ),
            harvest.new_get_task_step(
                step_type="GetTask",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read the task.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.GetTaskInput(id=input.id),
                found=complete,
            ),
            harvest.new_list_invoices_step(
                step_type="ListInvoices",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read a page of invoices.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.ListInvoicesInput(
                    cursor=input.cursor, per_page=input.per_page, client_id=input.client_id, state=input.state
                ),
                listed=complete,
            ),
            harvest.new_get_invoice_step(
                step_type="GetInvoice",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read the invoice.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.GetInvoiceInput(id=input.id),
                found=complete,
            ),
            harvest.new_list_expenses_step(
                step_type="ListExpenses",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read a page of expenses.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.ListExpensesInput(
                    cursor=input.cursor, per_page=input.per_page, project_id=input.project_id
                ),
                listed=complete,
            ),
            harvest.new_get_expense_step(
                step_type="GetExpense",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read the expense.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.GetExpenseInput(id=input.id),
                found=complete,
            ),
            harvest.new_list_estimates_step(
                step_type="ListEstimates",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read a page of estimates.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.ListEstimatesInput(
                    cursor=input.cursor, per_page=input.per_page, client_id=input.client_id, state=input.state
                ),
                listed=complete,
            ),
            harvest.new_get_estimate_step(
                step_type="GetEstimate",
                step_input_type=AccountRead,
                annotations={
                    "groupId": "harvest-read",
                    "groupLabel": "Harvest account",
                    "explanation": "Read the estimate.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.GetEstimateInput(id=input.id),
                found=complete,
            ),
            complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
