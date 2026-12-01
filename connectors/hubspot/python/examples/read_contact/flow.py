# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one HubSpot contact through the operation-specific Dex Step."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.hubspot import (
    Connection,
    CreateObjectInput,
    CRMObject,
    DeletedObject,
    DeleteObjectInput,
    GetObjectInput,
    new_create_object_step,
    new_delete_object_step,
    new_get_object_step,
)

CONNECTION_NAME = "hubspot-crm"
FLOW_TYPE = "HubSpotReadContactPython"
contact_record = dex.Attribute("hubspot-contact-record", CRMObject)


# dex:group group-id:hubspot-contact group-label:"HubSpot Contact"
# dex:explanation text:"Persist the returned contact without credentials."
class CompleteContact(dex.Step[QueryResult[CRMObject]]):
    """Persist a safe CRM object and finish the Flow."""

    def execute(self, context: dex.Context, input: QueryResult[CRMObject]) -> dex.StepDecision:
        """Save the record in the Flow's declared persistence schema."""
        contact_record.set(context, input.value)
        return dex.graceful_complete(input.value)


class ReadContactFlow(dex.Flow[GetObjectInput]):
    """Read a contact by numeric HubSpot ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the static HubSpot connection at Worker registration."""
        self.complete = CompleteContact()
        self.read = new_get_object_step(
            step_type="GetHubSpotContact",
            step_input_type=GetObjectInput,
            annotations={
                "groupId": "hubspot-contact",
                "groupLabel": "HubSpot Contact",
                "explanation": "Read one HubSpot contact by record ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable application Flow identity."""
        return FLOW_TYPE

    def get_steps(self) -> dex.StepList[GetObjectInput]:
        """Route the successful provider result to completion."""
        return dex.StepList.start_step(self.read).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Register the safe contact Attribute."""
        return dex.PersistenceSchema.of(contact_record)


# dex:group group-id:hubspot-lifecycle group-label:"HubSpot Record Lifecycle"
# dex:explanation text:"Return the provider identity of the archived record."
class CompleteArchive(dex.Step[MutationResult[DeletedObject]]):
    """Return the archive result."""

    def execute(self, context: dex.Context, input: MutationResult[DeletedObject]) -> dex.StepDecision:
        """Complete the Flow with the archived record identity."""
        return dex.graceful_complete(input.value)


def archive_created_record(result: MutationResult[CRMObject]) -> DeleteObjectInput:
    """Archive the record returned by the create Step."""
    return DeleteObjectInput(result.value.object_type, result.value.id)


class CreateAndArchiveFlow(dex.Flow[CreateObjectInput]):
    """Create and then archive a disposable CRM record."""

    def __init__(self, connection: Connection) -> None:
        """Bind both operation-specific Steps to the static HubSpot connection."""
        self.complete = CompleteArchive()
        self.archive = new_delete_object_step(
            step_type="ArchiveHubSpotExampleRecord",
            step_input_type=MutationResult[CRMObject],
            annotations={
                "groupId": "hubspot-lifecycle",
                "groupLabel": "HubSpot Record Lifecycle",
                "explanation": "Archive the record created by this Flow.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=archive_created_record,
            deleted=self.complete,
        )
        self.create = new_create_object_step(
            step_type="CreateHubSpotExampleRecord",
            step_input_type=CreateObjectInput,
            annotations={
                "groupId": "hubspot-lifecycle",
                "groupLabel": "HubSpot Record Lifecycle",
                "explanation": "Create a disposable CRM record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self.archive,
        )

    def get_flow_type(self) -> str:
        """Return the stable record lifecycle Flow identity."""
        return "HubSpotCreateAndArchivePython"

    def get_steps(self) -> dex.StepList[CreateObjectInput]:
        """Register create, archive, and completion in order."""
        return dex.StepList.start_step(self.create).other_steps(self.archive, self.complete)
