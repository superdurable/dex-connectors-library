# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import DeleteItemInput, GetItemInput, ItemPage, ItemResult, ItemWriteResult, PutItemInput, ScanItemsInput, UpdateItemInput
from .definitions import CONNECTOR_ID, DEFECT, DELETED, DELETE_ITEM_DEFINITION, FOUND, GET_ITEM_DEFINITION, INVALID_RESPONSE, MISSING, PROVIDER_REJECTED, PUT_ITEM_DEFINITION, SCANNED, SCAN_ITEMS_DEFINITION, UPDATED, UPDATE_ITEM_DEFINITION, WRITTEN

def get_item_found(value: ItemResult, failure: Failure | None = None) -> Case[ItemResult]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_item_found, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def get_item_missing(value: ItemResult, failure: Failure | None = None) -> Case[ItemResult]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_item_missing, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def get_item_provider_rejected(value: ItemResult, failure: Failure | None = None) -> Case[ItemResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_item_provider_rejected, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def get_item_invalid_response(value: ItemResult, failure: Failure | None = None) -> Case[ItemResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_item_invalid_response, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def get_item_defect(value: ItemResult, failure: Failure | None = None) -> Case[ItemResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_item_defect, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def get_item_retry(failure: Failure, after_seconds: float = 0) -> Case[ItemResult]:
    return Case.retry(failure, after_seconds)

setattr(get_item_retry, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def get_item_found_default() -> Case[ItemResult]:
    return Case.branch_result(FOUND, ItemResult(exists=True, item={'pk': {'S': 'example'}}))

setattr(get_item_found_default, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def put_item_written(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(WRITTEN, value, failure)

setattr(put_item_written, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def put_item_provider_rejected(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(put_item_provider_rejected, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def put_item_invalid_response(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(put_item_invalid_response, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def put_item_defect(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(put_item_defect, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def put_item_retry(failure: Failure, after_seconds: float = 0) -> Case[ItemWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(put_item_retry, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def put_item_written_default() -> Case[ItemWriteResult]:
    return Case.branch_result(WRITTEN, ItemWriteResult(applied=True))

setattr(put_item_written_default, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def update_item_updated(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_item_updated, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def update_item_provider_rejected(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_item_provider_rejected, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def update_item_invalid_response(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_item_invalid_response, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def update_item_defect(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_item_defect, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def update_item_retry(failure: Failure, after_seconds: float = 0) -> Case[ItemWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(update_item_retry, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def update_item_updated_default() -> Case[ItemWriteResult]:
    return Case.branch_result(UPDATED, ItemWriteResult(applied=True))

setattr(update_item_updated_default, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def delete_item_deleted(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_item_deleted, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def delete_item_provider_rejected(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_item_provider_rejected, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def delete_item_invalid_response(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_item_invalid_response, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def delete_item_defect(value: ItemWriteResult, failure: Failure | None = None) -> Case[ItemWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_item_defect, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def delete_item_retry(failure: Failure, after_seconds: float = 0) -> Case[ItemWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_item_retry, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def delete_item_deleted_default() -> Case[ItemWriteResult]:
    return Case.branch_result(DELETED, ItemWriteResult(applied=True))

setattr(delete_item_deleted_default, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def scan_items_scanned(value: ItemPage, failure: Failure | None = None) -> Case[ItemPage]:
    return Case.branch_result(SCANNED, value, failure)

setattr(scan_items_scanned, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def scan_items_provider_rejected(value: ItemPage, failure: Failure | None = None) -> Case[ItemPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(scan_items_provider_rejected, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def scan_items_invalid_response(value: ItemPage, failure: Failure | None = None) -> Case[ItemPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(scan_items_invalid_response, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def scan_items_defect(value: ItemPage, failure: Failure | None = None) -> Case[ItemPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(scan_items_defect, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def scan_items_retry(failure: Failure, after_seconds: float = 0) -> Case[ItemPage]:
    return Case.retry(failure, after_seconds)

setattr(scan_items_retry, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

def scan_items_scanned_default() -> Case[ItemPage]:
    return Case.branch_result(SCANNED, ItemPage(items=({'pk': {'S': 'example'}},), count=1, last_evaluated_key={}))

setattr(scan_items_scanned_default, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")


class Mock:

    def __init__(self, connection_name: str = "amazon-dynamodb") -> None:
        self.get_item_script: Query[GetItemInput, ItemResult] = Query(GET_ITEM_DEFINITION)
        self.get_item_script.default(get_item_found_default())
        self.put_item_script: Mutation[PutItemInput, ItemWriteResult] = Mutation(PUT_ITEM_DEFINITION)
        self.put_item_script.default(put_item_written_default())
        self.update_item_script: Mutation[UpdateItemInput, ItemWriteResult] = Mutation(UPDATE_ITEM_DEFINITION)
        self.update_item_script.default(update_item_updated_default())
        self.delete_item_script: Mutation[DeleteItemInput, ItemWriteResult] = Mutation(DELETE_ITEM_DEFINITION)
        self.delete_item_script.default(delete_item_deleted_default())
        self.scan_items_script: Query[ScanItemsInput, ItemPage] = Query(SCAN_ITEMS_DEFINITION)
        self.scan_items_script.default(scan_items_scanned_default())
        self._connection = new_connection_with_operations(
            get_item=self.get_item_script,
            put_item=self.put_item_script,
            update_item=self.update_item_script,
            delete_item=self.delete_item_script,
            scan_items=self.scan_items_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.amazon_dynamodb.dynamodbmock")

__all__ = [
    "Mock",
    "get_item_found",
    "get_item_missing",
    "get_item_provider_rejected",
    "get_item_invalid_response",
    "get_item_defect",
    "get_item_retry",
    "get_item_found_default",
    "put_item_written",
    "put_item_provider_rejected",
    "put_item_invalid_response",
    "put_item_defect",
    "put_item_retry",
    "put_item_written_default",
    "update_item_updated",
    "update_item_provider_rejected",
    "update_item_invalid_response",
    "update_item_defect",
    "update_item_retry",
    "update_item_updated_default",
    "delete_item_deleted",
    "delete_item_provider_rejected",
    "delete_item_invalid_response",
    "delete_item_defect",
    "delete_item_retry",
    "delete_item_deleted_default",
    "scan_items_scanned",
    "scan_items_provider_rejected",
    "scan_items_invalid_response",
    "scan_items_defect",
    "scan_items_retry",
    "scan_items_scanned_default",
]
