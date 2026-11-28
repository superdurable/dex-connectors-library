# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first account on a selected page."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.activecampaign import (
    AccountMetadata,
    AccountsPage,
    Connection,
    GetAccountInput,
    ListAccountsInput,
    new_get_account_step,
    new_list_accounts_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class AccountPageSelection:
    """Select a zero-based offset and page size for the account inspection."""

    offset: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class AccountInspection:
    """The selected account, or an empty result when the page has no rows."""

    record: AccountMetadata | None = None


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the page to inspect."
class _StartPage(dex.Step[AccountPageSelection]):
    def get_step_type(self) -> str:
        return "StartAccountPage"

    def execute(self, context: dex.Context, input: AccountPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListAccounts"), ListAccountsInput(offset=input.offset, limit=input.limit)
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectAccount(dex.Step[QueryResult[AccountsPage]]):
    def get_step_type(self) -> str:
        return "SelectAccount"

    def execute(self, context: dex.Context, input: QueryResult[AccountsPage]) -> dex.StepDecision:
        if not input.value.accounts:
            return dex.graceful_complete(AccountInspection())
        return dex.go_to(dex.StepRef("GetAccount"), GetAccountInput(account_id=input.value.accounts[0].id))


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnAccount(dex.Step[QueryResult[AccountMetadata]]):
    def get_step_type(self) -> str:
        return "ReturnAccount"

    def execute(self, context: dex.Context, input: QueryResult[AccountMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(AccountInspection(input.value))


class AccountInspectionFlow(dex.Flow[AccountPageSelection]):
    """List accounts and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectAccount()
        self.complete = _ReturnAccount()
        self.page = new_list_accounts_step(
            step_type="ListAccounts",
            step_input_type=ListAccountsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected page of accounts.",
            },
        )
        self.detail = new_get_account_step(
            step_type="GetAccount",
            step_input_type=GetAccountInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Look up the selected account by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignAccountInspectionPython"

    def get_steps(self) -> dex.StepList[AccountPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
