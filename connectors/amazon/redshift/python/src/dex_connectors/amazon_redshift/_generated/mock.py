# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CancelStatementInput, DescribeStatementInput, ExecuteStatementInput, GetStatementResultInput, ListStatementsInput, StatementCancellation, StatementIdentity, StatementPage, StatementResultPage, StatementStatus
from .definitions import CONNECTOR_ID, CANCELED, CANCEL_STATEMENT_DEFINITION, DEFECT, DESCRIBED, DESCRIBE_STATEMENT_DEFINITION, EXECUTE_STATEMENT_DEFINITION, FETCHED, GET_STATEMENT_RESULT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_STATEMENTS_DEFINITION, MISSING, NOT_CANCELED, PROVIDER_REJECTED, SUBMITTED

def get_statement_result_fetched(value: StatementResultPage, failure: Failure | None = None) -> Case[StatementResultPage]:
    return Case.branch_result(FETCHED, value, failure)

setattr(get_statement_result_fetched, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def get_statement_result_missing(value: StatementResultPage, failure: Failure | None = None) -> Case[StatementResultPage]:
    return Case.branch_result(MISSING, value, failure)

setattr(get_statement_result_missing, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def get_statement_result_provider_rejected(value: StatementResultPage, failure: Failure | None = None) -> Case[StatementResultPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_statement_result_provider_rejected, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def get_statement_result_invalid_response(value: StatementResultPage, failure: Failure | None = None) -> Case[StatementResultPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_statement_result_invalid_response, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def get_statement_result_defect(value: StatementResultPage, failure: Failure | None = None) -> Case[StatementResultPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_statement_result_defect, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def get_statement_result_retry(failure: Failure, after_seconds: float = 0) -> Case[StatementResultPage]:
    return Case.retry(failure, after_seconds)

setattr(get_statement_result_retry, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def get_statement_result_fetched_default() -> Case[StatementResultPage]:
    return Case.branch_result(FETCHED, StatementResultPage(records=([{'stringValue': 'example'}],), next_token='', total_num_rows=1))

setattr(get_statement_result_fetched_default, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def execute_statement_submitted(value: StatementIdentity, failure: Failure | None = None) -> Case[StatementIdentity]:
    return Case.branch_result(SUBMITTED, value, failure)

setattr(execute_statement_submitted, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def execute_statement_provider_rejected(value: StatementIdentity, failure: Failure | None = None) -> Case[StatementIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(execute_statement_provider_rejected, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def execute_statement_invalid_response(value: StatementIdentity, failure: Failure | None = None) -> Case[StatementIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(execute_statement_invalid_response, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def execute_statement_defect(value: StatementIdentity, failure: Failure | None = None) -> Case[StatementIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(execute_statement_defect, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def execute_statement_retry(failure: Failure, after_seconds: float = 0) -> Case[StatementIdentity]:
    return Case.retry(failure, after_seconds)

setattr(execute_statement_retry, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def execute_statement_submitted_default() -> Case[StatementIdentity]:
    return Case.branch_result(SUBMITTED, StatementIdentity(id='123e4567-e89b-12d3-a456-426614174000'))

setattr(execute_statement_submitted_default, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def describe_statement_described(value: StatementStatus, failure: Failure | None = None) -> Case[StatementStatus]:
    return Case.branch_result(DESCRIBED, value, failure)

setattr(describe_statement_described, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def describe_statement_missing(value: StatementStatus, failure: Failure | None = None) -> Case[StatementStatus]:
    return Case.branch_result(MISSING, value, failure)

setattr(describe_statement_missing, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def describe_statement_provider_rejected(value: StatementStatus, failure: Failure | None = None) -> Case[StatementStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(describe_statement_provider_rejected, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def describe_statement_invalid_response(value: StatementStatus, failure: Failure | None = None) -> Case[StatementStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(describe_statement_invalid_response, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def describe_statement_defect(value: StatementStatus, failure: Failure | None = None) -> Case[StatementStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(describe_statement_defect, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def describe_statement_retry(failure: Failure, after_seconds: float = 0) -> Case[StatementStatus]:
    return Case.retry(failure, after_seconds)

setattr(describe_statement_retry, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def describe_statement_described_default() -> Case[StatementStatus]:
    return Case.branch_result(DESCRIBED, StatementStatus(id='123e4567-e89b-12d3-a456-426614174000', status='FINISHED', has_result_set=True))

setattr(describe_statement_described_default, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def list_statements_listed(value: StatementPage, failure: Failure | None = None) -> Case[StatementPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_statements_listed, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def list_statements_provider_rejected(value: StatementPage, failure: Failure | None = None) -> Case[StatementPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_statements_provider_rejected, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def list_statements_invalid_response(value: StatementPage, failure: Failure | None = None) -> Case[StatementPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_statements_invalid_response, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def list_statements_defect(value: StatementPage, failure: Failure | None = None) -> Case[StatementPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_statements_defect, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def list_statements_retry(failure: Failure, after_seconds: float = 0) -> Case[StatementPage]:
    return Case.retry(failure, after_seconds)

setattr(list_statements_retry, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def list_statements_listed_default() -> Case[StatementPage]:
    return Case.branch_result(LISTED, StatementPage(statements=(StatementStatus(id='123e4567-e89b-12d3-a456-426614174000', status='FINISHED', has_result_set=False),), next_token=''))

setattr(list_statements_listed_default, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def cancel_statement_canceled(value: StatementCancellation, failure: Failure | None = None) -> Case[StatementCancellation]:
    return Case.branch_result(CANCELED, value, failure)

setattr(cancel_statement_canceled, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def cancel_statement_not_canceled(value: StatementCancellation, failure: Failure | None = None) -> Case[StatementCancellation]:
    return Case.branch_result(NOT_CANCELED, value, failure)

setattr(cancel_statement_not_canceled, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def cancel_statement_missing(value: StatementCancellation, failure: Failure | None = None) -> Case[StatementCancellation]:
    return Case.branch_result(MISSING, value, failure)

setattr(cancel_statement_missing, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def cancel_statement_provider_rejected(value: StatementCancellation, failure: Failure | None = None) -> Case[StatementCancellation]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_statement_provider_rejected, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def cancel_statement_invalid_response(value: StatementCancellation, failure: Failure | None = None) -> Case[StatementCancellation]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_statement_invalid_response, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def cancel_statement_defect(value: StatementCancellation, failure: Failure | None = None) -> Case[StatementCancellation]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_statement_defect, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def cancel_statement_retry(failure: Failure, after_seconds: float = 0) -> Case[StatementCancellation]:
    return Case.retry(failure, after_seconds)

setattr(cancel_statement_retry, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

def cancel_statement_canceled_default() -> Case[StatementCancellation]:
    return Case.branch_result(CANCELED, StatementCancellation(canceled=True))

setattr(cancel_statement_canceled_default, '__module__', "dex_connectors.amazon_redshift.redshiftmock")


class Mock:

    def __init__(self, connection_name: str = "amazon-redshift") -> None:
        self.get_statement_result_script: Query[GetStatementResultInput, StatementResultPage] = Query(GET_STATEMENT_RESULT_DEFINITION)
        self.get_statement_result_script.default(get_statement_result_fetched_default())
        self.execute_statement_script: Mutation[ExecuteStatementInput, StatementIdentity] = Mutation(EXECUTE_STATEMENT_DEFINITION)
        self.execute_statement_script.default(execute_statement_submitted_default())
        self.describe_statement_script: Query[DescribeStatementInput, StatementStatus] = Query(DESCRIBE_STATEMENT_DEFINITION)
        self.describe_statement_script.default(describe_statement_described_default())
        self.list_statements_script: Query[ListStatementsInput, StatementPage] = Query(LIST_STATEMENTS_DEFINITION)
        self.list_statements_script.default(list_statements_listed_default())
        self.cancel_statement_script: Mutation[CancelStatementInput, StatementCancellation] = Mutation(CANCEL_STATEMENT_DEFINITION)
        self.cancel_statement_script.default(cancel_statement_canceled_default())
        self._connection = new_connection_with_operations(
            get_statement_result=self.get_statement_result_script,
            execute_statement=self.execute_statement_script,
            describe_statement=self.describe_statement_script,
            list_statements=self.list_statements_script,
            cancel_statement=self.cancel_statement_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.amazon_redshift.redshiftmock")

__all__ = [
    "Mock",
    "get_statement_result_fetched",
    "get_statement_result_missing",
    "get_statement_result_provider_rejected",
    "get_statement_result_invalid_response",
    "get_statement_result_defect",
    "get_statement_result_retry",
    "get_statement_result_fetched_default",
    "execute_statement_submitted",
    "execute_statement_provider_rejected",
    "execute_statement_invalid_response",
    "execute_statement_defect",
    "execute_statement_retry",
    "execute_statement_submitted_default",
    "describe_statement_described",
    "describe_statement_missing",
    "describe_statement_provider_rejected",
    "describe_statement_invalid_response",
    "describe_statement_defect",
    "describe_statement_retry",
    "describe_statement_described_default",
    "list_statements_listed",
    "list_statements_provider_rejected",
    "list_statements_invalid_response",
    "list_statements_defect",
    "list_statements_retry",
    "list_statements_listed_default",
    "cancel_statement_canceled",
    "cancel_statement_not_canceled",
    "cancel_statement_missing",
    "cancel_statement_provider_rejected",
    "cancel_statement_invalid_response",
    "cancel_statement_defect",
    "cancel_statement_retry",
    "cancel_statement_canceled_default",
]
