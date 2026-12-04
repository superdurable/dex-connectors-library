# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Productboard read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.productboard import (
    ArchivedNote,
    ArchiveNoteInput,
    Connection,
    CreateFeatureInput,
    CreateTextNoteInput,
    DeletedFeature,
    DeletedNote,
    DeleteFeatureInput,
    DeleteNoteInput,
    FeatureMetadata,
    GetFeatureInput,
    GetNoteInput,
    ListNotesInput,
    NoteMetadata,
    NotesPage,
    RenamedNote,
    RenameFeatureInput,
    RenameNoteInput,
    new_archive_note_step,
    new_create_feature_step,
    new_create_text_note_step,
    new_delete_feature_step,
    new_delete_note_step,
    new_get_feature_step,
    new_get_note_step,
    new_list_notes_step,
    new_rename_feature_step,
    new_rename_note_step,
)

CONNECTION_NAME = "productboard"


# dex:group group-id:productboard group-label:"Productboard"
# dex:explanation text:"Return the found result."
class _GetFeatureCompleted(dex.Step[QueryResult[FeatureMetadata]]):
    def get_step_type(self) -> str:
        return "ProductboardGetFeatureCompleted"

    def execute(self, context: dex.Context, input: QueryResult[FeatureMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetFeatureFlow(dex.Flow[GetFeatureInput]):
    """Read one Productboard feature by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetFeatureCompleted()
        self._operation = new_get_feature_step(
            step_type="ProductboardGetFeature",
            step_input_type=GetFeatureInput,
            annotations={
                "groupId": "productboard",
                "groupLabel": "Productboard",
                "explanation": "Read one Productboard feature by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ProductboardGetFeaturePython"

    def get_steps(self) -> dex.StepList[GetFeatureInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:productboard group-label:"Productboard"
# dex:explanation text:"Return the created result."
class _CreateFeatureCompleted(dex.Step[MutationResult[FeatureMetadata]]):
    def get_step_type(self) -> str:
        return "ProductboardCreateFeatureCompleted"

    def execute(self, context: dex.Context, input: MutationResult[FeatureMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateFeatureFlow(dex.Flow[CreateFeatureInput]):
    """Create a feature below a Productboard component."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateFeatureCompleted()
        self._operation = new_create_feature_step(
            step_type="ProductboardCreateFeature",
            step_input_type=CreateFeatureInput,
            annotations={
                "groupId": "productboard",
                "groupLabel": "Productboard",
                "explanation": "Create a feature below a Productboard component.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ProductboardCreateFeaturePython"

    def get_steps(self) -> dex.StepList[CreateFeatureInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:productboard group-label:"Productboard"
# dex:explanation text:"Return the renamed result."
class _RenameFeatureCompleted(dex.Step[MutationResult[FeatureMetadata]]):
    def get_step_type(self) -> str:
        return "ProductboardRenameFeatureCompleted"

    def execute(self, context: dex.Context, input: MutationResult[FeatureMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RenameFeatureFlow(dex.Flow[RenameFeatureInput]):
    """Replace the name of a Productboard feature."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RenameFeatureCompleted()
        self._operation = new_rename_feature_step(
            step_type="ProductboardRenameFeature",
            step_input_type=RenameFeatureInput,
            annotations={
                "groupId": "productboard",
                "groupLabel": "Productboard",
                "explanation": "Replace the name of a Productboard feature.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            renamed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ProductboardRenameFeaturePython"

    def get_steps(self) -> dex.StepList[RenameFeatureInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:productboard group-label:"Productboard"
# dex:explanation text:"Return the deleted result."
class _DeleteFeatureCompleted(dex.Step[MutationResult[DeletedFeature]]):
    def get_step_type(self) -> str:
        return "ProductboardDeleteFeatureCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedFeature]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteFeatureFlow(dex.Flow[DeleteFeatureInput]):
    """Delete one Productboard feature and its subfeatures."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteFeatureCompleted()
        self._operation = new_delete_feature_step(
            step_type="ProductboardDeleteFeature",
            step_input_type=DeleteFeatureInput,
            annotations={
                "groupId": "productboard",
                "groupLabel": "Productboard",
                "explanation": "Delete one Productboard feature and its subfeatures.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ProductboardDeleteFeaturePython"

    def get_steps(self) -> dex.StepList[DeleteFeatureInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:productboard group-label:"Productboard"
# dex:explanation text:"Return the listed result."
class _ListNotesCompleted(dex.Step[QueryResult[NotesPage]]):
    def get_step_type(self) -> str:
        return "ProductboardListNotesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[NotesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListNotesFlow(dex.Flow[ListNotesInput]):
    """List one page of Productboard note metadata."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListNotesCompleted()
        self._operation = new_list_notes_step(
            step_type="ProductboardListNotes",
            step_input_type=ListNotesInput,
            annotations={
                "groupId": "productboard",
                "groupLabel": "Productboard",
                "explanation": "List one page of Productboard note metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ProductboardListNotesPython"

    def get_steps(self) -> dex.StepList[ListNotesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:productboard group-label:"Productboard"
# dex:explanation text:"Return the found result."
class _GetNoteCompleted(dex.Step[QueryResult[NoteMetadata]]):
    def get_step_type(self) -> str:
        return "ProductboardGetNoteCompleted"

    def execute(self, context: dex.Context, input: QueryResult[NoteMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetNoteFlow(dex.Flow[GetNoteInput]):
    """Read one note without returning its content."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetNoteCompleted()
        self._operation = new_get_note_step(
            step_type="ProductboardGetNote",
            step_input_type=GetNoteInput,
            annotations={
                "groupId": "productboard",
                "groupLabel": "Productboard",
                "explanation": "Read one note without returning its content.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ProductboardGetNotePython"

    def get_steps(self) -> dex.StepList[GetNoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:productboard group-label:"Productboard"
# dex:explanation text:"Return the created result."
class _CreateTextNoteCompleted(dex.Step[MutationResult[NoteMetadata]]):
    def get_step_type(self) -> str:
        return "ProductboardCreateTextNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[NoteMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTextNoteFlow(dex.Flow[CreateTextNoteInput]):
    """Create a Productboard text note."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateTextNoteCompleted()
        self._operation = new_create_text_note_step(
            step_type="ProductboardCreateTextNote",
            step_input_type=CreateTextNoteInput,
            annotations={
                "groupId": "productboard",
                "groupLabel": "Productboard",
                "explanation": "Create a Productboard text note.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ProductboardCreateTextNotePython"

    def get_steps(self) -> dex.StepList[CreateTextNoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:productboard group-label:"Productboard"
# dex:explanation text:"Return the renamed result."
class _RenameNoteCompleted(dex.Step[MutationResult[RenamedNote]]):
    def get_step_type(self) -> str:
        return "ProductboardRenameNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[RenamedNote]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RenameNoteFlow(dex.Flow[RenameNoteInput]):
    """Replace the title of a Productboard note."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RenameNoteCompleted()
        self._operation = new_rename_note_step(
            step_type="ProductboardRenameNote",
            step_input_type=RenameNoteInput,
            annotations={
                "groupId": "productboard",
                "groupLabel": "Productboard",
                "explanation": "Replace the title of a Productboard note.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            renamed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ProductboardRenameNotePython"

    def get_steps(self) -> dex.StepList[RenameNoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:productboard group-label:"Productboard"
# dex:explanation text:"Return the archived result."
class _ArchiveNoteCompleted(dex.Step[MutationResult[ArchivedNote]]):
    def get_step_type(self) -> str:
        return "ProductboardArchiveNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ArchivedNote]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ArchiveNoteFlow(dex.Flow[ArchiveNoteInput]):
    """Archive a Productboard note."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ArchiveNoteCompleted()
        self._operation = new_archive_note_step(
            step_type="ProductboardArchiveNote",
            step_input_type=ArchiveNoteInput,
            annotations={
                "groupId": "productboard",
                "groupLabel": "Productboard",
                "explanation": "Archive a Productboard note.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            archived=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ProductboardArchiveNotePython"

    def get_steps(self) -> dex.StepList[ArchiveNoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:productboard group-label:"Productboard"
# dex:explanation text:"Return the deleted result."
class _DeleteNoteCompleted(dex.Step[MutationResult[DeletedNote]]):
    def get_step_type(self) -> str:
        return "ProductboardDeleteNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedNote]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteNoteFlow(dex.Flow[DeleteNoteInput]):
    """Delete one Productboard note and its relationships."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteNoteCompleted()
        self._operation = new_delete_note_step(
            step_type="ProductboardDeleteNote",
            step_input_type=DeleteNoteInput,
            annotations={
                "groupId": "productboard",
                "groupLabel": "Productboard",
                "explanation": "Delete one Productboard note and its relationships.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ProductboardDeleteNotePython"

    def get_steps(self) -> dex.StepList[DeleteNoteInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
