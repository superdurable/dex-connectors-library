# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first tag on a selected page."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.activecampaign import (
    Connection,
    GetTagInput,
    ListTagsInput,
    TagMetadata,
    TagsPage,
    new_get_tag_step,
    new_list_tags_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class TagPageSelection:
    """Select a zero-based offset and page size for the tag inspection."""

    offset: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class TagInspection:
    """The selected tag, or an empty result when the page has no rows."""

    record: TagMetadata | None = None


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the page to inspect."
class _StartPage(dex.Step[TagPageSelection]):
    def get_step_type(self) -> str:
        return "StartTagPage"

    def execute(self, context: dex.Context, input: TagPageSelection) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("ListTags"), ListTagsInput(offset=input.offset, limit=input.limit))


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectTag(dex.Step[QueryResult[TagsPage]]):
    def get_step_type(self) -> str:
        return "SelectTag"

    def execute(self, context: dex.Context, input: QueryResult[TagsPage]) -> dex.StepDecision:
        if not input.value.tags:
            return dex.graceful_complete(TagInspection())
        return dex.go_to(dex.StepRef("GetTag"), GetTagInput(tag_id=input.value.tags[0].id))


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnTag(dex.Step[QueryResult[TagMetadata]]):
    def get_step_type(self) -> str:
        return "ReturnTag"

    def execute(self, context: dex.Context, input: QueryResult[TagMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(TagInspection(input.value))


class TagInspectionFlow(dex.Flow[TagPageSelection]):
    """List tags and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectTag()
        self.complete = _ReturnTag()
        self.page = new_list_tags_step(
            step_type="ListTags",
            step_input_type=ListTagsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected page of tags.",
            },
        )
        self.detail = new_get_tag_step(
            step_type="GetTag",
            step_input_type=GetTagInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Look up the selected tag by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignTagInspectionPython"

    def get_steps(self) -> dex.StepList[TagPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
