# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import GetCollectionInput, GetCollectionItemInput, GetCollectionItemOutput, GetCollectionOutput, ListCollectionItemsInput, ListCollectionItemsOutput, ListCollectionsInput, ListCollectionsOutput
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_COLLECTION_DEFINITION, GET_COLLECTION_ITEM_DEFINITION, GET_LIVE_COLLECTION_ITEM_DEFINITION, INVALID_RESPONSE, LISTED, LIST_COLLECTIONS_DEFINITION, LIST_COLLECTION_ITEMS_DEFINITION, LIST_LIVE_COLLECTION_ITEMS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def list_collection_items_listed(value: ListCollectionItemsOutput, failure: Failure | None = None) -> Case[ListCollectionItemsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_collection_items_listed, '__module__', "dex_connectors.webflow.webflowmock")

def list_collection_items_provider_rejected(value: ListCollectionItemsOutput, failure: Failure | None = None) -> Case[ListCollectionItemsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_collection_items_provider_rejected, '__module__', "dex_connectors.webflow.webflowmock")

def list_collection_items_invalid_response(value: ListCollectionItemsOutput, failure: Failure | None = None) -> Case[ListCollectionItemsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_collection_items_invalid_response, '__module__', "dex_connectors.webflow.webflowmock")

def list_collection_items_defect(value: ListCollectionItemsOutput, failure: Failure | None = None) -> Case[ListCollectionItemsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_collection_items_defect, '__module__', "dex_connectors.webflow.webflowmock")

def list_collection_items_retry(failure: Failure, after_seconds: float = 0) -> Case[ListCollectionItemsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_collection_items_retry, '__module__', "dex_connectors.webflow.webflowmock")

def list_collection_items_default_list_collection_items() -> Case[ListCollectionItemsOutput]:
    return Case.branch_result(LISTED, ListCollectionItemsOutput(data={'items': [{'id': '62b720ef280c7a7a3be8cabe', 'fieldData': {'name': 'Meridian'}}], 'pagination': {'total': 1, 'limit': 100, 'offset': 0}}))

setattr(list_collection_items_default_list_collection_items, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_item_found(value: GetCollectionItemOutput, failure: Failure | None = None) -> Case[GetCollectionItemOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_collection_item_found, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_item_not_found(value: GetCollectionItemOutput, failure: Failure | None = None) -> Case[GetCollectionItemOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_collection_item_not_found, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_item_provider_rejected(value: GetCollectionItemOutput, failure: Failure | None = None) -> Case[GetCollectionItemOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_collection_item_provider_rejected, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_item_invalid_response(value: GetCollectionItemOutput, failure: Failure | None = None) -> Case[GetCollectionItemOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_collection_item_invalid_response, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_item_defect(value: GetCollectionItemOutput, failure: Failure | None = None) -> Case[GetCollectionItemOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_collection_item_defect, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_item_retry(failure: Failure, after_seconds: float = 0) -> Case[GetCollectionItemOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_collection_item_retry, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_item_default_get_collection_item() -> Case[GetCollectionItemOutput]:
    return Case.branch_result(FOUND, GetCollectionItemOutput(data={'id': '62b720ef280c7a7a3be8cabe', 'fieldData': {'name': 'Meridian'}}))

setattr(get_collection_item_default_get_collection_item, '__module__', "dex_connectors.webflow.webflowmock")

def list_collections_listed(value: ListCollectionsOutput, failure: Failure | None = None) -> Case[ListCollectionsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_collections_listed, '__module__', "dex_connectors.webflow.webflowmock")

def list_collections_not_found(value: ListCollectionsOutput, failure: Failure | None = None) -> Case[ListCollectionsOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_collections_not_found, '__module__', "dex_connectors.webflow.webflowmock")

def list_collections_provider_rejected(value: ListCollectionsOutput, failure: Failure | None = None) -> Case[ListCollectionsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_collections_provider_rejected, '__module__', "dex_connectors.webflow.webflowmock")

def list_collections_invalid_response(value: ListCollectionsOutput, failure: Failure | None = None) -> Case[ListCollectionsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_collections_invalid_response, '__module__', "dex_connectors.webflow.webflowmock")

def list_collections_defect(value: ListCollectionsOutput, failure: Failure | None = None) -> Case[ListCollectionsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_collections_defect, '__module__', "dex_connectors.webflow.webflowmock")

def list_collections_retry(failure: Failure, after_seconds: float = 0) -> Case[ListCollectionsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_collections_retry, '__module__', "dex_connectors.webflow.webflowmock")

def list_collections_default_list_collections() -> Case[ListCollectionsOutput]:
    return Case.branch_result(LISTED, ListCollectionsOutput(data={'collections': [{'id': '62b720ef280c7a7a3be8cabe', 'displayName': 'Articles'}]}))

setattr(list_collections_default_list_collections, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_found(value: GetCollectionOutput, failure: Failure | None = None) -> Case[GetCollectionOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_collection_found, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_not_found(value: GetCollectionOutput, failure: Failure | None = None) -> Case[GetCollectionOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_collection_not_found, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_provider_rejected(value: GetCollectionOutput, failure: Failure | None = None) -> Case[GetCollectionOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_collection_provider_rejected, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_invalid_response(value: GetCollectionOutput, failure: Failure | None = None) -> Case[GetCollectionOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_collection_invalid_response, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_defect(value: GetCollectionOutput, failure: Failure | None = None) -> Case[GetCollectionOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_collection_defect, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_retry(failure: Failure, after_seconds: float = 0) -> Case[GetCollectionOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_collection_retry, '__module__', "dex_connectors.webflow.webflowmock")

def get_collection_default_get_collection() -> Case[GetCollectionOutput]:
    return Case.branch_result(FOUND, GetCollectionOutput(data={'id': '62b720ef280c7a7a3be8cabe', 'displayName': 'Articles', 'fields': []}))

setattr(get_collection_default_get_collection, '__module__', "dex_connectors.webflow.webflowmock")

def list_live_collection_items_listed(value: ListCollectionItemsOutput, failure: Failure | None = None) -> Case[ListCollectionItemsOutput]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_live_collection_items_listed, '__module__', "dex_connectors.webflow.webflowmock")

def list_live_collection_items_provider_rejected(value: ListCollectionItemsOutput, failure: Failure | None = None) -> Case[ListCollectionItemsOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_live_collection_items_provider_rejected, '__module__', "dex_connectors.webflow.webflowmock")

def list_live_collection_items_invalid_response(value: ListCollectionItemsOutput, failure: Failure | None = None) -> Case[ListCollectionItemsOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_live_collection_items_invalid_response, '__module__', "dex_connectors.webflow.webflowmock")

def list_live_collection_items_defect(value: ListCollectionItemsOutput, failure: Failure | None = None) -> Case[ListCollectionItemsOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_live_collection_items_defect, '__module__', "dex_connectors.webflow.webflowmock")

def list_live_collection_items_retry(failure: Failure, after_seconds: float = 0) -> Case[ListCollectionItemsOutput]:
    return Case.retry(failure, after_seconds)

setattr(list_live_collection_items_retry, '__module__', "dex_connectors.webflow.webflowmock")

def list_live_collection_items_default_list_live_collection_items() -> Case[ListCollectionItemsOutput]:
    return Case.branch_result(LISTED, ListCollectionItemsOutput(data={'items': [{'id': '62b720ef280c7a7a3be8cabe', 'fieldData': {'name': 'Meridian'}}], 'pagination': {'total': 1, 'limit': 100, 'offset': 0}}))

setattr(list_live_collection_items_default_list_live_collection_items, '__module__', "dex_connectors.webflow.webflowmock")

def get_live_collection_item_found(value: GetCollectionItemOutput, failure: Failure | None = None) -> Case[GetCollectionItemOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_live_collection_item_found, '__module__', "dex_connectors.webflow.webflowmock")

def get_live_collection_item_not_found(value: GetCollectionItemOutput, failure: Failure | None = None) -> Case[GetCollectionItemOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_live_collection_item_not_found, '__module__', "dex_connectors.webflow.webflowmock")

def get_live_collection_item_provider_rejected(value: GetCollectionItemOutput, failure: Failure | None = None) -> Case[GetCollectionItemOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_live_collection_item_provider_rejected, '__module__', "dex_connectors.webflow.webflowmock")

def get_live_collection_item_invalid_response(value: GetCollectionItemOutput, failure: Failure | None = None) -> Case[GetCollectionItemOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_live_collection_item_invalid_response, '__module__', "dex_connectors.webflow.webflowmock")

def get_live_collection_item_defect(value: GetCollectionItemOutput, failure: Failure | None = None) -> Case[GetCollectionItemOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_live_collection_item_defect, '__module__', "dex_connectors.webflow.webflowmock")

def get_live_collection_item_retry(failure: Failure, after_seconds: float = 0) -> Case[GetCollectionItemOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_live_collection_item_retry, '__module__', "dex_connectors.webflow.webflowmock")

def get_live_collection_item_default_get_live_collection_item() -> Case[GetCollectionItemOutput]:
    return Case.branch_result(FOUND, GetCollectionItemOutput(data={'id': '62b720ef280c7a7a3be8cabe', 'fieldData': {'name': 'Meridian'}}))

setattr(get_live_collection_item_default_get_live_collection_item, '__module__', "dex_connectors.webflow.webflowmock")


class Mock:

    def __init__(self, connection_name: str = "webflow") -> None:
        self.list_collection_items_script: Query[ListCollectionItemsInput, ListCollectionItemsOutput] = Query(LIST_COLLECTION_ITEMS_DEFINITION)
        self.list_collection_items_script.default(list_collection_items_default_list_collection_items())
        self.get_collection_item_script: Query[GetCollectionItemInput, GetCollectionItemOutput] = Query(GET_COLLECTION_ITEM_DEFINITION)
        self.get_collection_item_script.default(get_collection_item_default_get_collection_item())
        self.list_collections_script: Query[ListCollectionsInput, ListCollectionsOutput] = Query(LIST_COLLECTIONS_DEFINITION)
        self.list_collections_script.default(list_collections_default_list_collections())
        self.get_collection_script: Query[GetCollectionInput, GetCollectionOutput] = Query(GET_COLLECTION_DEFINITION)
        self.get_collection_script.default(get_collection_default_get_collection())
        self.list_live_collection_items_script: Query[ListCollectionItemsInput, ListCollectionItemsOutput] = Query(LIST_LIVE_COLLECTION_ITEMS_DEFINITION)
        self.list_live_collection_items_script.default(list_live_collection_items_default_list_live_collection_items())
        self.get_live_collection_item_script: Query[GetCollectionItemInput, GetCollectionItemOutput] = Query(GET_LIVE_COLLECTION_ITEM_DEFINITION)
        self.get_live_collection_item_script.default(get_live_collection_item_default_get_live_collection_item())
        self._connection = new_connection_with_operations(
            list_collection_items=self.list_collection_items_script,
            get_collection_item=self.get_collection_item_script,
            list_collections=self.list_collections_script,
            get_collection=self.get_collection_script,
            list_live_collection_items=self.list_live_collection_items_script,
            get_live_collection_item=self.get_live_collection_item_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.webflow.webflowmock")

__all__ = [
    "Mock",
    "list_collection_items_listed",
    "list_collection_items_provider_rejected",
    "list_collection_items_invalid_response",
    "list_collection_items_defect",
    "list_collection_items_retry",
    "list_collection_items_default_list_collection_items",
    "get_collection_item_found",
    "get_collection_item_not_found",
    "get_collection_item_provider_rejected",
    "get_collection_item_invalid_response",
    "get_collection_item_defect",
    "get_collection_item_retry",
    "get_collection_item_default_get_collection_item",
    "list_collections_listed",
    "list_collections_not_found",
    "list_collections_provider_rejected",
    "list_collections_invalid_response",
    "list_collections_defect",
    "list_collections_retry",
    "list_collections_default_list_collections",
    "get_collection_found",
    "get_collection_not_found",
    "get_collection_provider_rejected",
    "get_collection_invalid_response",
    "get_collection_defect",
    "get_collection_retry",
    "get_collection_default_get_collection",
    "list_live_collection_items_listed",
    "list_live_collection_items_provider_rejected",
    "list_live_collection_items_invalid_response",
    "list_live_collection_items_defect",
    "list_live_collection_items_retry",
    "list_live_collection_items_default_list_live_collection_items",
    "get_live_collection_item_found",
    "get_live_collection_item_not_found",
    "get_live_collection_item_provider_rejected",
    "get_live_collection_item_invalid_response",
    "get_live_collection_item_defect",
    "get_live_collection_item_retry",
    "get_live_collection_item_default_get_live_collection_item",
]
