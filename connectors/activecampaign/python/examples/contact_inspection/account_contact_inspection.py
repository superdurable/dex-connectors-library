# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first account-contact association on a selected page."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.activecampaign import (
    AccountContactAssociation,
    AccountContactsPage,
    Connection,
    GetAccountContactInput,
    ListAccountContactsInput,
    new_get_account_contact_step,
    new_list_account_contacts_step,
)

CONNECTION_NAME = "activecampaign"


@dataclass(frozen=True, slots=True)
class AccountContactPageSelection:
    """Select a zero-based offset and page size for the account-contact association inspection."""

    account_id: str = field(default="", metadata={"dex_json_name": "accountId"})
    contact_id: str = field(default="", metadata={"dex_json_name": "contactId"})
    offset: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class AccountContactInspection:
    """The selected account-contact association, or an empty result when the page has no rows."""

    record: AccountContactAssociation | None = None


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Select the page to inspect."
class _StartPage(dex.Step[AccountContactPageSelection]):
    def get_step_type(self) -> str:
        return "StartAccountContactPage"

    def execute(self, context: dex.Context, input: AccountContactPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListAccountContacts"),
            ListAccountContactsInput(
                account_id=input.account_id,
                contact_id=input.contact_id,
                offset=input.offset,
                limit=input.limit,
            ),
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectAccountContact(dex.Step[QueryResult[AccountContactsPage]]):
    def get_step_type(self) -> str:
        return "SelectAccountContact"

    def execute(self, context: dex.Context, input: QueryResult[AccountContactsPage]) -> dex.StepDecision:
        if not input.value.associations:
            return dex.graceful_complete(AccountContactInspection())
        return dex.go_to(
            dex.StepRef("GetAccountContact"),
            GetAccountContactInput(association_id=input.value.associations[0].id),
        )


# dex:group group-id:activecampaign group-label:"ActiveCampaign"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnAccountContact(dex.Step[QueryResult[AccountContactAssociation]]):
    def get_step_type(self) -> str:
        return "ReturnAccountContact"

    def execute(
        self, context: dex.Context, input: QueryResult[AccountContactAssociation]
    ) -> dex.StepDecision:
        return dex.graceful_complete(AccountContactInspection(input.value))


class AccountContactInspectionFlow(dex.Flow[AccountContactPageSelection]):
    """List account-contact associations and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectAccountContact()
        self.complete = _ReturnAccountContact()
        self.page = new_list_account_contacts_step(
            step_type="ListAccountContacts",
            step_input_type=ListAccountContactsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Read the selected page of account-contact associations.",
            },
        )
        self.detail = new_get_account_contact_step(
            step_type="GetAccountContact",
            step_input_type=GetAccountContactInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "activecampaign",
                "groupLabel": "ActiveCampaign",
                "explanation": "Look up the selected account-contact association by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "ActiveCampaignAccountContactInspectionPython"

    def get_steps(self) -> dex.StepList[AccountContactPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
