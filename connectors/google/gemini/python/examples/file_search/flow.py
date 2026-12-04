# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first Gemini File Search store on a requested page."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.google_gemini import (
    Connection,
    CreateFileSearchStoreInput,
    DeleteFileSearchStoreInput,
    DeleteFileSearchStoreOutput,
    FileSearchStore,
    FileSearchStoresPage,
    GetFileSearchStoreInput,
    ListFileSearchStoresInput,
    new_create_file_search_store_step,
    new_delete_file_search_store_step,
    new_get_file_search_store_step,
    new_list_file_search_stores_step,
)

CONNECTION_NAME = "gemini-api"


# dex:group group-id:stores group-label:"Gemini File Search"
# dex:explanation text:"Select the first store or finish when the page is empty."
class _SelectStore(dex.Step[QueryResult[FileSearchStoresPage]]):
    def get_step_type(self) -> str:
        return "SelectGeminiStore"

    def execute(self, context: dex.Context, input: QueryResult[FileSearchStoresPage]) -> dex.StepDecision:
        stores = input.value.file_search_stores
        if not stores:
            return dex.graceful_complete()
        return dex.go_to(dex.StepRef("GetGeminiStore"), GetFileSearchStoreInput(stores[0].name))


# dex:group group-id:stores group-label:"Gemini File Search"
# dex:explanation text:"Return the selected store metadata."
class _ReturnStore(dex.Step[QueryResult[FileSearchStore]]):
    def get_step_type(self) -> str:
        return "ReturnGeminiStore"

    def execute(self, context: dex.Context, input: QueryResult[FileSearchStore]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class InspectFileSearchStoreFlow(dex.Flow[ListFileSearchStoresInput]):
    """List a page and look up its first store through the gemini-api connection."""

    def __init__(self, connection: Connection) -> None:
        self.select = _SelectStore()
        self.complete = _ReturnStore()
        # dex:group group-id:stores group-label:"Gemini File Search"
        # dex:explanation text:"List the requested page of stores."
        self.list_stores = new_list_file_search_stores_step(
            step_type="ListGeminiStores",
            step_input_type=ListFileSearchStoresInput,
            annotations={
                "groupId": "stores",
                "groupLabel": "Gemini File Search",
                "explanation": "List the requested page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda page: page,
            listed=self.select,
        )
        # dex:group group-id:stores group-label:"Gemini File Search"
        # dex:explanation text:"Fetch the selected store by resource name."
        self.get_store = new_get_file_search_store_step(
            step_type="GetGeminiStore",
            step_input_type=GetFileSearchStoreInput,
            annotations={
                "groupId": "stores",
                "groupLabel": "Gemini File Search",
                "explanation": "Read the selected store.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda store: store,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        return "InspectGeminiFileSearchStore"

    def get_steps(self) -> dex.StepList[ListFileSearchStoresInput]:
        return dex.StepList.start_step(self.list_stores).other_steps(
            self.select, self.get_store, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()


# dex:group group-id:stores group-label:"Gemini File Search"
# dex:explanation text:"Return the resource name after Gemini confirms deletion."
class _ReturnDeletedStore(dex.Step[MutationResult[DeleteFileSearchStoreOutput]]):
    def get_step_type(self) -> str:
        return "ReturnDeletedGeminiStore"

    def execute(
        self, context: dex.Context, input: MutationResult[DeleteFileSearchStoreOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class TemporaryFileSearchStoreFlow(dex.Flow[CreateFileSearchStoreInput]):
    """Create an empty store and delete the resource identified in the creation response."""

    def __init__(self, connection: Connection) -> None:
        self.complete = _ReturnDeletedStore()
        # dex:group group-id:stores group-label:"Gemini File Search"
        # dex:explanation text:"Delete the empty store identified in the creation response."
        self.remove = new_delete_file_search_store_step(
            step_type="DeleteTemporaryGeminiStore",
            step_input_type=MutationResult[FileSearchStore],
            annotations={
                "groupId": "stores",
                "groupLabel": "Gemini File Search",
                "explanation": "Delete the newly created store.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda result: DeleteFileSearchStoreInput(result.value.name),
            deleted=self.complete,
        )
        # dex:group group-id:stores group-label:"Gemini File Search"
        # dex:explanation text:"Create an empty store with the supplied display name."
        self.create = new_create_file_search_store_step(
            step_type="CreateTemporaryGeminiStore",
            step_input_type=CreateFileSearchStoreInput,
            annotations={
                "groupId": "stores",
                "groupLabel": "Gemini File Search",
                "explanation": "Create an empty store.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda store: store,
            created=self.remove,
        )

    def get_flow_type(self) -> str:
        return "TemporaryGeminiFileSearchStore"

    def get_steps(self) -> dex.StepList[CreateFileSearchStoreInput]:
        return dex.StepList.start_step(self.create).other_steps(self.remove, self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
