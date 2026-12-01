# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Queue a contact or maintain a known disposable contact."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.getresponse import (
    Connection,
    ContactMetadata,
    CreateContactInput,
    CreateContactOutput,
    DeleteContactInput,
    DeleteContactOutput,
    UpdateContactInput,
    new_create_contact_step,
    new_delete_contact_step,
    new_update_contact_step,
)

CONNECTION_NAME = "getresponse"


# dex:group group-id:getresponse-contact group-label:"GetResponse Contact"
# dex:explanation text:"Return the email and list accepted for processing."
class _CompleteContactCreation(dex.Step[MutationResult[CreateContactOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[CreateContactOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


# dex:group group-id:getresponse-contact group-label:"GetResponse Contact"
# dex:explanation text:"Return the ID of the deleted contact."
class _CompleteContactDeletion(dex.Step[MutationResult[DeleteContactOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[DeleteContactOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


def _delete_updated_contact(result: MutationResult[ContactMetadata]) -> DeleteContactInput:
    return DeleteContactInput(result.value.contact_id)


class QueueContactFlow(dex.Flow[CreateContactInput]):
    """Queue one contact for a test list."""

    def __init__(self, connection: Connection) -> None:
        """Bind the Create Contact Step to the static connection."""
        self.complete = _CompleteContactCreation()
        self.create = new_create_contact_step(
            step_type="QueueGetResponseExampleContact",
            step_input_type=CreateContactInput,
            annotations={
                "groupId": "getresponse-contact",
                "groupLabel": "GetResponse Contact",
                "explanation": "Queue the email for the selected test list.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            accepted=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable queue Flow identity."""
        return "GetResponseQueueContactPython"

    def get_steps(self) -> dex.StepList[CreateContactInput]:
        """Register the create and completion Steps."""
        return dex.StepList.start_step(self.create).other_steps(self.complete)


class ContactMaintenanceFlow(dex.Flow[UpdateContactInput]):
    """Update and delete a disposable contact with a known GetResponse ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the update and delete Steps to the static connection."""
        self.complete = _CompleteContactDeletion()
        self.delete = new_delete_contact_step(
            step_type="DeleteGetResponseExampleContact",
            step_input_type=MutationResult[ContactMetadata],
            annotations={
                "groupId": "getresponse-contact",
                "groupLabel": "GetResponse Contact",
                "explanation": "Delete the contact after GetResponse confirms the update.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_delete_updated_contact,
            deleted=self.complete,
        )
        self.update = new_update_contact_step(
            step_type="UpdateGetResponseExampleContact",
            step_input_type=UpdateContactInput,
            annotations={
                "groupId": "getresponse-contact",
                "groupLabel": "GetResponse Contact",
                "explanation": "Replace the supplied fields of a disposable contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self.delete,
        )

    def get_flow_type(self) -> str:
        """Return the stable maintenance Flow identity."""
        return "GetResponseContactMaintenancePython"

    def get_steps(self) -> dex.StepList[UpdateContactInput]:
        """Register the update, delete, and completion Steps."""
        return dex.StepList.start_step(self.update).other_steps(self.delete, self.complete)
