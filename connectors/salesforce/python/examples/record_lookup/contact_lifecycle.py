# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create and delete a disposable Salesforce Contact."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.salesforce import (
    Connection,
    CreateRecordInput,
    CreateRecordOutput,
    DeleteRecordInput,
    DeleteRecordOutput,
    new_create_record_step,
    new_delete_record_step,
)

CONNECTION_NAME = "salesforce-crm"


@dataclass(frozen=True, slots=True)
class ContactLifecycleInput:
    """LastName for a disposable Contact."""

    last_name: str


# dex:group group-id:salesforce-contact group-label:"Salesforce Contact"
# dex:explanation text:"Return the ID of the deleted Contact."
class _CompleteContactDeletion(dex.Step[MutationResult[DeleteRecordOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[DeleteRecordOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


def _create_contact(request: ContactLifecycleInput) -> CreateRecordInput:
    return CreateRecordInput("Contact", {"LastName": request.last_name})


def _delete_created_contact(result: MutationResult[CreateRecordOutput]) -> DeleteRecordInput:
    return DeleteRecordInput("Contact", result.value.id)


class ContactLifecycleFlow(dex.Flow[ContactLifecycleInput]):
    """Create one Contact and delete the ID confirmed by Salesforce."""

    def __init__(self, connection: Connection) -> None:
        """Bind both operations to the configured Salesforce connection."""
        self.complete = _CompleteContactDeletion()
        self.delete = new_delete_record_step(
            step_type="DeleteSalesforceExampleContact",
            step_input_type=MutationResult[CreateRecordOutput],
            annotations={
                "groupId": "salesforce-contact",
                "groupLabel": "Salesforce Contact",
                "explanation": "Delete the Contact created by this Flow.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_delete_created_contact,
            deleted=self.complete,
        )
        self.create = new_create_record_step(
            step_type="CreateSalesforceExampleContact",
            step_input_type=ContactLifecycleInput,
            annotations={
                "groupId": "salesforce-contact",
                "groupLabel": "Salesforce Contact",
                "explanation": "Create a disposable Contact with this last name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_create_contact,
            created=self.delete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Contact lifecycle Flow identity."""
        return "SalesforceContactLifecyclePython"

    def get_steps(self) -> dex.StepList[ContactLifecycleInput]:
        """Register create, delete, and completion in order."""
        return dex.StepList.start_step(self.create).other_steps(self.delete, self.complete)
