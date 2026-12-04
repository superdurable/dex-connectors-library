# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first note on a selected page."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.activecampaign import (
    Connection,
    DealNoteMetadata,
    DealNotesPage,
    GetDealNoteInput,
    ListDealNotesInput,
    new_get_deal_note_step,
    new_list_deal_notes_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class DealNotePageSelection:
    """Select a zero-based offset and page size for the note inspection."""

    deal_id: str = field(metadata={"dex_json_name": "dealId"})
    offset: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class DealNoteInspection:
    """The selected note, or an empty result when the page has no rows."""

    record: DealNoteMetadata | None = None


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the page to inspect."
class _StartPage(dex.Step[DealNotePageSelection]):
    def get_step_type(self) -> str:
        return "StartDealNotePage"

    def execute(self, context: dex.Context, input: DealNotePageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListDealNotes"),
            ListDealNotesInput(deal_id=input.deal_id, offset=input.offset, limit=input.limit),
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectDealNote(dex.Step[QueryResult[DealNotesPage]]):
    def get_step_type(self) -> str:
        return "SelectDealNote"

    def execute(self, context: dex.Context, input: QueryResult[DealNotesPage]) -> dex.StepDecision:
        if not input.value.notes:
            return dex.graceful_complete(DealNoteInspection())
        return dex.go_to(dex.StepRef("GetDealNote"), GetDealNoteInput(note_id=input.value.notes[0].id))


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnDealNote(dex.Step[QueryResult[DealNoteMetadata]]):
    def get_step_type(self) -> str:
        return "ReturnDealNote"

    def execute(self, context: dex.Context, input: QueryResult[DealNoteMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(DealNoteInspection(input.value))


class DealNoteInspectionFlow(dex.Flow[DealNotePageSelection]):
    """List notes and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectDealNote()
        self.complete = _ReturnDealNote()
        self.page = new_list_deal_notes_step(
            step_type="ListDealNotes",
            step_input_type=ListDealNotesInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected page of notes.",
            },
        )
        self.detail = new_get_deal_note_step(
            step_type="GetDealNote",
            step_input_type=GetDealNoteInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Look up the selected note by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignDealNoteInspectionPython"

    def get_steps(self) -> dex.StepList[DealNotePageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
