# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first opportunity for a selected lead."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.close import (
    Connection,
    GetOpportunityInput,
    ListOpportunitiesInput,
    Opportunity,
    OpportunityPage,
    new_get_opportunity_step,
    new_list_opportunities_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class OpportunityPageSelection:
    """Select a lead and the offset and size of its opportunity page."""

    lead_id: str = field(metadata={"dex_json_name": "leadId"})
    skip: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class OpportunityInspection:
    """The selected opportunity, or an empty result when the page has no rows."""

    record: Opportunity | None = None


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Use the supplied lead ID and page window."
class _StartPage(dex.Step[OpportunityPageSelection]):
    def get_step_type(self) -> str:
        return "StartOpportunityPage"

    def execute(self, context: dex.Context, input: OpportunityPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListOpportunities"),
            ListOpportunitiesInput(lead_id=input.lead_id, skip=input.skip, limit=input.limit),
        )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectOpportunity(dex.Step[QueryResult[OpportunityPage]]):
    def get_step_type(self) -> str:
        return "SelectOpportunity"

    def execute(self, context: dex.Context, input: QueryResult[OpportunityPage]) -> dex.StepDecision:
        if not input.value.opportunities:
            return dex.graceful_complete(OpportunityInspection())
        return dex.go_to(
            dex.StepRef("GetOpportunity"), GetOpportunityInput(opportunity_id=input.value.opportunities[0].id)
        )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnOpportunity(dex.Step[QueryResult[Opportunity]]):
    def get_step_type(self) -> str:
        return "ReturnOpportunity"

    def execute(self, context: dex.Context, input: QueryResult[Opportunity]) -> dex.StepDecision:
        return dex.graceful_complete(OpportunityInspection(input.value))


class OpportunityInspectionFlow(dex.Flow[OpportunityPageSelection]):
    """List opportunities and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectOpportunity()
        self.complete = _ReturnOpportunity()
        self.page = new_list_opportunities_step(
            step_type="ListOpportunities",
            step_input_type=ListOpportunitiesInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Read the selected page of opportunities.",
            },
        )
        self.detail = new_get_opportunity_step(
            step_type="GetOpportunity",
            step_input_type=GetOpportunityInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Look up the selected opportunity by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "CloseOpportunityInspectionPython"

    def get_steps(self) -> dex.StepList[OpportunityPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
