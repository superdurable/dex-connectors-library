# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import IndexPage, IndexSummary, ListIndicesInput, ObjectInput, ObjectRecord, PartialUpdateObjectInput, SaveObjectInput, SavedObject, SearchHit, SearchInput, SearchPage
from .definitions import CONNECTOR_ID, DEFECT, DELETED, DELETE_OBJECT_DEFINITION, FOUND, GET_OBJECT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_INDICES_DEFINITION, MISSING, PARTIAL_UPDATE_OBJECT_DEFINITION, PROVIDER_REJECTED, SAVED, SAVE_OBJECT_DEFINITION, SEARCHED, SEARCH_DEFINITION, UPDATED

def delete_object_deleted(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_object_deleted, '__module__', "dex_connectors.algolia.algoliamock")

def delete_object_provider_rejected(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_object_provider_rejected, '__module__', "dex_connectors.algolia.algoliamock")

def delete_object_invalid_response(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_object_invalid_response, '__module__', "dex_connectors.algolia.algoliamock")

def delete_object_defect(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_object_defect, '__module__', "dex_connectors.algolia.algoliamock")

def delete_object_retry(failure: Failure, after_seconds: float = 0) -> Case[SavedObject]:
    return Case.retry(failure, after_seconds)

setattr(delete_object_retry, '__module__', "dex_connectors.algolia.algoliamock")

def delete_object_deleted_default_object() -> Case[SavedObject]:
    return Case.branch_result(DELETED, SavedObject(object_id='product-1', task_id=1514562690003))

setattr(delete_object_deleted_default_object, '__module__', "dex_connectors.algolia.algoliamock")

def get_object_found(value: ObjectRecord, failure: Failure | None = None) -> Case[ObjectRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_object_found, '__module__', "dex_connectors.algolia.algoliamock")

def get_object_missing(value: ObjectRecord, failure: Failure | None = None) -> Case[ObjectRecord]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_object_missing, '__module__', "dex_connectors.algolia.algoliamock")

def get_object_provider_rejected(value: ObjectRecord, failure: Failure | None = None) -> Case[ObjectRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_object_provider_rejected, '__module__', "dex_connectors.algolia.algoliamock")

def get_object_invalid_response(value: ObjectRecord, failure: Failure | None = None) -> Case[ObjectRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_object_invalid_response, '__module__', "dex_connectors.algolia.algoliamock")

def get_object_defect(value: ObjectRecord, failure: Failure | None = None) -> Case[ObjectRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_object_defect, '__module__', "dex_connectors.algolia.algoliamock")

def get_object_retry(failure: Failure, after_seconds: float = 0) -> Case[ObjectRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_object_retry, '__module__', "dex_connectors.algolia.algoliamock")

def get_object_found_default_object() -> Case[ObjectRecord]:
    return Case.branch_result(FOUND, ObjectRecord(object_id='product-1', name='Meridian notebook'))

setattr(get_object_found_default_object, '__module__', "dex_connectors.algolia.algoliamock")

def list_indices_listed(value: IndexPage, failure: Failure | None = None) -> Case[IndexPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_indices_listed, '__module__', "dex_connectors.algolia.algoliamock")

def list_indices_provider_rejected(value: IndexPage, failure: Failure | None = None) -> Case[IndexPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_indices_provider_rejected, '__module__', "dex_connectors.algolia.algoliamock")

def list_indices_invalid_response(value: IndexPage, failure: Failure | None = None) -> Case[IndexPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_indices_invalid_response, '__module__', "dex_connectors.algolia.algoliamock")

def list_indices_defect(value: IndexPage, failure: Failure | None = None) -> Case[IndexPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_indices_defect, '__module__', "dex_connectors.algolia.algoliamock")

def list_indices_retry(failure: Failure, after_seconds: float = 0) -> Case[IndexPage]:
    return Case.retry(failure, after_seconds)

setattr(list_indices_retry, '__module__', "dex_connectors.algolia.algoliamock")

def list_indices_listed_default_indices() -> Case[IndexPage]:
    return Case.branch_result(LISTED, IndexPage(items=(IndexSummary(name='products', entries=42),), nb_pages=1))

setattr(list_indices_listed_default_indices, '__module__', "dex_connectors.algolia.algoliamock")

def partial_update_object_updated(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(UPDATED, value, failure)

setattr(partial_update_object_updated, '__module__', "dex_connectors.algolia.algoliamock")

def partial_update_object_provider_rejected(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(partial_update_object_provider_rejected, '__module__', "dex_connectors.algolia.algoliamock")

def partial_update_object_invalid_response(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(partial_update_object_invalid_response, '__module__', "dex_connectors.algolia.algoliamock")

def partial_update_object_defect(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(partial_update_object_defect, '__module__', "dex_connectors.algolia.algoliamock")

def partial_update_object_retry(failure: Failure, after_seconds: float = 0) -> Case[SavedObject]:
    return Case.retry(failure, after_seconds)

setattr(partial_update_object_retry, '__module__', "dex_connectors.algolia.algoliamock")

def partial_update_object_updated_default_object() -> Case[SavedObject]:
    return Case.branch_result(UPDATED, SavedObject(object_id='product-1', task_id=1514562690002))

setattr(partial_update_object_updated_default_object, '__module__', "dex_connectors.algolia.algoliamock")

def save_object_saved(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(SAVED, value, failure)

setattr(save_object_saved, '__module__', "dex_connectors.algolia.algoliamock")

def save_object_provider_rejected(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(save_object_provider_rejected, '__module__', "dex_connectors.algolia.algoliamock")

def save_object_invalid_response(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(save_object_invalid_response, '__module__', "dex_connectors.algolia.algoliamock")

def save_object_defect(value: SavedObject, failure: Failure | None = None) -> Case[SavedObject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(save_object_defect, '__module__', "dex_connectors.algolia.algoliamock")

def save_object_retry(failure: Failure, after_seconds: float = 0) -> Case[SavedObject]:
    return Case.retry(failure, after_seconds)

setattr(save_object_retry, '__module__', "dex_connectors.algolia.algoliamock")

def save_object_saved_default_object() -> Case[SavedObject]:
    return Case.branch_result(SAVED, SavedObject(object_id='product-1', task_id=1514562690001))

setattr(save_object_saved_default_object, '__module__', "dex_connectors.algolia.algoliamock")

def search_searched(value: SearchPage, failure: Failure | None = None) -> Case[SearchPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_searched, '__module__', "dex_connectors.algolia.algoliamock")

def search_provider_rejected(value: SearchPage, failure: Failure | None = None) -> Case[SearchPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_provider_rejected, '__module__', "dex_connectors.algolia.algoliamock")

def search_invalid_response(value: SearchPage, failure: Failure | None = None) -> Case[SearchPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_invalid_response, '__module__', "dex_connectors.algolia.algoliamock")

def search_defect(value: SearchPage, failure: Failure | None = None) -> Case[SearchPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_defect, '__module__', "dex_connectors.algolia.algoliamock")

def search_retry(failure: Failure, after_seconds: float = 0) -> Case[SearchPage]:
    return Case.retry(failure, after_seconds)

setattr(search_retry, '__module__', "dex_connectors.algolia.algoliamock")

def search_searched_default_index() -> Case[SearchPage]:
    return Case.branch_result(SEARCHED, SearchPage(nb_hits=1, hits=(SearchHit(object_id='product-1', name='Meridian notebook'),)))

setattr(search_searched_default_index, '__module__', "dex_connectors.algolia.algoliamock")


class Mock:

    def __init__(self, connection_name: str = "algolia") -> None:
        self.delete_object_script: Mutation[ObjectInput, SavedObject] = Mutation(DELETE_OBJECT_DEFINITION)
        self.delete_object_script.default(delete_object_deleted_default_object())
        self.get_object_script: Query[ObjectInput, ObjectRecord] = Query(GET_OBJECT_DEFINITION)
        self.get_object_script.default(get_object_found_default_object())
        self.list_indices_script: Query[ListIndicesInput, IndexPage] = Query(LIST_INDICES_DEFINITION)
        self.list_indices_script.default(list_indices_listed_default_indices())
        self.partial_update_object_script: Mutation[PartialUpdateObjectInput, SavedObject] = Mutation(PARTIAL_UPDATE_OBJECT_DEFINITION)
        self.partial_update_object_script.default(partial_update_object_updated_default_object())
        self.save_object_script: Mutation[SaveObjectInput, SavedObject] = Mutation(SAVE_OBJECT_DEFINITION)
        self.save_object_script.default(save_object_saved_default_object())
        self.search_script: Query[SearchInput, SearchPage] = Query(SEARCH_DEFINITION)
        self.search_script.default(search_searched_default_index())
        self._connection = new_connection_with_operations(
            delete_object=self.delete_object_script,
            get_object=self.get_object_script,
            list_indices=self.list_indices_script,
            partial_update_object=self.partial_update_object_script,
            save_object=self.save_object_script,
            search=self.search_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.algolia.algoliamock")

__all__ = [
    "Mock",
    "delete_object_deleted",
    "delete_object_provider_rejected",
    "delete_object_invalid_response",
    "delete_object_defect",
    "delete_object_retry",
    "delete_object_deleted_default_object",
    "get_object_found",
    "get_object_missing",
    "get_object_provider_rejected",
    "get_object_invalid_response",
    "get_object_defect",
    "get_object_retry",
    "get_object_found_default_object",
    "list_indices_listed",
    "list_indices_provider_rejected",
    "list_indices_invalid_response",
    "list_indices_defect",
    "list_indices_retry",
    "list_indices_listed_default_indices",
    "partial_update_object_updated",
    "partial_update_object_provider_rejected",
    "partial_update_object_invalid_response",
    "partial_update_object_defect",
    "partial_update_object_retry",
    "partial_update_object_updated_default_object",
    "save_object_saved",
    "save_object_provider_rejected",
    "save_object_invalid_response",
    "save_object_defect",
    "save_object_retry",
    "save_object_saved_default_object",
    "search_searched",
    "search_provider_rejected",
    "search_invalid_response",
    "search_defect",
    "search_retry",
    "search_searched_default_index",
]
