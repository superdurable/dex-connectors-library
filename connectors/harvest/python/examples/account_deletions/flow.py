# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Run one selected Harvest deletion through its operation-specific Dex Step."""

from dataclasses import dataclass
from typing import Any

import dex
from dex_connectors.sdk import MutationResult

import dex_connectors.harvest as harvest

CONNECTION_NAME = "harvest"


@dataclass(frozen=True, slots=True)
class AccountDeletion:
    """Select a deletion operation and the positive Harvest ID it targets."""

    operation: str
    id: int


# dex:group group-id:harvest-delete group-label:"Harvest account"
# dex:explanation text:"Select the requested deletion."
class SelectHarvestDeletion(dex.Step[AccountDeletion]):
    def execute(self, context: dex.Context, input: AccountDeletion) -> dex.StepDecision:
        if input.operation == "deleteClient":
            return dex.go_to(dex.StepRef("DeleteClient"), input)
        if input.operation == "deleteProject":
            return dex.go_to(dex.StepRef("DeleteProject"), input)
        if input.operation == "deleteTimeEntry":
            return dex.go_to(dex.StepRef("DeleteTimeEntry"), input)
        if input.operation == "deleteTimeEntryExternalReference":
            return dex.go_to(dex.StepRef("DeleteTimeEntryExternalReference"), input)
        if input.operation == "deleteUser":
            return dex.go_to(dex.StepRef("DeleteUser"), input)
        if input.operation == "deleteContact":
            return dex.go_to(dex.StepRef("DeleteContact"), input)
        if input.operation == "deleteTask":
            return dex.go_to(dex.StepRef("DeleteTask"), input)
        if input.operation == "deleteInvoice":
            return dex.go_to(dex.StepRef("DeleteInvoice"), input)
        if input.operation == "deleteExpense":
            return dex.go_to(dex.StepRef("DeleteExpense"), input)
        if input.operation == "deleteEstimate":
            return dex.go_to(dex.StepRef("DeleteEstimate"), input)
        return dex.force_fail("Unknown Harvest deletion")


# dex:group group-id:harvest-delete group-label:"Harvest account"
# dex:explanation text:"Return the deleted resource ID."
class ReturnHarvestDeletion(dex.Step[MutationResult[Any]]):
    def execute(self, context: dex.Context, input: MutationResult[Any]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class HarvestAccountDeletionFlow(dex.Flow[AccountDeletion]):
    """Delete one resource using the project's harvest connection."""

    def __init__(self, connection: harvest.Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the example requires the harvest connection")
        self.connection = connection

    def get_flow_type(self) -> str:
        return "HarvestAccountDeletionPython"

    def get_steps(self) -> dex.StepList[AccountDeletion]:
        complete = ReturnHarvestDeletion()
        return dex.StepList.start_step(SelectHarvestDeletion()).other_steps(
            harvest.new_delete_client_step(
                step_type="DeleteClient",
                step_input_type=AccountDeletion,
                annotations={
                    "groupId": "harvest-delete",
                    "groupLabel": "Harvest account",
                    "explanation": "Delete the selected client.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.DeleteClientInput(id=input.id),
                deleted=complete,
            ),
            harvest.new_delete_project_step(
                step_type="DeleteProject",
                step_input_type=AccountDeletion,
                annotations={
                    "groupId": "harvest-delete",
                    "groupLabel": "Harvest account",
                    "explanation": "Delete the selected project.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.DeleteProjectInput(id=input.id),
                deleted=complete,
            ),
            harvest.new_delete_time_entry_step(
                step_type="DeleteTimeEntry",
                step_input_type=AccountDeletion,
                annotations={
                    "groupId": "harvest-delete",
                    "groupLabel": "Harvest account",
                    "explanation": "Delete the selected time entry.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.DeleteTimeEntryInput(id=input.id),
                deleted=complete,
            ),
            harvest.new_delete_time_entry_external_reference_step(
                step_type="DeleteTimeEntryExternalReference",
                step_input_type=AccountDeletion,
                annotations={
                    "groupId": "harvest-delete",
                    "groupLabel": "Harvest account",
                    "explanation": "Delete the selected time entry external reference.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.DeleteTimeEntryInput(id=input.id),
                deleted=complete,
            ),
            harvest.new_delete_user_step(
                step_type="DeleteUser",
                step_input_type=AccountDeletion,
                annotations={
                    "groupId": "harvest-delete",
                    "groupLabel": "Harvest account",
                    "explanation": "Delete the selected user.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.DeleteUserInput(id=input.id),
                deleted=complete,
            ),
            harvest.new_delete_contact_step(
                step_type="DeleteContact",
                step_input_type=AccountDeletion,
                annotations={
                    "groupId": "harvest-delete",
                    "groupLabel": "Harvest account",
                    "explanation": "Delete the selected contact.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.DeleteContactInput(id=input.id),
                deleted=complete,
            ),
            harvest.new_delete_task_step(
                step_type="DeleteTask",
                step_input_type=AccountDeletion,
                annotations={
                    "groupId": "harvest-delete",
                    "groupLabel": "Harvest account",
                    "explanation": "Delete the selected task.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.DeleteTaskInput(id=input.id),
                deleted=complete,
            ),
            harvest.new_delete_invoice_step(
                step_type="DeleteInvoice",
                step_input_type=AccountDeletion,
                annotations={
                    "groupId": "harvest-delete",
                    "groupLabel": "Harvest account",
                    "explanation": "Delete the selected invoice.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.DeleteInvoiceInput(id=input.id),
                deleted=complete,
            ),
            harvest.new_delete_expense_step(
                step_type="DeleteExpense",
                step_input_type=AccountDeletion,
                annotations={
                    "groupId": "harvest-delete",
                    "groupLabel": "Harvest account",
                    "explanation": "Delete the selected expense.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.DeleteExpenseInput(id=input.id),
                deleted=complete,
            ),
            harvest.new_delete_estimate_step(
                step_type="DeleteEstimate",
                step_input_type=AccountDeletion,
                annotations={
                    "groupId": "harvest-delete",
                    "groupLabel": "Harvest account",
                    "explanation": "Delete the selected estimate.",
                },
                connection=self.connection,
                connection_name=CONNECTION_NAME,
                map_to_operation_input=lambda input: harvest.DeleteEstimateInput(id=input.id),
                deleted=complete,
            ),
            complete,
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
