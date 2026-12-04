# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first email for a selected lead."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.close import (
    Connection,
    EmailActivity,
    EmailPage,
    GetEmailInput,
    ListEmailsInput,
    new_get_email_step,
    new_list_emails_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class EmailPageSelection:
    """Select a lead and the offset and size of its email page."""

    lead_id: str = field(metadata={"dex_json_name": "leadId"})
    skip: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class EmailInspection:
    """The selected email, or an empty result when the page has no rows."""

    record: EmailActivity | None = None


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Use the supplied lead ID and page window."
class _StartPage(dex.Step[EmailPageSelection]):
    def get_step_type(self) -> str:
        return "StartEmailPage"

    def execute(self, context: dex.Context, input: EmailPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListEmails"),
            ListEmailsInput(lead_id=input.lead_id, skip=input.skip, limit=input.limit),
        )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectEmail(dex.Step[QueryResult[EmailPage]]):
    def get_step_type(self) -> str:
        return "SelectEmail"

    def execute(self, context: dex.Context, input: QueryResult[EmailPage]) -> dex.StepDecision:
        if not input.value.emails:
            return dex.graceful_complete(EmailInspection())
        return dex.go_to(dex.StepRef("GetEmail"), GetEmailInput(email_id=input.value.emails[0].id))


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnEmail(dex.Step[QueryResult[EmailActivity]]):
    def get_step_type(self) -> str:
        return "ReturnEmail"

    def execute(self, context: dex.Context, input: QueryResult[EmailActivity]) -> dex.StepDecision:
        return dex.graceful_complete(EmailInspection(input.value))


class EmailInspectionFlow(dex.Flow[EmailPageSelection]):
    """List emails and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectEmail()
        self.complete = _ReturnEmail()
        self.page = new_list_emails_step(
            step_type="ListEmails",
            step_input_type=ListEmailsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Read the selected page of emails.",
            },
        )
        self.detail = new_get_email_step(
            step_type="GetEmail",
            step_input_type=GetEmailInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Look up the selected email by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "CloseEmailInspectionPython"

    def get_steps(self) -> dex.StepList[EmailPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
