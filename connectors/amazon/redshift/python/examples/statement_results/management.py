# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Redshift Data API statement management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.amazon_redshift import (
    CancelStatementInput,
    Connection,
    DescribeStatementInput,
    ExecuteStatementInput,
    ListStatementsInput,
    StatementCancellation,
    StatementIdentity,
    StatementPage,
    StatementStatus,
    new_cancel_statement_step,
    new_describe_statement_step,
    new_execute_statement_step,
    new_list_statements_step,
)

CONNECTION_NAME = "amazon-redshift"


# dex:group group-id:redshift-statements group-label:"Redshift Statements"
# dex:explanation text:"Return the submitted result."
class _ExecuteStatementCompleted(dex.Step[MutationResult[StatementIdentity]]):
    def execute(self, context: dex.Context, input: MutationResult[StatementIdentity]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ExecuteStatementFlow(dex.Flow[ExecuteStatementInput]):
    """Submit a SQL statement and return its provider ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ExecuteStatementCompleted()
        self._operation = new_execute_statement_step(
            step_type="RedshiftExecuteStatement",
            step_input_type=ExecuteStatementInput,
            annotations={
                "groupId": "redshift-statements",
                "groupLabel": "Redshift Statements",
                "explanation": "Submit a SQL statement and return its provider ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            submitted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedshiftExecuteStatementPython"

    def get_steps(self) -> dex.StepList[ExecuteStatementInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:redshift-statements group-label:"Redshift Statements"
# dex:explanation text:"Return the described result."
class _DescribeStatementCompleted(dex.Step[QueryResult[StatementStatus]]):
    def execute(self, context: dex.Context, input: QueryResult[StatementStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DescribeStatementFlow(dex.Flow[DescribeStatementInput]):
    """Read the status of the specified statement."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DescribeStatementCompleted()
        self._operation = new_describe_statement_step(
            step_type="RedshiftDescribeStatement",
            step_input_type=DescribeStatementInput,
            annotations={
                "groupId": "redshift-statements",
                "groupLabel": "Redshift Statements",
                "explanation": "Read the status of the specified statement.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            described=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedshiftDescribeStatementPython"

    def get_steps(self) -> dex.StepList[DescribeStatementInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:redshift-statements group-label:"Redshift Statements"
# dex:explanation text:"Return the listed result."
class _ListStatementsCompleted(dex.Step[QueryResult[StatementPage]]):
    def execute(self, context: dex.Context, input: QueryResult[StatementPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListStatementsFlow(dex.Flow[ListStatementsInput]):
    """Read one page of statement IDs and statuses."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListStatementsCompleted()
        self._operation = new_list_statements_step(
            step_type="RedshiftListStatements",
            step_input_type=ListStatementsInput,
            annotations={
                "groupId": "redshift-statements",
                "groupLabel": "Redshift Statements",
                "explanation": "Read one page of statement IDs and statuses.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedshiftListStatementsPython"

    def get_steps(self) -> dex.StepList[ListStatementsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:redshift-statements group-label:"Redshift Statements"
# dex:explanation text:"Return the canceled result."
class _CancelStatementCompleted(dex.Step[MutationResult[StatementCancellation]]):
    def execute(self, context: dex.Context, input: MutationResult[StatementCancellation]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelStatementFlow(dex.Flow[CancelStatementInput]):
    """Cancel the specified statement and confirm its state."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelStatementCompleted()
        self._operation = new_cancel_statement_step(
            step_type="RedshiftCancelStatement",
            step_input_type=CancelStatementInput,
            annotations={
                "groupId": "redshift-statements",
                "groupLabel": "Redshift Statements",
                "explanation": "Cancel the specified statement and confirm its state.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            canceled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "RedshiftCancelStatementPython"

    def get_steps(self) -> dex.StepList[CancelStatementInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
