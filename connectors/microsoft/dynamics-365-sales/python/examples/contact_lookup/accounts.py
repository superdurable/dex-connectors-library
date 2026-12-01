# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Dynamics 365 Sales account management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.microsoft_dynamics_365_sales import (
    Account,
    AccountDeletion,
    Accounts,
    Connection,
    CreateAccountInput,
    DeleteAccountInput,
    GetAccountInput,
    ListAccountsInput,
    UpdateAccountInput,
    new_create_account_step,
    new_delete_account_step,
    new_get_account_step,
    new_list_accounts_step,
    new_update_account_step,
)

CONNECTION_NAME = "microsoft-dynamics-365-sales"


# dex:group group-id:dataverse-accounts group-label:"Dataverse accounts"
# dex:explanation text:"Return the listed result."
class _ListAccountsCompleted(dex.Step[QueryResult[Accounts]]):
    def execute(self, context: dex.Context, input: QueryResult[Accounts]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListAccountsFlow(dex.Flow[ListAccountsInput]):
    """Read a bounded set of Dataverse accounts."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListAccountsCompleted()
        self._operation = new_list_accounts_step(
            step_type="Dynamics365SalesListAccounts",
            step_input_type=ListAccountsInput,
            annotations={
                "groupId": "dataverse-accounts",
                "groupLabel": "Dataverse accounts",
                "explanation": "Read a bounded set of Dataverse accounts.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "Dynamics365SalesListAccountsPython"

    def get_steps(self) -> dex.StepList[ListAccountsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dataverse-accounts group-label:"Dataverse accounts"
# dex:explanation text:"Return the found result."
class _GetAccountCompleted(dex.Step[QueryResult[Account]]):
    def execute(self, context: dex.Context, input: QueryResult[Account]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetAccountFlow(dex.Flow[GetAccountInput]):
    """Read one Dataverse account by UUID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetAccountCompleted()
        self._operation = new_get_account_step(
            step_type="Dynamics365SalesGetAccount",
            step_input_type=GetAccountInput,
            annotations={
                "groupId": "dataverse-accounts",
                "groupLabel": "Dataverse accounts",
                "explanation": "Read one Dataverse account by UUID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "Dynamics365SalesGetAccountPython"

    def get_steps(self) -> dex.StepList[GetAccountInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dataverse-accounts group-label:"Dataverse accounts"
# dex:explanation text:"Return the created result."
class _CreateAccountCompleted(dex.Step[MutationResult[Account]]):
    def execute(self, context: dex.Context, input: MutationResult[Account]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateAccountFlow(dex.Flow[CreateAccountInput]):
    """Create one account at a stable Dataverse UUID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateAccountCompleted()
        self._operation = new_create_account_step(
            step_type="Dynamics365SalesCreateAccount",
            step_input_type=CreateAccountInput,
            annotations={
                "groupId": "dataverse-accounts",
                "groupLabel": "Dataverse accounts",
                "explanation": "Create one account at a stable Dataverse UUID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "Dynamics365SalesCreateAccountPython"

    def get_steps(self) -> dex.StepList[CreateAccountInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dataverse-accounts group-label:"Dataverse accounts"
# dex:explanation text:"Return the updated result."
class _UpdateAccountCompleted(dex.Step[MutationResult[Account]]):
    def execute(self, context: dex.Context, input: MutationResult[Account]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAccountFlow(dex.Flow[UpdateAccountInput]):
    """Replace the name of an existing Dataverse account."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAccountCompleted()
        self._operation = new_update_account_step(
            step_type="Dynamics365SalesUpdateAccount",
            step_input_type=UpdateAccountInput,
            annotations={
                "groupId": "dataverse-accounts",
                "groupLabel": "Dataverse accounts",
                "explanation": "Replace the name of an existing Dataverse account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "Dynamics365SalesUpdateAccountPython"

    def get_steps(self) -> dex.StepList[UpdateAccountInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:dataverse-accounts group-label:"Dataverse accounts"
# dex:explanation text:"Return the deleted result."
class _DeleteAccountCompleted(dex.Step[MutationResult[AccountDeletion]]):
    def execute(self, context: dex.Context, input: MutationResult[AccountDeletion]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteAccountFlow(dex.Flow[DeleteAccountInput]):
    """Delete the account if present."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteAccountCompleted()
        self._operation = new_delete_account_step(
            step_type="Dynamics365SalesDeleteAccount",
            step_input_type=DeleteAccountInput,
            annotations={
                "groupId": "dataverse-accounts",
                "groupLabel": "Dataverse accounts",
                "explanation": "Delete the account if present.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "Dynamics365SalesDeleteAccountPython"

    def get_steps(self) -> dex.StepList[DeleteAccountInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
