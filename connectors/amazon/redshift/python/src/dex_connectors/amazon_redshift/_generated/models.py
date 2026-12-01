# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetStatementResultInput identifies a JSON result page by statement UUID and optional token.
@dataclass(frozen=True, slots=True)
class GetStatementResultInput:
    statement_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'statementId'})
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken'})


setattr(GetStatementResultInput, '__module__', 'dex_connectors.amazon_redshift.models')


# StatementResultPage holds one page of Redshift Field rows and a token for the next page.
@dataclass(frozen=True, slots=True)
class StatementResultPage:
    records: tuple[Any, ...] = ()
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken'})
    total_num_rows: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalNumRows'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'records', _replace_nil_slices(self.records, 1))


StatementResultPage.__annotations__['records'] = tuple[Any, ...] | None
StatementResultPage.__dataclass_fields__['records'].type = tuple[Any, ...] | None
setattr(StatementResultPage, '__module__', 'dex_connectors.amazon_redshift.models')


# ExecuteStatementInput submits one SQL statement to a serverless workgroup.
@dataclass(frozen=True, slots=True)
class ExecuteStatementInput:
    # WorkgroupName is the Redshift Serverless workgroup name in the configured Region.
    workgroup_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'workgroupName'})
    # Database is the database selected in Query editor v2.
    database: str = ''
    # SQL is one statement without credentials or other secrets.
    sql: str = ''


setattr(ExecuteStatementInput, '__module__', 'dex_connectors.amazon_redshift.models')


# StatementIdentity contains the ID assigned by Redshift Data API.
@dataclass(frozen=True, slots=True)
class StatementIdentity:
    # ID is the Redshift Data API UUID to describe or fetch results.
    id: str = ''


setattr(StatementIdentity, '__module__', 'dex_connectors.amazon_redshift.models')


# DescribeStatementInput identifies a submitted statement.
@dataclass(frozen=True, slots=True)
class DescribeStatementInput:
    # StatementID is the UUID returned by ExecuteStatement.
    statement_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'statementId'})


setattr(DescribeStatementInput, '__module__', 'dex_connectors.amazon_redshift.models')


# StatementStatus contains the identity and execution status of a statement.
@dataclass(frozen=True, slots=True)
class StatementStatus:
    # ID is the Redshift Data API statement UUID.
    id: str = ''
    # Status is a Redshift execution state such as FINISHED or FAILED.
    status: str = ''
    # HasResultSet reports whether a result page can be fetched.
    has_result_set: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasResultSet'})


setattr(StatementStatus, '__module__', 'dex_connectors.amazon_redshift.models')


# ListStatementsInput selects a bounded page of recent statements.
@dataclass(frozen=True, slots=True)
class ListStatementsInput:
    # MaxResults selects 1 to 100 statements; zero uses the provider page size.
    max_results: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxResults'})
    # NextToken resumes from a prior page; blank starts at the beginning.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken'})


setattr(ListStatementsInput, '__module__', 'dex_connectors.amazon_redshift.models')


# StatementPage contains statement IDs and statuses with a continuation token.
@dataclass(frozen=True, slots=True)
class StatementPage:
    # Statements contains IDs and statuses without SQL text.
    statements: tuple[StatementStatus, ...] = ()
    # NextToken resumes the following page; blank means the list is complete.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'statements', _replace_nil_slices(self.statements, 1))


StatementPage.__annotations__['statements'] = tuple[StatementStatus, ...] | None
StatementPage.__dataclass_fields__['statements'].type = tuple[StatementStatus, ...] | None
setattr(StatementPage, '__module__', 'dex_connectors.amazon_redshift.models')


# CancelStatementInput identifies a running statement to cancel.
@dataclass(frozen=True, slots=True)
class CancelStatementInput:
    # StatementID is the UUID of the running statement.
    statement_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'statementId'})


setattr(CancelStatementInput, '__module__', 'dex_connectors.amazon_redshift.models')


# StatementCancellation reports whether Redshift accepted cancellation.
@dataclass(frozen=True, slots=True)
class StatementCancellation:
    # Canceled reports that cancellation was accepted or the statement is aborted.
    canceled: bool = False


setattr(StatementCancellation, '__module__', 'dex_connectors.amazon_redshift.models')
