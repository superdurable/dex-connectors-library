# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run one selected Harvest update through its operation-specific Dex Step."""

from dataclasses import dataclass
from typing import Any

import dex
from dex_connectors.sdk import MutationResult

import dex_connectors.harvest as harvest

CONNECTION_NAME = "harvest"


@dataclass(frozen=True, slots=True)
class AccountUpdate:
    """Select a Harvest update and the fields to set."""

    operation: str
    id: int = 0
    address: str | None = None
    currency: str | None = None
    is_active: bool | None = None
    name: str | None = None
    code: str | None = None
    notes: str | None = None
    hours: float | None = None
    project_id: int | None = None
    spent_date: str | None = None
    task_id: int | None = None
    first_name: str | None = None
    is_contractor: bool | None = None
    last_name: str | None = None
    email: str | None = None
    wants_timestamp_timers: bool | None = None
    weekly_capacity_seconds: int | None = None
    billable_by_default: bool | None = None
    default_hourly_rate: float | None = None
    is_default: bool | None = None
    due_date: str | None = None
    number: str | None = None
    payment_term: str | None = None
    subject: str | None = None
    billable: bool | None = None
    total_cost: float | None = None


# dex:group group-id:harvest-update group-label:"Harvest account"
# dex:explanation text:"Select the requested update."
class SelectHarvestUpdate(dex.Step[AccountUpdate]):
    def execute(self, context: dex.Context, input: AccountUpdate) -> dex.StepDecision:
        if input.operation == "updateClient":
            return dex.go_to(dex.StepRef("UpdateClient"), input)
        if input.operation == "updateProject":
            return dex.go_to(dex.StepRef("UpdateProject"), input)
        if input.operation == "stopTimeEntry":
            return dex.go_to(dex.StepRef("StopTimeEntry"), input)
        if input.operation == "updateTimeEntry":
            return dex.go_to(dex.StepRef("UpdateTimeEntry"), input)
        if input.operation == "updateCompany":
            return dex.go_to(dex.StepRef("UpdateCompany"), input)
        if input.operation == "updateUser":
            return dex.go_to(dex.StepRef("UpdateUser"), input)
        if input.operation == "updateContact":
            return dex.go_to(dex.StepRef("UpdateContact"), input)
        if input.operation == "updateTask":
            return dex.go_to(dex.StepRef("UpdateTask"), input)
        if input.operation == "updateInvoice":
            return dex.go_to(dex.StepRef("UpdateInvoice"), input)
        if input.operation == "updateExpense":
            return dex.go_to(dex.StepRef("UpdateExpense"), input)
        if input.operation == "updateEstimate":
            return dex.go_to(dex.StepRef("UpdateEstimate"), input)
        return dex.force_fail("Unknown Harvest update")


# dex:group group-id:harvest-update group-label:"Harvest account"
# dex:explanation text:"Return the updated record."
class ReturnHarvestUpdate(dex.Step[MutationResult[Any]]):
    def execute(self, context: dex.Context, input: MutationResult[Any]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class HarvestAccountUpdateFlow(dex.Flow[AccountUpdate]):
    """Update one resource using the project's harvest connection."""

    def __init__(self, connection: harvest.Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the example requires the harvest connection")
        self.connection = connection

    def get_flow_type(self) -> str:
        return "HarvestAccountUpdatePython"

    def get_steps(self) -> dex.StepList[AccountUpdate]:
        complete = ReturnHarvestUpdate()
        return dex.StepList.start_step(SelectHarvestUpdate()).other_steps(
            harvest.new_update_client_step(
                step_type="UpdateClient",
                step_input_type=AccountUpdate,
                annotations={
                    "groupId": "harvest-update",
                    "groupLabel": "Harvest account",
                    "explanation": "Update the selected client.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.UpdateClientInput(
                    address=input.address,
                    currency=input.currency,
                    id=input.id,
                    is_active=input.is_active,
                    name=input.name,
                ),
                updated=complete,
            ),
            harvest.new_update_project_step(
                step_type="UpdateProject",
                step_input_type=AccountUpdate,
                annotations={
                    "groupId": "harvest-update",
                    "groupLabel": "Harvest account",
                    "explanation": "Update the selected project.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.UpdateProjectInput(
                    code=input.code,
                    id=input.id,
                    is_active=input.is_active,
                    name=input.name,
                    notes=input.notes,
                ),
                updated=complete,
            ),
            harvest.new_stop_time_entry_step(
                step_type="StopTimeEntry",
                step_input_type=AccountUpdate,
                annotations={
                    "groupId": "harvest-update",
                    "groupLabel": "Harvest account",
                    "explanation": "Stop the selected Harvest timer.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.TimeEntryActionInput(id=input.id),
                stopped=complete,
            ),
            harvest.new_update_time_entry_step(
                step_type="UpdateTimeEntry",
                step_input_type=AccountUpdate,
                annotations={
                    "groupId": "harvest-update",
                    "groupLabel": "Harvest account",
                    "explanation": "Update the selected time entry.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.UpdateTimeEntryInput(
                    hours=input.hours,
                    id=input.id,
                    notes=input.notes,
                    project_id=input.project_id,
                    spent_date=input.spent_date,
                    task_id=input.task_id,
                ),
                updated=complete,
            ),
            harvest.new_update_company_step(
                step_type="UpdateCompany",
                step_input_type=AccountUpdate,
                annotations={
                    "groupId": "harvest-update",
                    "groupLabel": "Harvest account",
                    "explanation": "Update the selected company.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.UpdateCompanyInput(
                    wants_timestamp_timers=input.wants_timestamp_timers,
                    weekly_capacity_seconds=input.weekly_capacity_seconds,
                ),
                updated=complete,
            ),
            harvest.new_update_user_step(
                step_type="UpdateUser",
                step_input_type=AccountUpdate,
                annotations={
                    "groupId": "harvest-update",
                    "groupLabel": "Harvest account",
                    "explanation": "Update the selected user.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.UpdateUserInput(
                    first_name=input.first_name,
                    id=input.id,
                    is_active=input.is_active,
                    is_contractor=input.is_contractor,
                    last_name=input.last_name,
                ),
                updated=complete,
            ),
            harvest.new_update_contact_step(
                step_type="UpdateContact",
                step_input_type=AccountUpdate,
                annotations={
                    "groupId": "harvest-update",
                    "groupLabel": "Harvest account",
                    "explanation": "Update the selected contact.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.UpdateContactInput(
                    email=input.email, first_name=input.first_name, id=input.id, last_name=input.last_name
                ),
                updated=complete,
            ),
            harvest.new_update_task_step(
                step_type="UpdateTask",
                step_input_type=AccountUpdate,
                annotations={
                    "groupId": "harvest-update",
                    "groupLabel": "Harvest account",
                    "explanation": "Update the selected task.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.UpdateTaskInput(
                    billable_by_default=input.billable_by_default,
                    default_hourly_rate=input.default_hourly_rate,
                    id=input.id,
                    is_active=input.is_active,
                    is_default=input.is_default,
                    name=input.name,
                ),
                updated=complete,
            ),
            harvest.new_update_invoice_step(
                step_type="UpdateInvoice",
                step_input_type=AccountUpdate,
                annotations={
                    "groupId": "harvest-update",
                    "groupLabel": "Harvest account",
                    "explanation": "Update the selected invoice.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.UpdateInvoiceInput(
                    due_date=input.due_date,
                    id=input.id,
                    notes=input.notes,
                    number=input.number,
                    payment_term=input.payment_term,
                    subject=input.subject,
                ),
                updated=complete,
            ),
            harvest.new_update_expense_step(
                step_type="UpdateExpense",
                step_input_type=AccountUpdate,
                annotations={
                    "groupId": "harvest-update",
                    "groupLabel": "Harvest account",
                    "explanation": "Update the selected expense.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.UpdateExpenseInput(
                    billable=input.billable,
                    id=input.id,
                    notes=input.notes,
                    spent_date=input.spent_date,
                    total_cost=input.total_cost,
                ),
                updated=complete,
            ),
            harvest.new_update_estimate_step(
                step_type="UpdateEstimate",
                step_input_type=AccountUpdate,
                annotations={
                    "groupId": "harvest-update",
                    "groupLabel": "Harvest account",
                    "explanation": "Update the selected estimate.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.UpdateEstimateInput(
                    id=input.id, notes=input.notes, number=input.number, subject=input.subject
                ),
                updated=complete,
            ),
            complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
