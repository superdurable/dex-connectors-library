# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect published Contentful metadata and bounded collection pages."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.contentful import (
    Connection,
    ContentfulPageInput,
    ContentfulReadOutput,
    GetAssetInput,
    GetContentTypeInput,
    GetSpaceInput,
    new_get_asset_step,
    new_get_content_type_step,
    new_get_space_step,
    new_list_assets_step,
    new_list_content_types_step,
    new_list_locales_step,
)

from .flow import CONNECTION_NAME


@dataclass(frozen=True)
class DeliverySelection:
    """Choose a resource or collection in a Contentful space."""

    resource: str
    space_id: str
    environment_id: str = ""
    resource_id: str = ""
    limit: int = 0
    skip: int = 0


# dex:group group-id:contentful group-label:"Contentful"
# dex:explanation text:"Route the selection to its Content Delivery API query."
class SelectResource(dex.Step[DeliverySelection]):
    def get_step_type(self) -> str:
        return "SelectContentfulResource"

    def execute(self, context: dex.Context, input: DeliverySelection) -> dex.StepDecision:
        if input.resource == "asset":
            return dex.go_to(dex.StepRef("ContentfulGetAsset"), input)
        if input.resource == "assets":
            return dex.go_to(dex.StepRef("ContentfulListAssets"), input)
        if input.resource == "contentType":
            return dex.go_to(dex.StepRef("ContentfulGetContentType"), input)
        if input.resource == "contentTypes":
            return dex.go_to(dex.StepRef("ContentfulListContentTypes"), input)
        if input.resource == "space":
            return dex.go_to(dex.StepRef("ContentfulGetSpace"), input)
        if input.resource == "locales":
            return dex.go_to(dex.StepRef("ContentfulListLocales"), input)
        raise ValueError("unknown Contentful resource")


# dex:group group-id:contentful group-label:"Contentful"
# dex:explanation text:"Return the published Contentful document or collection page."
class ReturnDocument(dex.Step[QueryResult[ContentfulReadOutput]]):
    def get_step_type(self) -> str:
        return "ReturnContentfulDocument"

    def execute(self, context: dex.Context, input: QueryResult[ContentfulReadOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class InspectDeliveryFlow(dex.Flow[DeliverySelection]):
    """Read a resource or page through the project's Contentful connection."""

    def __init__(self, connection: Connection) -> None:
        self.select = SelectResource()
        self.complete = ReturnDocument()
        self.get_asset = new_get_asset_step(
            step_type="ContentfulGetAsset",
            step_input_type=DeliverySelection,
            annotations={
                "groupId": "contentful",
                "groupLabel": "Contentful",
                "explanation": "Read a published asset.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: GetAssetInput(
                selection.space_id, selection.environment_id, selection.resource_id
            ),
            found=self.complete,
        )
        self.list_assets = new_list_assets_step(
            step_type="ContentfulListAssets",
            step_input_type=DeliverySelection,
            annotations={
                "groupId": "contentful",
                "groupLabel": "Contentful",
                "explanation": "List one page of published assets.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: ContentfulPageInput(
                selection.space_id, selection.environment_id, selection.limit, selection.skip
            ),
            listed=self.complete,
        )
        self.get_content_type = new_get_content_type_step(
            step_type="ContentfulGetContentType",
            step_input_type=DeliverySelection,
            annotations={
                "groupId": "contentful",
                "groupLabel": "Contentful",
                "explanation": "Read a published content type.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: GetContentTypeInput(
                selection.space_id, selection.environment_id, selection.resource_id
            ),
            found=self.complete,
        )
        self.list_content_types = new_list_content_types_step(
            step_type="ContentfulListContentTypes",
            step_input_type=DeliverySelection,
            annotations={
                "groupId": "contentful",
                "groupLabel": "Contentful",
                "explanation": "List one page of content types.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: ContentfulPageInput(
                selection.space_id, selection.environment_id, selection.limit, selection.skip
            ),
            listed=self.complete,
        )
        self.get_space = new_get_space_step(
            step_type="ContentfulGetSpace",
            step_input_type=DeliverySelection,
            annotations={
                "groupId": "contentful",
                "groupLabel": "Contentful",
                "explanation": "Read the space metadata.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: GetSpaceInput(selection.space_id),
            found=self.complete,
        )
        self.list_locales = new_list_locales_step(
            step_type="ContentfulListLocales",
            step_input_type=DeliverySelection,
            annotations={
                "groupId": "contentful",
                "groupLabel": "Contentful",
                "explanation": "List one page of environment locales.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: ContentfulPageInput(
                selection.space_id, selection.environment_id, selection.limit, selection.skip
            ),
            listed=self.complete,
        )

    def get_flow_type(self) -> str:
        return "PythonContentfulInspectDelivery"

    def get_steps(self) -> dex.StepList[DeliverySelection]:
        return dex.StepList.start_step(self.select).other_steps(
            self.get_asset,
            self.list_assets,
            self.get_content_type,
            self.list_content_types,
            self.get_space,
            self.list_locales,
            self.complete,
        )
