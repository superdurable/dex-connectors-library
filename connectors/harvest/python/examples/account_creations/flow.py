# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run one selected Harvest creation through its operation-specific Dex Step."""

from dataclasses import dataclass
from typing import Any

import dex
from dex_connectors.sdk import MutationResult

import dex_connectors.harvest as harvest

CONNECTION_NAME = "harvest"


@dataclass(frozen=True, slots=True)
class LineItem:
    """One invoice or estimate line, priced in the account currency."""

    kind: str
    quantity: float
    unit_price: float
    taxed: bool
    description: str = ""


@dataclass(frozen=True, slots=True)
class AccountCreation:
    """Select an operation and supply the fields for the new Harvest record."""

    operation: str
    name: str = ""
    is_active: bool | None = None
    address: str = ""
    currency: str = ""
    client_id: int = 0
    first_name: str = ""
    last_name: str = ""
    email: str = ""
    number: str = ""
    subject: str = ""
    notes: str = ""
    line_items: tuple[LineItem, ...] = ()
    project_id: int = 0
    category_id: int = 0
    spent_date: str = ""
    total_cost: float = 0.0
    billable: bool | None = None
    due_date: str = ""
    payment_term: str = ""
    is_billable: bool = False
    bill_by: str = ""
    budget_by: str = ""
    code: str = ""
    billable_by_default: bool | None = None
    default_hourly_rate: float | None = None
    is_default: bool | None = None
    task_id: int = 0
    hours: float = 0.0
    started_time: str = ""
    ended_time: str = ""
    is_contractor: bool | None = None


# dex:group group-id:harvest-creation group-label:"Harvest account"
# dex:explanation text:"Select the requested creation."
class SelectHarvestCreation(dex.Step[AccountCreation]):
    def execute(self, context: dex.Context, input: AccountCreation) -> dex.StepDecision:
        if input.operation == "createClient":
            return dex.go_to(dex.StepRef("CreateClient"), input)
        if input.operation == "createContact":
            return dex.go_to(dex.StepRef("CreateContact"), input)
        if input.operation == "createEstimate":
            return dex.go_to(dex.StepRef("CreateEstimate"), input)
        if input.operation == "createExpense":
            return dex.go_to(dex.StepRef("CreateExpense"), input)
        if input.operation == "createInvoice":
            return dex.go_to(dex.StepRef("CreateInvoice"), input)
        if input.operation == "createProject":
            return dex.go_to(dex.StepRef("CreateProject"), input)
        if input.operation == "createTask":
            return dex.go_to(dex.StepRef("CreateTask"), input)
        if input.operation == "createTimeEntryByDuration":
            return dex.go_to(dex.StepRef("CreateTimeEntryByDuration"), input)
        if input.operation == "createTimeEntryByStartEnd":
            return dex.go_to(dex.StepRef("CreateTimeEntryByStartEnd"), input)
        if input.operation == "createUser":
            return dex.go_to(dex.StepRef("CreateUser"), input)
        return dex.force_fail("Unknown Harvest creation")


# dex:group group-id:harvest-creation group-label:"Harvest account"
# dex:explanation text:"Return the created record."
class ReturnHarvestCreation(dex.Step[MutationResult[Any]]):
    def execute(self, context: dex.Context, input: MutationResult[Any]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class HarvestAccountCreationFlow(dex.Flow[AccountCreation]):
    """Create one resource using the project's harvest connection."""

    def __init__(self, connection: harvest.Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the example requires the harvest connection")
        self.connection = connection

    def get_flow_type(self) -> str:
        return "HarvestAccountCreationPython"

    def get_steps(self) -> dex.StepList[AccountCreation]:
        complete = ReturnHarvestCreation()
        return dex.StepList.start_step(SelectHarvestCreation()).other_steps(
            harvest.new_create_client_step(
                step_type="CreateClient",
                step_input_type=AccountCreation,
                annotations={
                    "groupId": "harvest-creation",
                    "groupLabel": "Harvest account",
                    "explanation": "Create client in Harvest.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.CreateClientInput(
                    name=input.name,
                    is_active=input.is_active,
                    address=input.address,
                    currency=input.currency,
                ),
                created=complete,
            ),
            harvest.new_create_contact_step(
                step_type="CreateContact",
                step_input_type=AccountCreation,
                annotations={
                    "groupId": "harvest-creation",
                    "groupLabel": "Harvest account",
                    "explanation": "Create contact in Harvest.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.CreateContactInput(
                    client_id=input.client_id,
                    first_name=input.first_name,
                    last_name=input.last_name,
                    email=input.email,
                ),
                created=complete,
            ),
            harvest.new_create_estimate_step(
                step_type="CreateEstimate",
                step_input_type=AccountCreation,
                annotations={
                    "groupId": "harvest-creation",
                    "groupLabel": "Harvest account",
                    "explanation": "Create estimate in Harvest.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.CreateEstimateInput(
                    client_id=input.client_id,
                    number=input.number,
                    subject=input.subject,
                    notes=input.notes,
                    line_items=tuple(
                        harvest.EstimateLineItemInput(
                            kind=item.kind,
                            quantity=item.quantity,
                            unit_price=item.unit_price,
                            taxed=item.taxed,
                            description=item.description,
                        )
                        for item in input.line_items
                    ),
                ),
                created=complete,
            ),
            harvest.new_create_expense_step(
                step_type="CreateExpense",
                step_input_type=AccountCreation,
                annotations={
                    "groupId": "harvest-creation",
                    "groupLabel": "Harvest account",
                    "explanation": "Create expense in Harvest.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.CreateExpenseInput(
                    project_id=input.project_id,
                    category_id=input.category_id,
                    spent_date=input.spent_date,
                    total_cost=input.total_cost,
                    notes=input.notes,
                    billable=input.billable,
                ),
                created=complete,
            ),
            harvest.new_create_invoice_step(
                step_type="CreateInvoice",
                step_input_type=AccountCreation,
                annotations={
                    "groupId": "harvest-creation",
                    "groupLabel": "Harvest account",
                    "explanation": "Create invoice in Harvest.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.CreateInvoiceInput(
                    client_id=input.client_id,
                    number=input.number,
                    subject=input.subject,
                    notes=input.notes,
                    due_date=input.due_date,
                    payment_term=input.payment_term,
                    line_items=tuple(
                        harvest.InvoiceLineItemInput(
                            kind=item.kind,
                            quantity=item.quantity,
                            unit_price=item.unit_price,
                            taxed=item.taxed,
                            description=item.description,
                        )
                        for item in input.line_items
                    ),
                ),
                created=complete,
            ),
            harvest.new_create_project_step(
                step_type="CreateProject",
                step_input_type=AccountCreation,
                annotations={
                    "groupId": "harvest-creation",
                    "groupLabel": "Harvest account",
                    "explanation": "Create project in Harvest.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.CreateProjectInput(
                    client_id=input.client_id,
                    name=input.name,
                    is_billable=input.is_billable,
                    bill_by=input.bill_by,
                    budget_by=input.budget_by,
                    code=input.code,
                    notes=input.notes,
                ),
                created=complete,
            ),
            harvest.new_create_task_step(
                step_type="CreateTask",
                step_input_type=AccountCreation,
                annotations={
                    "groupId": "harvest-creation",
                    "groupLabel": "Harvest account",
                    "explanation": "Create task in Harvest.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.CreateTaskInput(
                    name=input.name,
                    billable_by_default=input.billable_by_default,
                    default_hourly_rate=input.default_hourly_rate,
                    is_default=input.is_default,
                    is_active=input.is_active,
                ),
                created=complete,
            ),
            harvest.new_create_time_entry_by_duration_step(
                step_type="CreateTimeEntryByDuration",
                step_input_type=AccountCreation,
                annotations={
                    "groupId": "harvest-creation",
                    "groupLabel": "Harvest account",
                    "explanation": "Create time entry by duration in Harvest.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.CreateTimeEntryByDurationInput(
                    project_id=input.project_id,
                    task_id=input.task_id,
                    spent_date=input.spent_date,
                    hours=input.hours,
                    notes=input.notes,
                ),
                created=complete,
            ),
            harvest.new_create_time_entry_by_start_end_step(
                step_type="CreateTimeEntryByStartEnd",
                step_input_type=AccountCreation,
                annotations={
                    "groupId": "harvest-creation",
                    "groupLabel": "Harvest account",
                    "explanation": "Create time entry by start end in Harvest.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.CreateTimeEntryByStartEndInput(
                    project_id=input.project_id,
                    task_id=input.task_id,
                    spent_date=input.spent_date,
                    started_time=input.started_time,
                    ended_time=input.ended_time,
                    notes=input.notes,
                ),
                created=complete,
            ),
            harvest.new_create_user_step(
                step_type="CreateUser",
                step_input_type=AccountCreation,
                annotations={
                    "groupId": "harvest-creation",
                    "groupLabel": "Harvest account",
                    "explanation": "Create user in Harvest.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.CreateUserInput(
                    first_name=input.first_name,
                    last_name=input.last_name,
                    email=input.email,
                    is_contractor=input.is_contractor,
                ),
                created=complete,
            ),
            complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
