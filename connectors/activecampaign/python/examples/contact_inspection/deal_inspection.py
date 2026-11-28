# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first deal on a selected page."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.activecampaign import (
    Connection,
    DealMetadata,
    DealsPage,
    GetDealInput,
    ListDealsInput,
    new_get_deal_step,
    new_list_deals_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class DealPageSelection:
    """Select a zero-based offset and page size for the deal inspection."""

    offset: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class DealInspection:
    """The selected deal, or an empty result when the page has no rows."""

    record: DealMetadata | None = None


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the page to inspect."
class _StartPage(dex.Step[DealPageSelection]):
    def get_step_type(self) -> str:
        return "StartDealPage"

    def execute(self, context: dex.Context, input: DealPageSelection) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ListDeals"), ListDealsInput(offset=input.offset, limit=input.limit))


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectDeal(dex.Step[QueryResult[DealsPage]]):
    def get_step_type(self) -> str:
        return "SelectDeal"

    def execute(self, context: dex.Context, input: QueryResult[DealsPage]) -> dex.StepDecision:
        if not input.value.deals:
            return dex.graceful_complete(DealInspection())
        return dex.go_to(dex.StepRef("GetDeal"), GetDealInput(deal_id=input.value.deals[0].id))


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnDeal(dex.Step[QueryResult[DealMetadata]]):
    def get_step_type(self) -> str:
        return "ReturnDeal"

    def execute(self, context: dex.Context, input: QueryResult[DealMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(DealInspection(input.value))


class DealInspectionFlow(dex.Flow[DealPageSelection]):
    """List deals and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectDeal()
        self.complete = _ReturnDeal()
        self.page = new_list_deals_step(
            step_type="ListDeals",
            step_input_type=ListDealsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected page of deals.",
            },
        )
        self.detail = new_get_deal_step(
            step_type="GetDeal",
            step_input_type=GetDealInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Look up the selected deal by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignDealInspectionPython"

    def get_steps(self) -> dex.StepList[DealPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
