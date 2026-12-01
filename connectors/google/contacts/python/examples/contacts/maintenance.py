# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read, update, and delete one disposable Google contact."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.google_contacts import (
    Connection,
    Contact,
    ContactRevision,
    DeleteContactInput,
    DeletedContact,
    GetContactInput,
    UpdateContactInput,
    new_delete_contact_step,
    new_get_contact_revision_step,
    new_update_contact_step,
)

CONNECTION_NAME = "google-contacts"


# dex:group group-id:contact-maintenance group-label:"Contact Maintenance"
# dex:explanation text:"Return the resource name of the deleted contact."
class _CompleteContactDeletion(dex.Step[MutationResult[DeletedContact]]):
    def execute(self, context: dex.Context, input: MutationResult[DeletedContact]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


def _replace_contact(result: QueryResult[ContactRevision]) -> UpdateContactInput:
    return UpdateContactInput(result.value.resource_name, result.value.etag, "Dex Example", "Updated")


def _delete_updated_contact(result: MutationResult[Contact]) -> DeleteContactInput:
    return DeleteContactInput(result.value.resource_name)


class ContactMaintenanceFlow(dex.Flow[GetContactInput]):
    """Replace and delete a disposable contact selected by resource name."""

    def __init__(self, connection: Connection) -> None:
        """Bind all three operations to the saved Google Contacts connection."""
        self.complete = _CompleteContactDeletion()
        self.delete = new_delete_contact_step(
            step_type="DeleteGoogleExampleContact",
            step_input_type=MutationResult[Contact],
            annotations={
                "groupId": "contact-maintenance",
                "groupLabel": "Contact Maintenance",
                "explanation": "Delete the confirmed updated contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_delete_updated_contact,
            deleted=self.complete,
        )
        self.update = new_update_contact_step(
            step_type="UpdateGoogleExampleContact",
            step_input_type=QueryResult[ContactRevision],
            annotations={
                "groupId": "contact-maintenance",
                "groupLabel": "Contact Maintenance",
                "explanation": "Replace the contact name at the source revision.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_replace_contact,
            updated=self.delete,
        )
        self.read_revision = new_get_contact_revision_step(
            step_type="ReadGoogleExampleContactRevision",
            step_input_type=GetContactInput,
            annotations={
                "groupId": "contact-maintenance",
                "groupLabel": "Contact Maintenance",
                "explanation": "Read the current CONTACT source etag.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self.update,
        )

    def get_flow_type(self) -> str:
        """Return the stable contact maintenance Flow identity."""
        return "GoogleContactMaintenancePython"

    def get_steps(self) -> dex.StepList[GetContactInput]:
        """Register revision lookup, update, and deletion in order."""
        return dex.StepList.start_step(self.read_revision).other_steps(
            self.update, self.delete, self.complete
        )
