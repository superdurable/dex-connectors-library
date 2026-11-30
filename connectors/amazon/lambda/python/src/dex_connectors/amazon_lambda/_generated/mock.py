# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import DeleteFunctionInput, FunctionDetails, FunctionPage, FunctionWriteResult, GetFunctionInput, ListFunctionsInput, UpdateFunctionDescriptionInput
from .definitions import CONNECTOR_ID, DEFECT, DELETED, DELETE_FUNCTION_DEFINITION, FOUND, GET_FUNCTION_DEFINITION, INVALID_RESPONSE, LISTED, LIST_FUNCTIONS_DEFINITION, MISSING, PROVIDER_REJECTED, UPDATED, UPDATE_FUNCTION_DESCRIPTION_DEFINITION

def get_function_found(value: FunctionDetails, failure: Failure | None = None) -> Case[FunctionDetails]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_function_found, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def get_function_missing(value: FunctionDetails, failure: Failure | None = None) -> Case[FunctionDetails]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_function_missing, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def get_function_provider_rejected(value: FunctionDetails, failure: Failure | None = None) -> Case[FunctionDetails]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_function_provider_rejected, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def get_function_invalid_response(value: FunctionDetails, failure: Failure | None = None) -> Case[FunctionDetails]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_function_invalid_response, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def get_function_defect(value: FunctionDetails, failure: Failure | None = None) -> Case[FunctionDetails]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_function_defect, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def get_function_retry(failure: Failure, after_seconds: float = 0) -> Case[FunctionDetails]:
    return Case.retry(failure, after_seconds)

setattr(get_function_retry, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def get_function_found_default() -> Case[FunctionDetails]:
    return Case.branch_result(FOUND, FunctionDetails(name='example-function', arn='arn:aws:lambda:us-east-1:123456789012:function:example-function'))

setattr(get_function_found_default, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def list_functions_listed(value: FunctionPage, failure: Failure | None = None) -> Case[FunctionPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_functions_listed, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def list_functions_provider_rejected(value: FunctionPage, failure: Failure | None = None) -> Case[FunctionPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_functions_provider_rejected, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def list_functions_invalid_response(value: FunctionPage, failure: Failure | None = None) -> Case[FunctionPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_functions_invalid_response, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def list_functions_defect(value: FunctionPage, failure: Failure | None = None) -> Case[FunctionPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_functions_defect, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def list_functions_retry(failure: Failure, after_seconds: float = 0) -> Case[FunctionPage]:
    return Case.retry(failure, after_seconds)

setattr(list_functions_retry, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def list_functions_listed_default() -> Case[FunctionPage]:
    return Case.branch_result(LISTED, FunctionPage(functions=(FunctionDetails(name='example-function', arn='arn:aws:lambda:us-east-1:123456789012:function:example-function'),), next_marker=''))

setattr(list_functions_listed_default, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def update_function_description_updated(value: FunctionDetails, failure: Failure | None = None) -> Case[FunctionDetails]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_function_description_updated, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def update_function_description_missing(value: FunctionDetails, failure: Failure | None = None) -> Case[FunctionDetails]:
    return Case.branch_result(MISSING, value, failure)

setattr(update_function_description_missing, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def update_function_description_provider_rejected(value: FunctionDetails, failure: Failure | None = None) -> Case[FunctionDetails]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_function_description_provider_rejected, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def update_function_description_invalid_response(value: FunctionDetails, failure: Failure | None = None) -> Case[FunctionDetails]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_function_description_invalid_response, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def update_function_description_defect(value: FunctionDetails, failure: Failure | None = None) -> Case[FunctionDetails]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_function_description_defect, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def update_function_description_retry(failure: Failure, after_seconds: float = 0) -> Case[FunctionDetails]:
    return Case.retry(failure, after_seconds)

setattr(update_function_description_retry, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def update_function_description_updated_default() -> Case[FunctionDetails]:
    return Case.branch_result(UPDATED, FunctionDetails(name='example-function', arn='arn:aws:lambda:us-east-1:123456789012:function:example-function'))

setattr(update_function_description_updated_default, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def delete_function_deleted(value: FunctionWriteResult, failure: Failure | None = None) -> Case[FunctionWriteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_function_deleted, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def delete_function_provider_rejected(value: FunctionWriteResult, failure: Failure | None = None) -> Case[FunctionWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_function_provider_rejected, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def delete_function_defect(value: FunctionWriteResult, failure: Failure | None = None) -> Case[FunctionWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_function_defect, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def delete_function_retry(failure: Failure, after_seconds: float = 0) -> Case[FunctionWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_function_retry, '__module__', "dex_connectors.amazon_lambda.lambdamock")

def delete_function_deleted_default() -> Case[FunctionWriteResult]:
    return Case.branch_result(DELETED, FunctionWriteResult(applied=True))

setattr(delete_function_deleted_default, '__module__', "dex_connectors.amazon_lambda.lambdamock")


class Mock:

    def __init__(self, connection_name: str = "amazon-lambda") -> None:
        self.get_function_script: Query[GetFunctionInput, FunctionDetails] = Query(GET_FUNCTION_DEFINITION)
        self.get_function_script.default(get_function_found_default())
        self.list_functions_script: Query[ListFunctionsInput, FunctionPage] = Query(LIST_FUNCTIONS_DEFINITION)
        self.list_functions_script.default(list_functions_listed_default())
        self.update_function_description_script: Mutation[UpdateFunctionDescriptionInput, FunctionDetails] = Mutation(UPDATE_FUNCTION_DESCRIPTION_DEFINITION)
        self.update_function_description_script.default(update_function_description_updated_default())
        self.delete_function_script: Mutation[DeleteFunctionInput, FunctionWriteResult] = Mutation(DELETE_FUNCTION_DEFINITION)
        self.delete_function_script.default(delete_function_deleted_default())
        self._connection = new_connection_with_operations(
            get_function=self.get_function_script,
            list_functions=self.list_functions_script,
            update_function_description=self.update_function_description_script,
            delete_function=self.delete_function_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.amazon_lambda.lambdamock")

__all__ = [
    "Mock",
    "get_function_found",
    "get_function_missing",
    "get_function_provider_rejected",
    "get_function_invalid_response",
    "get_function_defect",
    "get_function_retry",
    "get_function_found_default",
    "list_functions_listed",
    "list_functions_provider_rejected",
    "list_functions_invalid_response",
    "list_functions_defect",
    "list_functions_retry",
    "list_functions_listed_default",
    "update_function_description_updated",
    "update_function_description_missing",
    "update_function_description_provider_rejected",
    "update_function_description_invalid_response",
    "update_function_description_defect",
    "update_function_description_retry",
    "update_function_description_updated_default",
    "delete_function_deleted",
    "delete_function_provider_rejected",
    "delete_function_defect",
    "delete_function_retry",
    "delete_function_deleted_default",
]
