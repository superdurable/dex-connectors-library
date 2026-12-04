# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first list on a selected page."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.activecampaign import (
    Connection,
    GetListInput,
    ListListsInput,
    ListMetadata,
    ListsPage,
    new_get_list_step,
    new_list_lists_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class ListPageSelection:
    """Select a zero-based offset and page size for the list inspection."""

    offset: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class ListInspection:
    """The selected list, or an empty result when the page has no rows."""

    record: ListMetadata | None = None


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the page to inspect."
class _StartPage(dex.Step[ListPageSelection]):
    def get_step_type(self) -> str:
        return "StartListPage"

    def execute(self, context: dex.Context, input: ListPageSelection) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ListLists"), ListListsInput(offset=input.offset, limit=input.limit))


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectList(dex.Step[QueryResult[ListsPage]]):
    def get_step_type(self) -> str:
        return "SelectList"

    def execute(self, context: dex.Context, input: QueryResult[ListsPage]) -> dex.StepDecision:
        if not input.value.lists:
            return dex.graceful_complete(ListInspection())
        return dex.go_to(dex.StepRef("GetList"), GetListInput(list_id=input.value.lists[0].id))


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnList(dex.Step[QueryResult[ListMetadata]]):
    def get_step_type(self) -> str:
        return "ReturnList"

    def execute(self, context: dex.Context, input: QueryResult[ListMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(ListInspection(input.value))


class ListInspectionFlow(dex.Flow[ListPageSelection]):
    """List lists and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectList()
        self.complete = _ReturnList()
        self.page = new_list_lists_step(
            step_type="ListLists",
            step_input_type=ListListsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected page of lists.",
            },
        )
        self.detail = new_get_list_step(
            step_type="GetList",
            step_input_type=GetListInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Look up the selected list by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignListInspectionPython"

    def get_steps(self) -> dex.StepList[ListPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
