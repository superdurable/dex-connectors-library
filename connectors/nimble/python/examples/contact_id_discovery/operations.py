# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Nimble read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.nimble import (
    Connection,
    ContactIDsPage,
    ContactMetadata,
    ContactNote,
    ContactNotesPage,
    CreateContactInput,
    CreateContactNoteInput,
    DeleteContactInput,
    DeleteContactNoteInput,
    DeletedContact,
    DeletedContactNote,
    GetContactNoteInput,
    ListContactNotesInput,
    SearchContactIDsInput,
    UpdateContactInput,
    UpdateContactNoteInput,
    new_create_contact_note_step,
    new_create_contact_step,
    new_delete_contact_note_step,
    new_delete_contact_step,
    new_get_contact_note_step,
    new_list_contact_notes_step,
    new_search_contact_ids_step,
    new_update_contact_note_step,
    new_update_contact_step,
)

CONNECTION_NAME = "nimble"


# dex:group group-id:nimble group-label:"Nimble"
# dex:explanation text:"Return the listed result."
class _SearchContactIDsCompleted(dex.Step[QueryResult[ContactIDsPage]]):
    def get_step_type(self) -> str:
        return "NimbleSearchContactIDsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactIDsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchContactIDsFlow(dex.Flow[SearchContactIDsInput]):
    """Search one page of Nimble contact IDs."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchContactIDsCompleted()
        self._operation = new_search_contact_ids_step(
            step_type="NimbleSearchContactIDs",
            step_input_type=SearchContactIDsInput,
            annotations={
                "groupId": "nimble",
                "groupLabel": "Nimble",
                "explanation": "Search one page of Nimble contact IDs.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "NimbleSearchContactIDsPython"

    def get_steps(self) -> dex.StepList[SearchContactIDsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:nimble group-label:"Nimble"
# dex:explanation text:"Return the created result."
class _CreateContactCompleted(dex.Step[MutationResult[ContactMetadata]]):
    def get_step_type(self) -> str:
        return "NimbleCreateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContactFlow(dex.Flow[CreateContactInput]):
    """Create a person contact in Nimble."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateContactCompleted()
        self._operation = new_create_contact_step(
            step_type="NimbleCreateContact",
            step_input_type=CreateContactInput,
            annotations={
                "groupId": "nimble",
                "groupLabel": "Nimble",
                "explanation": "Create a person contact in Nimble.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "NimbleCreateContactPython"

    def get_steps(self) -> dex.StepList[CreateContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:nimble group-label:"Nimble"
# dex:explanation text:"Return the updated result."
class _UpdateContactCompleted(dex.Step[MutationResult[ContactMetadata]]):
    def get_step_type(self) -> str:
        return "NimbleUpdateContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactFlow(dex.Flow[UpdateContactInput]):
    """Replace the fields of a Nimble contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateContactCompleted()
        self._operation = new_update_contact_step(
            step_type="NimbleUpdateContact",
            step_input_type=UpdateContactInput,
            annotations={
                "groupId": "nimble",
                "groupLabel": "Nimble",
                "explanation": "Replace the fields of a Nimble contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "NimbleUpdateContactPython"

    def get_steps(self) -> dex.StepList[UpdateContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:nimble group-label:"Nimble"
# dex:explanation text:"Return the deleted result."
class _DeleteContactCompleted(dex.Step[MutationResult[DeletedContact]]):
    def get_step_type(self) -> str:
        return "NimbleDeleteContactCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedContact]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactFlow(dex.Flow[DeleteContactInput]):
    """Delete a contact without the force option."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContactCompleted()
        self._operation = new_delete_contact_step(
            step_type="NimbleDeleteContact",
            step_input_type=DeleteContactInput,
            annotations={
                "groupId": "nimble",
                "groupLabel": "Nimble",
                "explanation": "Delete a contact without the force option.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "NimbleDeleteContactPython"

    def get_steps(self) -> dex.StepList[DeleteContactInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:nimble group-label:"Nimble"
# dex:explanation text:"Return the listed result."
class _ListContactNotesCompleted(dex.Step[QueryResult[ContactNotesPage]]):
    def get_step_type(self) -> str:
        return "NimbleListContactNotesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactNotesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactNotesFlow(dex.Flow[ListContactNotesInput]):
    """List one page of notes attached to a contact."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListContactNotesCompleted()
        self._operation = new_list_contact_notes_step(
            step_type="NimbleListContactNotes",
            step_input_type=ListContactNotesInput,
            annotations={
                "groupId": "nimble",
                "groupLabel": "Nimble",
                "explanation": "List one page of notes attached to a contact.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "NimbleListContactNotesPython"

    def get_steps(self) -> dex.StepList[ListContactNotesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:nimble group-label:"Nimble"
# dex:explanation text:"Return the found result."
class _GetContactNoteCompleted(dex.Step[QueryResult[ContactNote]]):
    def get_step_type(self) -> str:
        return "NimbleGetContactNoteCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ContactNote]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetContactNoteFlow(dex.Flow[GetContactNoteInput]):
    """Read one Nimble contact note."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetContactNoteCompleted()
        self._operation = new_get_contact_note_step(
            step_type="NimbleGetContactNote",
            step_input_type=GetContactNoteInput,
            annotations={
                "groupId": "nimble",
                "groupLabel": "Nimble",
                "explanation": "Read one Nimble contact note.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "NimbleGetContactNotePython"

    def get_steps(self) -> dex.StepList[GetContactNoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:nimble group-label:"Nimble"
# dex:explanation text:"Return the created result."
class _CreateContactNoteCompleted(dex.Step[MutationResult[ContactNote]]):
    def get_step_type(self) -> str:
        return "NimbleCreateContactNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactNote]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContactNoteFlow(dex.Flow[CreateContactNoteInput]):
    """Write a note attached to one or more contacts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateContactNoteCompleted()
        self._operation = new_create_contact_note_step(
            step_type="NimbleCreateContactNote",
            step_input_type=CreateContactNoteInput,
            annotations={
                "groupId": "nimble",
                "groupLabel": "Nimble",
                "explanation": "Write a note attached to one or more contacts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "NimbleCreateContactNotePython"

    def get_steps(self) -> dex.StepList[CreateContactNoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:nimble group-label:"Nimble"
# dex:explanation text:"Return the updated result."
class _UpdateContactNoteCompleted(dex.Step[MutationResult[ContactNote]]):
    def get_step_type(self) -> str:
        return "NimbleUpdateContactNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ContactNote]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactNoteFlow(dex.Flow[UpdateContactNoteInput]):
    """Replace a Nimble contact note and its associations."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateContactNoteCompleted()
        self._operation = new_update_contact_note_step(
            step_type="NimbleUpdateContactNote",
            step_input_type=UpdateContactNoteInput,
            annotations={
                "groupId": "nimble",
                "groupLabel": "Nimble",
                "explanation": "Replace a Nimble contact note and its associations.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "NimbleUpdateContactNotePython"

    def get_steps(self) -> dex.StepList[UpdateContactNoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:nimble group-label:"Nimble"
# dex:explanation text:"Return the deleted result."
class _DeleteContactNoteCompleted(dex.Step[MutationResult[DeletedContactNote]]):
    def get_step_type(self) -> str:
        return "NimbleDeleteContactNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedContactNote]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactNoteFlow(dex.Flow[DeleteContactNoteInput]):
    """Delete a Nimble contact note."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteContactNoteCompleted()
        self._operation = new_delete_contact_note_step(
            step_type="NimbleDeleteContactNote",
            step_input_type=DeleteContactNoteInput,
            annotations={
                "groupId": "nimble",
                "groupLabel": "Nimble",
                "explanation": "Delete a Nimble contact note.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "NimbleDeleteContactNotePython"

    def get_steps(self) -> dex.StepList[DeleteContactNoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
