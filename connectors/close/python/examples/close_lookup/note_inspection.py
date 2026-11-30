# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first note for a selected lead."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.close import (
    Connection,
    GetNoteInput,
    ListNotesInput,
    Note,
    NotePage,
    new_get_note_step,
    new_list_notes_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class NotePageSelection:
    """Select a lead and the offset and size of its note page."""

    lead_id: str = field(metadata={"dex_json_name": "leadId"})
    skip: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class NoteInspection:
    """The selected note, or an empty result when the page has no rows."""

    record: Note | None = None


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Use the supplied lead ID and page window."
class _StartPage(dex.Step[NotePageSelection]):
    def get_step_type(self) -> str:
        return "StartNotePage"

    def execute(self, context: dex.Context, input: NotePageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListNotes"),
            ListNotesInput(lead_id=input.lead_id, skip=input.skip, limit=input.limit),
        )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectNote(dex.Step[QueryResult[NotePage]]):
    def get_step_type(self) -> str:
        return "SelectNote"

    def execute(self, context: dex.Context, input: QueryResult[NotePage]) -> dex.StepDecision:
        if not input.value.notes:
            return dex.graceful_complete(NoteInspection())
        return dex.go_to(dex.StepRef("GetNote"), GetNoteInput(note_id=input.value.notes[0].id))


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnNote(dex.Step[QueryResult[Note]]):
    def get_step_type(self) -> str:
        return "ReturnNote"

    def execute(self, context: dex.Context, input: QueryResult[Note]) -> dex.StepDecision:
        return dex.graceful_complete(NoteInspection(input.value))


class NoteInspectionFlow(dex.Flow[NotePageSelection]):
    """List notes and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectNote()
        self.complete = _ReturnNote()
        self.page = new_list_notes_step(
            step_type="ListNotes",
            step_input_type=ListNotesInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Read the selected page of notes.",
            },
        )
        self.detail = new_get_note_step(
            step_type="GetNote",
            step_input_type=GetNoteInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Look up the selected note by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "CloseNoteInspectionPython"

    def get_steps(self) -> dex.StepList[NotePageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
