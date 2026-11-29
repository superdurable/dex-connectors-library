# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Discover the schema of the first CMS collection in a Webflow site."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.webflow import (
    Connection,
    GetCollectionInput,
    GetCollectionOutput,
    ListCollectionsInput,
    ListCollectionsOutput,
    new_get_collection_step,
    new_list_collections_step,
)

CONNECTION_NAME = "webflow"


# dex:group group-id:webflow group-label:"Webflow"
# dex:explanation text:"Select the first collection or complete with an empty schema."
class SelectCollection(dex.Step[QueryResult[ListCollectionsOutput]]):
    def get_step_type(self) -> str:
        return "SelectWebflowCollection"

    def execute(self, context: dex.Context, input: QueryResult[ListCollectionsOutput]) -> dex.StepDecision:
        collections = input.value.data["collections"]
        if not isinstance(collections, list):
            raise ValueError("Webflow collection list must contain an array")
        if not collections:
            return dex.graceful_complete(GetCollectionOutput())
        return dex.go_to(dex.StepRef("ReadWebflowCollectionSchema"), GetCollectionInput(collections[0]["id"]))


# dex:group group-id:webflow group-label:"Webflow"
# dex:explanation text:"Complete with the collection and its field definitions."
class ReturnSchema(dex.Step[QueryResult[GetCollectionOutput]]):
    def get_step_type(self) -> str:
        return "ReturnWebflowCollectionSchema"

    def execute(self, context: dex.Context, input: QueryResult[GetCollectionOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CollectionSchemaFlow(dex.Flow[ListCollectionsInput]):
    """Read the first collection schema for a site, or return empty data for an empty site."""

    def __init__(self, connection: Connection) -> None:
        self.select = SelectCollection()
        self.complete = ReturnSchema()
        self.list_collections = new_list_collections_step(
            step_type="ListWebflowSiteCollections",
            step_input_type=ListCollectionsInput,
            annotations={
                "groupId": "webflow",
                "groupLabel": "Webflow",
                "explanation": "List the site's CMS collections.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda site: site,
            listed=self.select,
        )
        self.get_collection = new_get_collection_step(
            step_type="ReadWebflowCollectionSchema",
            step_input_type=GetCollectionInput,
            annotations={
                "groupId": "webflow",
                "groupLabel": "Webflow",
                "explanation": "Read the selected collection schema.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda collection: collection,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        return "WebflowCollectionSchema"

    def get_steps(self) -> dex.StepList[ListCollectionsInput]:
        return dex.StepList.start_step(self.list_collections).other_steps(
            self.select, self.get_collection, self.complete
        )
